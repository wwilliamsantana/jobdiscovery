"""Rascunhos locais e versões imutáveis do currículo."""

from alembic import op

revision = "0004"
down_revision = "0003"


def upgrade() -> None:
    op.execute("""CREATE TABLE resume_versions(
        owner_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
        job_id uuid NOT NULL, version integer NOT NULL CHECK(version>0),
        snapshot jsonb NOT NULL, content jsonb NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY(owner_id,job_id,version))""")


def downgrade() -> None:
    raise RuntimeError("A reversão apagaria currículos.")
