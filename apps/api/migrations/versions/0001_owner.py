"""Identidade local, sem dados pessoais."""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column(
            "id",
            sa.Uuid(),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "local_owner", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "one_local_owner",
        "users",
        ["local_owner"],
        unique=True,
        postgresql_where=sa.text("local_owner"),
    )
    op.execute("INSERT INTO users (local_owner) VALUES (true)")


def downgrade() -> None:
    raise RuntimeError("A reversão removeria identidades. Restaure um backup revisado.")
