import os
from functools import lru_cache

from sqlalchemy import URL, Engine, create_engine, text


@lru_cache
def engine() -> Engine:
    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Defina POSTGRES_PASSWORD")
    return create_engine(
        URL.create(
            "postgresql+psycopg",
            username="discovery",
            password=password,
            host="127.0.0.1",
            port=55432,
            database="discovery",
        ),
        pool_pre_ping=True,
        pool_timeout=3,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=3000"},
    )


def ready() -> bool:
    with engine().connect() as db:
        return bool(
            db.scalar(
                text(
                    "SELECT EXISTS(SELECT 1 FROM alembic_version WHERE version_num='0002') "
                    "AND EXISTS(SELECT 1 FROM users WHERE local_owner)"
                )
            )
        )
