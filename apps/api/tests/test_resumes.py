import os
from contextlib import nullcontext
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import engine
from app.main import app

client = TestClient(
    app, base_url="http://localhost", headers={"x-job-discovery": "local"}
)


def test_local_access():
    assert (
        client.get(
            "/api/v1/resumes", headers={"origin": "https://example.org"}
        ).status_code
        == 403
    )


@pytest.mark.skipif(not os.getenv("POSTGRES_PASSWORD"), reason="PostgreSQL local")
def test_resume_versions():
    with engine().connect() as db, patch("app.resumes.engine") as mock:
        mock.return_value.connect.return_value = nullcontext(db)
        mock.return_value.begin.return_value = nullcontext(db)
        for name in ("resume_versions", "manual_jobs"):
            db.execute(
                text(f"CREATE TEMP TABLE {name} (LIKE public.{name} INCLUDING ALL)")
            )
        job = db.scalar(
            text("""INSERT INTO manual_jobs(owner_id,title,company,description,level,family)
            SELECT id,'Vaga de teste','Empresa de teste','Descrição sintética','unknown','unknown'
            FROM users WHERE local_owner RETURNING id""")
        )
        url = f"/api/v1/resumes/{job}"
        assert client.get(url).json()["version"] == 0
        doc = {"version": 0, "content": {"summary": "Resumo sintético"}}
        assert client.put(url, json=doc).json()["version"] == 1
        assert client.put(url, json=doc).status_code == 409
        db.execute(text("DELETE FROM manual_jobs WHERE id=:id"), {"id": job})
        assert (
            client.get(url + "/versions/1").json()["content"]["summary"]
            == "Resumo sintético"
        )
        doc["version"] = 1
        doc["content"]["summary"] = "Segunda versão"
        assert client.put(url, json=doc).json()["version"] == 2
        assert client.get(url).json()["snapshot"]["title"] == "Vaga de teste"
        assert client.get("/api/v1/resumes").json()[0]["job_id"] == str(job)
        assert (
            db.scalar(
                text("SELECT content->>'summary' FROM resume_versions WHERE version=1")
            )
            == "Resumo sintético"
        )
