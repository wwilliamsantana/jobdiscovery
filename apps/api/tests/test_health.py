import os
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from app.main import app

client = TestClient(app, base_url="http://127.0.0.1")


def test_ready():
    with patch("app.main.ready", return_value=True):
        result = client.get("/health")
        assert result.status_code == 200
        assert result.json() == {"status": "ok", "database": "ready"}


def test_private_error():
    with patch("app.main.ready", side_effect=SQLAlchemyError("password")):
        result = client.get("/health")
        assert result.status_code == 503
        assert "password" not in result.text


def test_host():
    assert (
        client.get("/health", headers={"host": "external.invalid"}).status_code == 400
    )


@pytest.mark.skipif(
    not os.getenv("POSTGRES_PASSWORD"), reason="Requer PostgreSQL local"
)
def test_postgres():
    assert client.get("/health").status_code == 200


@pytest.mark.skipif(
    not os.getenv("POSTGRES_PASSWORD"), reason="Requer PostgreSQL local"
)
def test_only_one_owner():
    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError
    from app.database import engine

    with engine().connect() as connection:
        assert (
            connection.scalar(text("SELECT count(*) FROM users WHERE local_owner")) == 1
        )
        with pytest.raises(IntegrityError):
            connection.execute(text("INSERT INTO users (local_owner) VALUES (true)"))
        connection.rollback()
