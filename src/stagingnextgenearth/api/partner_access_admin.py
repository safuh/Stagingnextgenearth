"""Administrator controls for linking existing memberships to verified partner records."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from stagingnextgenearth.identity.models import User
from stagingnextgenearth.platform.models import (
    InstitutionalPartner,
    Membership,
    OrganizationRecordAuditEvent,
    PartnerMembershipAccess,
)

from .dependencies import (
    Principal,
    get_current_principal,
    get_membership_roles,
    get_session,
    membership_has_any_role,
    require_membership,
)

router = APIRouter(tags=["partner-access"])
_ADMIN_ROLES = {"admin", "founder", "executive"}


class PartnerMembershipGrant(BaseModel):
    membership_id: str = Field(min_length=1, max_length=36)


class PartnerMembershipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    membership_id: str
    partner_id: str
    status: str
    created_at: datetime
    identifier: str
    roles: list[str]


async def _partner_for_admin(
    session: AsyncSession,
    organization_id: str,
    partner_id: str,
    *,
    require_active: bool = True,
) -> InstitutionalPartner:
    partner = await session.scalar(
        select(InstitutionalPartner).where(
            InstitutionalPartner.id == partner_id,
            InstitutionalPartner.organization_id == organization_id,
        )
    )
    if partner is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Partner not found")
    if require_active and (
        partner.relationship_status != "active" or partner.verification_state != "verified"
    ):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Only verified, active partner records can receive portal access",
        )
    return partner


@router.get(
    "/organizations/{organization_id}/partners/{partner_id}/memberships",
    response_model=list[PartnerMembershipRead],
)
async def list_partner_memberships(
    organization_id: str,
    partner_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[PartnerMembershipRead]:
    if not await membership_has_any_role(session, membership, _ADMIN_ROLES):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")
    partner = await _partner_for_admin(session, organization_id, partner_id, require_active=False)
    rows = await session.execute(
        select(PartnerMembershipAccess, Membership, User)
        .join(Membership, Membership.id == PartnerMembershipAccess.membership_id)
        .join(User, User.id == Membership.user_id)
        .where(
            PartnerMembershipAccess.organization_id == organization_id,
            PartnerMembershipAccess.partner_id == partner.id,
        )
        .order_by(PartnerMembershipAccess.created_at.desc())
        .limit(200)
    )
    result: list[PartnerMembershipRead] = []
    for access, member, user in rows.all():
        result.append(
            PartnerMembershipRead(
                id=access.id,
                membership_id=member.id,
                partner_id=partner.id,
                status=access.status,
                created_at=access.created_at,
                identifier=user.identifier,
                roles=sorted(await get_membership_roles(session, member)),
            )
        )
    return result


@router.post(
    "/organizations/{organization_id}/partners/{partner_id}/memberships",
    response_model=PartnerMembershipRead,
    status_code=status.HTTP_201_CREATED,
)
async def grant_partner_membership(
    organization_id: str,
    partner_id: str,
    body: PartnerMembershipGrant,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PartnerMembershipRead:
    if not await membership_has_any_role(session, membership, _ADMIN_ROLES):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")
    partner = await _partner_for_admin(session, organization_id, partner_id)
    target = await session.scalar(
        select(Membership).where(
            Membership.id == body.membership_id,
            Membership.organization_id == organization_id,
            Membership.status == "active",
        )
    )
    if target is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Active organisation membership not found")
    roles = await get_membership_roles(session, target)
    required_role = "funder" if partner.partner_type == "funder" else "institutional_partner"
    if required_role not in roles:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Membership must hold the {required_role} role for this partner record",
        )
    row = PartnerMembershipAccess(
        organization_id=organization_id,
        membership_id=target.id,
        partner_id=partner.id,
        status="active",
        created_by=principal.user_id,
    )
    session.add(row)
    session.add(
        OrganizationRecordAuditEvent(
            organization_id=organization_id,
            entity_type="partner",
            entity_id=partner.id,
            actor_user_id=principal.user_id,
            action="record.updated",
            changed_fields=["membership_access_granted"],
            state={"membership_id": target.id, "role": required_role, "status": "active"},
        )
    )
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Membership already has partner access"
        ) from exc
    await session.refresh(row)
    user = await session.get(User, target.user_id)
    return PartnerMembershipRead(
        id=row.id,
        membership_id=target.id,
        partner_id=partner.id,
        status=row.status,
        created_at=row.created_at,
        identifier=user.identifier if user else "",
        roles=sorted(roles),
    )


@router.delete(
    "/organizations/{organization_id}/partners/{partner_id}/memberships/{access_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_partner_membership(
    organization_id: str,
    partner_id: str,
    access_id: str,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    if not await membership_has_any_role(session, membership, _ADMIN_ROLES):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")
    await _partner_for_admin(session, organization_id, partner_id, require_active=False)
    row = await session.scalar(
        select(PartnerMembershipAccess)
        .where(
            PartnerMembershipAccess.id == access_id,
            PartnerMembershipAccess.organization_id == organization_id,
            PartnerMembershipAccess.partner_id == partner_id,
        )
        .with_for_update()
    )
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Partner access grant not found")
    if row.status == "revoked":
        return
    row.status = "revoked"
    row.revoked_at = datetime.now(UTC)
    session.add(
        OrganizationRecordAuditEvent(
            organization_id=organization_id,
            entity_type="partner",
            entity_id=partner_id,
            actor_user_id=principal.user_id,
            action="record.updated",
            changed_fields=["membership_access_revoked"],
            state={"membership_id": row.membership_id, "status": "revoked"},
        )
    )
    await session.commit()
