import logging
import os
from typing import Any, Callable
from uuid import UUID

from sqlalchemy import Connection, text
from sqlalchemy.exc import SQLAlchemyError

from .catalog import cleanup, reconcile, result, save
from .database import engine
from .ingestion import Batch, collect

log = logging.getLogger(__name__)
LOCK = 89320561


def enqueue(db: Connection, scheduled: bool = False) -> dict[str, Any]:
    db.execute(text("SELECT pg_advisory_xact_lock(89320560)"))
    current = (
        db.execute(
            text("""SELECT id,status FROM sync_runs
        WHERE status IN ('queued','running')""")
        )
        .mappings()
        .first()
    )
    if current:
        return dict(current)
    if not scheduled:
        cooldown = max(0, int(os.getenv("MANUAL_REFRESH_COOLDOWN_SECONDS", "300")))
        wait = db.scalar(
            text("""SELECT ceil(extract(epoch FROM
            max(created_at)+(:delay * interval '1 second')-now())) FROM sync_runs"""),
            {"delay": cooldown},
        )
        if wait and wait > 0:
            return {"retry_after": int(wait)}
    return dict(
        db.execute(
            text("""INSERT INTO sync_runs(trigger_type)
            VALUES(:trigger) RETURNING id,status"""),
            {"trigger": "scheduled" if scheduled else "manual"},
        )
        .mappings()
        .one()
    )


def process(db: Connection, run: UUID, fetch: Callable[[str], Batch]) -> str:
    with db.begin():
        sources = db.execute(
            text("""SELECT name,enabled,
            greatest(retry_at,last_attempt+min_seconds*interval '1 second')>now() AS waiting
            FROM sources ORDER BY name""")
        ).all()
    statuses = []
    for source in sources:
        name = source.name
        with db.begin():
            if not source.enabled or source.waiting:
                result(
                    db,
                    run,
                    name,
                    "skipped",
                    {"reason": "interval" if source.enabled else "disabled"},
                )
                continue
            db.execute(
                text("UPDATE sources SET last_attempt=now() WHERE name=:s"), {"s": name}
            )
        try:
            batch = fetch(name)
            status = batch.status()
            with db.begin():
                save(db, batch)
                cleanup(db)
                db.execute(
                    text("""UPDATE sources SET
                    last_success=CASE WHEN :ok THEN now() ELSE last_success END,
                    retry_at=CASE WHEN :delay>0 THEN now()+:delay*interval '1 second' END
                    WHERE name=:s"""),
                    dict(
                        s=name,
                        ok=status == "completed" or bool(batch.records),
                        delay=batch.retry,
                    ),
                )
                result(db, run, name, status, {**batch.metrics, "errors": batch.errors})
        except Exception as exc:
            status = "failed"
            log.error("Falha na fonte %s (%s)", name, type(exc).__name__)
            with db.begin():
                result(db, run, name, status, {"error": type(exc).__name__})
        statuses.append(status)
        log.info("run=%s source=%s status=%s", run, name, status)
    if not statuses:
        return "skipped"
    if all(s == "failed" for s in statuses):
        return "failed"
    return "completed" if all(s == "completed" for s in statuses) else "partial"


def tick(
    db: Connection, fetch: Callable[[str], Batch] = collect, manual: bool = False
) -> UUID | None:
    # O lock de sessão termina com a conexão, inclusive após queda do processo.
    with db.begin():
        if not db.scalar(text("SELECT pg_try_advisory_lock(:id)"), {"id": LOCK}):
            return None
    try:
        with db.begin():
            db.execute(
                text("""UPDATE sync_runs SET status='failed',error='interrupted',finished_at=now()
                WHERE status='running'""")
            )
            due = db.scalar(
                text("""INSERT INTO worker_state(singleton,heartbeat,next_run)
                VALUES(true,now(),now()) ON CONFLICT(singleton)
                DO UPDATE SET heartbeat=now() RETURNING next_run<=now()""")
            )
            if due and not manual:
                seconds = max(
                    3600, int(os.getenv("INGESTION_INTERVAL_MINUTES", "60")) * 60
                )
                enqueue(db, scheduled=True)
                db.execute(
                    text("""UPDATE worker_state SET next_run=now()+
                    :seconds*interval '1 second'"""),
                    {"seconds": seconds},
                )
            elif manual:
                enqueue(db)
            run: UUID | None = db.scalar(
                text("""UPDATE sync_runs SET status='running',started_at=now()
                WHERE status='queued' RETURNING id""")
            )
            cleanup(db)
            if not run:
                return None
        try:
            status = process(db, run, fetch)
            with db.begin():
                reconcile(db)
                db.execute(
                    text("""UPDATE sync_runs SET status=:status,finished_at=now()
                    WHERE id=:run"""),
                    dict(status=status, run=run),
                )
        except Exception as exc:
            with db.begin():
                db.execute(
                    text("""UPDATE sync_runs SET status='failed',finished_at=now(),
                    error=:error WHERE id=:run"""),
                    dict(error=type(exc).__name__, run=run),
                )
            raise
        return run
    finally:
        try:
            with db.begin():
                db.execute(text("SELECT pg_advisory_unlock(:id)"), {"id": LOCK})
        except SQLAlchemyError:
            db.invalidate()
            raise


def worker_tick() -> None:
    with engine().connect() as db:
        tick(db)
