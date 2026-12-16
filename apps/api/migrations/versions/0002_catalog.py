"""Catálogo e fila local de coleta."""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE sources (
            name text PRIMARY KEY, enabled boolean NOT NULL DEFAULT true,
            min_seconds integer NOT NULL CHECK(min_seconds >= 300),
            last_attempt timestamptz, last_success timestamptz, retry_at timestamptz
        )
    """)
    op.execute("""INSERT INTO sources(name,min_seconds) VALUES
        ('greenhouse',300),('lever',300),('joonow',300),('himalayas',3600)""")
    op.execute("""
        CREATE TABLE sync_runs (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            trigger_type text NOT NULL CHECK(trigger_type IN ('manual','scheduled')),
            status text NOT NULL DEFAULT 'queued' CHECK(status IN
                ('queued','running','completed','partial','failed','skipped')),
            created_at timestamptz NOT NULL DEFAULT now(), started_at timestamptz,
            finished_at timestamptz, error text
        )
    """)
    op.execute("""CREATE UNIQUE INDEX one_sync ON sync_runs ((true))
                  WHERE status IN ('queued','running')""")
    op.execute("CREATE INDEX recent_sync ON sync_runs(created_at DESC)")
    op.execute("""
        CREATE TABLE sync_source_results (
            run_id uuid REFERENCES sync_runs ON DELETE CASCADE,
            source text REFERENCES sources, status text NOT NULL,
            metrics jsonb NOT NULL DEFAULT '{}', PRIMARY KEY(run_id,source)
        )
    """)
    op.execute("""
        CREATE TABLE jobs (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            first_seen_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE job_sources (
            source text REFERENCES sources, external_id text, board text NOT NULL,
            job_id uuid NOT NULL REFERENCES jobs, url text NOT NULL, apply_url text,
            title text NOT NULL, company text NOT NULL, location text, level text NOT NULL,
            family text NOT NULL, description text, published_at timestamptz,
            expires_at timestamptz, first_seen_at timestamptz NOT NULL DEFAULT now(),
            last_seen_at timestamptz NOT NULL DEFAULT now(), last_checked_at timestamptz NOT NULL DEFAULT now(),
            misses integer NOT NULL DEFAULT 0, status text NOT NULL DEFAULT 'active'
                CHECK(status IN ('active','unknown','closed')),
            fingerprint text NOT NULL,
            PRIMARY KEY(source,external_id)
        )
    """)
    op.execute("CREATE INDEX origins_by_job ON job_sources(job_id)")
    op.execute("CREATE INDEX origins_by_board ON job_sources(board,last_seen_at)")
    op.execute("""
        CREATE TABLE job_versions (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source text NOT NULL, external_id text NOT NULL, fingerprint text NOT NULL,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY(source,external_id) REFERENCES job_sources ON DELETE CASCADE
        )
    """)
    op.execute("CREATE INDEX versions_by_origin ON job_versions(source,external_id)")
    op.execute("""
        CREATE VIEW current_origins AS SELECT * FROM job_sources
        WHERE status='active' AND (expires_at IS NULL OR expires_at > now())
        AND last_seen_at > now() - interval '23 hours'
    """)
    op.execute("""CREATE TABLE worker_state (
        singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
        heartbeat timestamptz NOT NULL, next_run timestamptz NOT NULL)""")


def downgrade() -> None:
    raise RuntimeError("Reversão destrutiva não habilitada.")
