"""Shared least-privilege partner identity and access helpers."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from stagingnextgenearth.platform.models import (
    InstitutionalPartner,
    Membership,
    PartnerDueDiligenceReview,
    PartnerMembershipAccess,
)

from .dependencies import get_membership_roles


async def partner_records_for_membership(
    session: AsyncSession,
    membership: Membership,
    organization_id: str,
    *,
    required_role: str | None = None,
) -> list[InstitutionalPartner]:
    """Return only active, verified partner records explicitly linked to this member."""
    if membership.status != "active" or membership.organization_id != organization_id:
        return []
    roles = await get_membership_roles(session, membership)
    partner_roles = roles & {"institutional_partner", "funder"}
    if required_role is not None:
        partner_roles &= {required_role}
    if not partner_roles:
        return []
    rows = await session.scalars(
        select(InstitutionalPartner)
        .join(
            PartnerMembershipAccess,
            PartnerMembershipAccess.partner_id == InstitutionalPartner.id,
        )
        .where(
            PartnerMembershipAccess.organization_id == organization_id,
            PartnerMembershipAccess.membership_id == membership.id,
            PartnerMembershipAccess.status == "active",
            InstitutionalPartner.organization_id == organization_id,
            InstitutionalPartner.relationship_status == "active",
            InstitutionalPartner.verification_state == "verified",
        )
        .order_by(InstitutionalPartner.name)
    )
    partner_rows = rows.all()
    partner_ids = [partner.id for partner in partner_rows]
    blocked_partner_ids: set[str] = set()
    if partner_ids:
        review_rows = await session.scalars(
            select(PartnerDueDiligenceReview)
            .where(
                PartnerDueDiligenceReview.organization_id == organization_id,
                PartnerDueDiligenceReview.partner_id.in_(partner_ids),
            )
            .order_by(
                PartnerDueDiligenceReview.partner_id,
                PartnerDueDiligenceReview.review_type,
                PartnerDueDiligenceReview.updated_at.desc(),
                PartnerDueDiligenceReview.created_at.desc(),
                PartnerDueDiligenceReview.id.desc(),
            )
        )
        latest_reviews: set[tuple[str, str]] = set()
        now = datetime.now(UTC)
        for review in review_rows.all():
            key = (review.partner_id, review.review_type)
            if key in latest_reviews:
                continue
            latest_reviews.add(key)
            if review.status in {"pending", "failed", "remediation_required"} or (
                review.status == "passed"
                and review.next_review_at is not None
                and (
                    review.next_review_at.replace(tzinfo=UTC)
                    if review.next_review_at.tzinfo is None
                    else review.next_review_at
                )
                < now
            ):
                blocked_partner_ids.add(review.partner_id)
    eligible: list[InstitutionalPartner] = []
    for partner in partner_rows:
        if partner.id in blocked_partner_ids:
            continue
        if partner.partner_type == "funder" and "funder" in partner_roles:
            eligible.append(partner)
        elif partner.partner_type != "funder" and "institutional_partner" in partner_roles:
            eligible.append(partner)
    return eligible
