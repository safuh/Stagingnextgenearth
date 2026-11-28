"""Add durable queued climate-provider ingestion jobs."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0074_climate_ingestion_queue"
down_revision: str | None = "0073_partner_governance"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("climate_ingestion_runs") as batch:
        batch.drop_constraint("ck_climate_ingestion_run_status", type_="check")
        batch.create_check_constraint(
            "ck_climate_ingestion_run_status",
            "status IN ('queued','running','completed','failed')",
        )
        batch.add_column(sa.Column("request_payload", sa.JSON(), nullable=True))
        batch.add_column(
            sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0")
        )
        batch.add_column(
            sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3")
        )
        batch.add_column(sa.Column("next_attempt_at", sa.DateTime(timezone=True)))
        batch.add_column(sa.Column("lease_expires_at", sa.DateTime(timezone=True)))
        batch.add_column(sa.Column("worker_id", sa.String(120)))
        batch.create_check_constraint(
            "ck_climate_ingestion_run_attempts",
            "attempt_count >= 0 AND max_attempts >= 1 AND attempt_count <= max_attempts",
        )
    op.create_index(
        "ix_climate_ingestion_runs_queue",
        "climate_ingestion_runs",
        ["status", "next_attempt_at", "lease_expires_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_climate_ingestion_runs_queue", table_name="climate_ingestion_runs")
    with op.batch_alter_table("climate_ingestion_runs") as batch:
        batch.drop_constraint("ck_climate_ingestion_run_attempts", type_="check")
        batch.drop_column("worker_id")
        batch.drop_column("lease_expires_at")
        batch.drop_column("next_attempt_at")
        batch.drop_column("max_attempts")
        batch.drop_column("attempt_count")
        batch.drop_column("request_payload")
        batch.drop_constraint("ck_climate_ingestion_run_status", type_="check")
        batch.create_check_constraint(
            "ck_climate_ingestion_run_status",
            "status IN ('running','completed','failed')",
        )
