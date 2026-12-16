import os
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import app
from app.database import engine
from app.jobs import present

client = TestClient(
    app, base_url="http://127.0.0.1", headers={"x-job-discovery": "local"}
)


def test_access_and_limit():
    assert (
        client.get(
            "/api/v1/jobs", headers={"origin": "https://example.org"}
        ).status_code
        == 403
    )
    assert client.get("/api/v1/jobs?limit=101").status_code == 422
    assert (
        client.post(
            "/api/v1/jobs/import",
            json=dict(
                title="QA",
                company="Teste",
                description="Teste",
                url="javascript:alert(1)",
            ),
        ).status_code
        == 422
    )


def test_missing():
    assert present({"title": " JavaScript ", "description": None})["skills"] == [
        "JavaScript"
    ]


@pytest.mark.skipif(not os.getenv("POSTGRES_PASSWORD"), reason="PostgreSQL local")
def test_panel():
    with engine().connect() as db:
        try:
            with db.begin():
                for name in ("manual_jobs", "saved_searches", "job_preferences"):
                    db.execute(
                        text(
                            f"CREATE TEMP TABLE {name} (LIKE public.{name} INCLUDING ALL)"
                        )
                    )
            from contextlib import nullcontext

            with patch("app.jobs.engine") as mock:
                mock.return_value.connect.return_value = nullcontext(db)
                mock.return_value.begin.return_value = nullcontext(db)
                data = dict(
                    title="Software Jr", company="Teste", description="Dados e SQL"
                )
                job = client.post("/api/v1/jobs/import", json=data).json()["id"]
                url = f"/api/v1/jobs/{job}"
                for field in ("saved", "hidden"):
                    assert client.put(
                        url + "/preference", json={"field": field, "value": True}
                    ).is_success
                    assert client.get(url).json()[field] is True
                assert client.get(url).json()["skills"] == ["SQL"]
                search = client.post(
                    "/api/v1/searches", json={"name": "Dados", "filters": {"q": "SQL"}}
                ).json()
                assert client.get("/api/v1/searches").json() == [search]
                client.delete("/api/v1/searches/" + search["id"])
                assert client.get("/api/v1/searches").json() == []
                ids = []
                offset = 0
                while offset is not None:
                    page = client.get(f"/api/v1/jobs?offset={offset}").json()
                    ids.extend(r["id"] for r in page["items"])
                    offset = page["next"]
                assert len(ids) == len(set(ids)) and job in ids
        finally:
            db.rollback()
            db.invalidate()
