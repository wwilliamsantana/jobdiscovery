"""Transações curtas, sem operações HTTP com transação aberta."""

import json
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Connection, text

from discovery.quality import Job, groups
from discovery.sources import BOARDS
from .ingestion import Batch


def cleanup(db: Connection) -> None:
    db.execute(
        text("""UPDATE job_sources SET status='closed'
        WHERE expires_at<=now() AND status!='closed'""")
    )
    db.execute(
        text("""DELETE FROM job_sources WHERE source='joonow' AND
        (status='closed' OR last_seen_at<=now()-interval '23 hours')""")
    )
    db.execute(
        text("""UPDATE job_sources SET description=NULL,
        status=CASE WHEN status='closed' THEN status ELSE 'unknown' END
        WHERE last_seen_at<=now()-interval '23 hours' AND
        (description IS NOT NULL OR status='active')""")
    )
    db.execute(
        text(
            "DELETE FROM jobs WHERE NOT EXISTS (SELECT FROM job_sources WHERE job_id=jobs.id)"
        )
    )


def save(db: Connection, batch: Batch) -> None:
    existing = {
        r.external_id: r
        for r in db.execute(
            text(
                "SELECT external_id,job_id,fingerprint FROM job_sources WHERE source=:s"
            ),
            {"s": batch.source},
        )
    }
    records = list(batch.records.values())
    created = []
    versions = []
    for item in records:
        previous = existing.get(item["external_id"])
        if previous is None:
            item["job_id"] = uuid4()
            created.append({"id": item["job_id"]})
            batch.metrics["new"] += 1
        else:
            item["job_id"] = previous.job_id
            if item["fingerprint"] != previous.fingerprint:
                batch.metrics["changed"] += 1
            else:
                batch.metrics["unchanged"] += 1
                continue
        versions.append(item)
    if created:
        db.execute(text("INSERT INTO jobs(id) VALUES (:id)"), created)
    if records:
        db.execute(
            text("""INSERT INTO job_sources
            (source,external_id,board,job_id,url,apply_url,title,company,location,level,
             family,description,published_at,expires_at,fingerprint)
            VALUES (:source,:external_id,:board,:job_id,:url,:apply_url,:title,:company,
             :location,:level,:family,:description,:published_at,:expires_at,:fingerprint)
            ON CONFLICT(source,external_id) DO UPDATE SET
             title=excluded.title, company=excluded.company, location=excluded.location,
             level=excluded.level, family=excluded.family, url=excluded.url,
             apply_url=excluded.apply_url, description=excluded.description,
             published_at=excluded.published_at, expires_at=excluded.expires_at,
             fingerprint=excluded.fingerprint, last_seen_at=now(), last_checked_at=now(),
             status='active', misses=0"""),
            records,
        )
    if versions:
        db.execute(
            text("""INSERT INTO job_versions(source,external_id,fingerprint)
             VALUES (:source,:external_id,:fingerprint)"""),
            versions,
        )
    for board in batch.complete.intersection(BOARDS):
        changed = db.execute(
            text("""UPDATE job_sources SET misses=misses+1,
            last_checked_at=now(),status=CASE WHEN misses>=1 THEN 'closed' ELSE 'unknown' END
            WHERE board=:b AND source=:s AND status!='closed'
            AND NOT (external_id=ANY(CAST(:ids AS text[])))"""),
            {
                "b": board,
                "s": batch.source,
                "ids": list(batch.seen.union(batch.records)),
            },
        )
        batch.metrics["absent"] += changed.rowcount


def reconcile(db: Connection) -> int:
    rows = db.execute(
        text("""SELECT * FROM current_origins
        ORDER BY first_seen_at,source,external_id""")
    ).all()
    by_key = {(r.source, r.external_id): r.job_id for r in rows}
    jobs = [
        Job(
            r.source,
            r.external_id,
            r.company,
            r.title,
            r.location or "",
            r.url,
            r.description or "",
        )
        for r in rows
    ]
    changes = []
    claimed: set[UUID] = set()
    for cluster in groups(jobs):
        ids = [by_key[j.source, j.uid] for j in cluster]
        winner = next((i for i in ids if i not in claimed), None)
        if winner is None:
            winner = uuid4()
            db.execute(text("INSERT INTO jobs(id) VALUES (:id)"), {"id": winner})
        claimed.add(winner)
        for job, old in zip(cluster, ids):
            if old != winner:
                changes.append(dict(source=job.source, uid=job.uid, winner=winner))
    if changes:
        db.execute(
            text("""UPDATE job_sources SET job_id=:winner
            WHERE source=:source AND external_id=:uid"""),
            changes,
        )
    cleanup(db)
    return len(changes)


def result(
    db: Connection, run: UUID, source: str, status: str, metrics: dict[str, Any]
) -> None:
    db.execute(
        text("""INSERT INTO sync_source_results(run_id,source,status,metrics)
        VALUES (:id,:source,:status,CAST(:metrics AS jsonb))"""),
        dict(id=run, source=source, status=status, metrics=json.dumps(metrics)),
    )
