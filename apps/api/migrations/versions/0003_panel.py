"""Preferências e importações privadas do proprietário local."""

from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    op.execute("""CREATE TABLE job_preferences(
        owner_id uuid REFERENCES users ON DELETE CASCADE,
        job_id uuid NOT NULL, saved boolean NOT NULL DEFAULT false,
        hidden boolean NOT NULL DEFAULT false, PRIMARY KEY(owner_id,job_id))""")
    op.execute("""CREATE TABLE saved_searches(
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        owner_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
        name text NOT NULL, filters jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
        UNIQUE(owner_id,name))""")
    op.execute("""CREATE TABLE manual_jobs(
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        owner_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
        title text NOT NULL,company text NOT NULL,location text,
        description text NOT NULL,url text,level text NOT NULL,family text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now())""")


def downgrade() -> None:
    raise RuntimeError("A reversão apagaria dados pessoais.")
