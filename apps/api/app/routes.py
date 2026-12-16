from typing import Any
from uuid import UUID
from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import text
from .database import engine
from .sync import enqueue

router = APIRouter(prefix="/api/v1")


@router.post("/sync-runs", status_code=202)
def refresh(request: Request) -> dict[str, Any]:
    if request.headers.get("x-job-discovery") != "local" or request.headers.get(
        "origin"
    ) not in (None, "http://127.0.0.1:3000", "http://localhost:3000"):
        raise HTTPException(403, "Solicitação local inválida")
    with engine().begin() as db:
        run = enqueue(db)
        if "retry_after" in run:
            raise HTTPException(
                429,
                "Aguarde antes de atualizar",
                headers={"Retry-After": str(run["retry_after"])},
            )
        return run


@router.get("/sync-runs/{run_id}")
def run_info(run_id: UUID) -> dict[str, Any]:
    with engine().connect() as db:
        row = (
            db.execute(text("SELECT * FROM sync_runs WHERE id=:id"), {"id": run_id})
            .mappings()
            .first()
        )
        if row is None:
            raise HTTPException(404, "Execução inexistente")
        results = db.execute(
            text("""SELECT source,status,metrics FROM sync_source_results
            WHERE run_id=:id ORDER BY source"""),
            {"id": run_id},
        )
        return {**row, "sources": [dict(r) for r in results.mappings()]}


@router.get("/sources")
def sources() -> dict[str, Any]:
    with engine().connect() as db:
        last = (
            db.execute(text("SELECT * FROM sync_runs ORDER BY created_at DESC LIMIT 1"))
            .mappings()
            .first()
        )
        worker = (
            db.execute(
                text("""SELECT heartbeat,next_run,
            heartbeat>now()-interval '2 minutes' AS recent FROM worker_state""")
            )
            .mappings()
            .first()
        )
        stats = (
            db.execute(
                text("""SELECT count(DISTINCT job_id) AS jobs,
            count(DISTINCT job_id) FILTER (WHERE level IN ('intern','junior','trainee')) AS entry,
            count(*) AS origins FROM current_origins""")
            )
            .mappings()
            .one()
        )
        rows = db.execute(
            text("""SELECT s.*,coalesce(c.total,0) AS total,
            latest.status, latest.metrics FROM sources s
            LEFT JOIN (SELECT source,count(*) AS total FROM current_origins GROUP BY source) c
            ON c.source=s.name LEFT JOIN LATERAL (
                SELECT r.status,r.metrics FROM sync_source_results r
                JOIN sync_runs t ON t.id=r.run_id WHERE r.source=s.name
                ORDER BY t.created_at DESC LIMIT 1
            ) latest ON true ORDER BY s.name""")
        )
        return {
            "last_run": dict(last) if last else None,
            "worker": dict(worker) if worker else None,
            "catalog": dict(stats),
            "sources": [dict(r) for r in rows.mappings()],
        }
