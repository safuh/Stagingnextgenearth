"""Add explicit partner-to-membership access grants."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0072_partner_membership_access"
down_revision: str | None = "0071_funder_membership_role"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "partner_membership_access",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "organization_id",
            sa.String(36),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "membership_id",
            sa.String(36),
            sa.ForeignKey("organization_memberships.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "partner_id",
            sa.String(36),
            sa.ForeignKey("institutional_partners.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(16), nullable=False, server_default="active"),
        sa.Column(
            "created_by",
            sa.String(36),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("membership_id", "partner_id", name="uq_partner_membership_access"),
        sa.CheckConstraint(
            "status IN ('active','revoked')", name="ck_partner_membership_access_status"
        ),
    )
    op.create_index(
        "ix_partner_membership_access_org_member",
        "partner_membership_access",
        ["organization_id", "membership_id", "status"],
    )
    op.create_index(
        "ix_partner_membership_access_org_partner",
        "partner_membership_access",
        ["organization_id", "partner_id", "status"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_partner_membership_access_org_partner", table_name="partner_membership_access"
    )
    op.drop_index("ix_partner_membership_access_org_member", table_name="partner_membership_access")
    op.drop_table("partner_membership_access")
