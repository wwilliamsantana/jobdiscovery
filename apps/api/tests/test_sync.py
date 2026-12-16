"""Fontes sintéticas e tabelas temporárias isoladas do catálogo real."""

import os
from urllib.error import HTTPError
from unittest.mock import patch

import pytest
from sqlalchemy import text
from fastapi.testclient import TestClient

from app.catalog import cleanup, save, reconcile
from app.database import engine
from app.ingestion import Batch, collect, record, retry_seconds
from app.main import app
from app.sync import enqueue, tick

ROW = dict(
    id=42,
    title="Estágio em Dados",
    location={"name": "Brasil"},
    absolute_url="https://job-boards.greenhouse.io/vtex/jobs/42",
    content="<p>Texto</p>",
)


def batch(row=ROW):
    return collect("greenhouse", lambda b: [([row] if b == "vtex" else [], False)])


def test_block_and_partial():
    def denied(board):
        raise HTTPError("test", 429, "", {"Retry-After": "7200"}, None)

    result = collect("lever", denied)
    assert result.retry == 7200 and result.status() == "failed"
    assert retry_seconds("x") == 3600
    assert batch({}).status() == "partial"
    assert batch(dict(ROW, applyUrl="http://localhost")).metrics["invalid"] == 1
    assert collect("himalayas", lambda b: [([], True)]).status() == "partial"


def test_api_guard():
    c = TestClient(app, base_url="http://localhost")
    assert c.post("/api/v1/sync-runs").status_code == 403
    assert (
        c.post(
            "/api/v1/sync-runs",
            headers={"x-job-discovery": "local", "origin": "https://example.org"},
        ).status_code
        == 403
    )
    with (
        patch("app.routes.enqueue", return_value={"retry_after": 42}),
        patch("app.routes.engine"),
    ):
        response = c.post("/api/v1/sync-runs", headers={"x-job-discovery": "local"})
        assert response.status_code == 429 and response.headers["retry-after"] == "42"


@pytest.fixture
def db():
    if not os.getenv("POSTGRES_PASSWORD"):
        pytest.skip("Requer PostgreSQL local")
    with engine().connect() as conn:
        try:
            with conn.begin():
                for name in (
                    "jobs",
                    "job_sources",
                    "job_versions",
                    "sources",
                    "worker_state",
                    "sync_runs",
                    "sync_source_results",
                ):
                    conn.execute(
                        text(
                            f"CREATE TEMP TABLE {name} (LIKE public.{name} INCLUDING ALL)"
                        )
                    )
                conn.execute(
                    text(
                        "INSERT INTO sources(name,min_seconds) VALUES ('greenhouse',300),('lever',300)"
                    )
                )
                conn.execute(
                    text(
                        "CREATE TEMP VIEW current_origins AS SELECT * FROM job_sources WHERE status='active'"
                    )
                )
                conn.execute(text("SET search_path TO pg_temp"))
            yield conn
        finally:
            conn.rollback()
            conn.invalidate()


def test_versions_and_absence(db):
    save(db, batch())
    save(db, batch())
    assert db.scalar(text("select count(*) from job_versions")) == 1
    save(db, batch(dict(ROW, content="Alteração")))
    assert db.scalar(text("select count(*) from job_versions")) == 2
    assert db.scalar(text("select count(*) from jobs")) == 1
    save(db, batch({}))
    assert db.scalar(text("select misses from job_sources")) == 0
    empty = Batch("greenhouse", complete={"vtex"})
    save(db, empty)
    assert db.scalar(text("select status from job_sources")) == "unknown"
    save(db, empty)
    assert db.scalar(text("select status from job_sources")) == "closed"
    save(db, batch())
    assert db.scalar(text("select status from job_sources")) == "active"


def test_cache_expiry(db):
    row = record(
        "joonow",
        dict(
            id="x",
            title="Developer Jr",
            company={"name": "Exemplo"},
            location={"country": "BR"},
            url="https://www.joonow.com/pt-br/vaga/dev-x",
            applyUrl="https://www.joonow.com/go/x",
        ),
    )
    save(db, Batch("joonow", records={"x": row}))
    db.execute(text("UPDATE job_sources SET last_seen_at=now()-interval '23 hours'"))
    cleanup(db)
    assert db.scalar(text("select count(*) from jobs")) == 0


def test_duplicate_origins(db):
    save(db, batch())
    other = dict(ROW, id=43, absolute_url=ROW["absolute_url"])
    both = collect(
        "greenhouse", lambda b: [([ROW, other] if b == "vtex" else [], False)]
    )
    save(db, both)
    assert reconcile(db) == 1
    assert db.scalar(text("select count(*) from jobs")) == 1
    assert db.scalar(text("select count(*) from job_sources")) == 2


def test_recovery_and_cooldown(db, monkeypatch):
    monkeypatch.setenv("MANUAL_REFRESH_COOLDOWN_SECONDS", "300")
    with db.begin():
        db.execute(
            text(
                "INSERT INTO sync_runs(trigger_type,status) VALUES('manual','running')"
            )
        )

    def fetch(name):
        if name == "lever":
            raise TimeoutError()
        return batch()

    with patch("app.sync.LOCK", 74124811):
        run = tick(db, fetch)
    with db.begin():
        assert (
            db.scalar(text("select status from sync_runs where id=:id"), {"id": run})
            == "partial"
        )
        assert (
            db.scalar(text("select count(*) from sync_runs where error='interrupted'"))
            == 1
        )
        assert db.scalar(text("select count(*) from job_sources")) == 1
        assert enqueue(db)["retry_after"] > 0
        assert enqueue(db, True)["id"] == enqueue(db)["id"]


def test_other_worker_holds_lock(db):
    with engine().begin() as other, patch("app.sync.LOCK", 74124812):
        other.execute(text("select pg_advisory_xact_lock(74124812)"))
        assert tick(db, lambda _: pytest.fail("Coleta concorrente")) is None
