"""Add partner due-diligence and agreement lifecycle records."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0073_partner_governance"
down_revision: str | None = "0072_partner_membership_access"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "partner_due_diligence_reviews",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "organization_id",
            sa.String(36),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "partner_id",
            sa.String(36),
            sa.ForeignKey("institutional_partners.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("review_type", sa.String(32), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="pending"),
        sa.Column("findings", sa.Text()),
        sa.Column("evidence_reference", sa.String(500)),
        sa.Column("reviewed_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("next_review_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_by",
            sa.String(36),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "review_type IN ('legal_registration','sanctions_screening','safeguarding',"
            "'data_protection','financial_controls','references','other')",
            name="ck_partner_due_diligence_type",
        ),
        sa.CheckConstraint(
            "status IN ('pending','passed','failed','remediation_required')",
            name="ck_partner_due_diligence_status",
        ),
    )
    op.create_index(
        "ix_partner_due_diligence_partner_time",
        "partner_due_diligence_reviews",
        ["organization_id", "partner_id", "updated_at"],
    )
    op.create_table(
        "partner_agreements",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "organization_id",
            sa.String(36),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "partner_id",
            sa.String(36),
            sa.ForeignKey("institutional_partners.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("agreement_type", sa.String(32), nullable=False),
        sa.Column("reference", sa.String(120), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("scope", sa.Text()),
        sa.Column("status", sa.String(16), nullable=False, server_default="draft"),
        sa.Column("currency", sa.String(3)),
        sa.Column("value", sa.Numeric(14, 2)),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("document_reference", sa.String(500)),
        sa.Column("approved_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
        sa.Column("signed_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_by",
            sa.String(36),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "agreement_type IN ('memorandum_of_understanding','grant_agreement',"
            "'service_agreement','data_sharing','research_collaboration','other')",
            name="ck_partner_agreement_type",
        ),
        sa.CheckConstraint(
            "status IN ('draft','review','approved','signed','active','expired','terminated')",
            name="ck_partner_agreement_status",
        ),
        sa.CheckConstraint("value IS NULL OR value >= 0", name="ck_partner_agreement_value"),
        sa.CheckConstraint(
            "currency IS NULL OR length(currency) = 3", name="ck_partner_agreement_currency"
        ),
        sa.CheckConstraint(
            "end_date IS NULL OR start_date IS NULL OR end_date >= start_date",
            name="ck_partner_agreement_date_order",
        ),
        sa.UniqueConstraint("organization_id", "reference", name="uq_partner_agreement_reference"),
    )
    op.create_index(
        "ix_partner_agreements_partner_status",
        "partner_agreements",
        ["organization_id", "partner_id", "status"],
    )


def downgrade() -> None:
    op.drop_index("ix_partner_agreements_partner_status", table_name="partner_agreements")
    op.drop_table("partner_agreements")
    op.drop_index(
        "ix_partner_due_diligence_partner_time", table_name="partner_due_diligence_reviews"
    )
    op.drop_table("partner_due_diligence_reviews")
