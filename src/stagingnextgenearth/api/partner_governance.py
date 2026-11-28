"""Partner due-diligence and agreement lifecycle endpoints."""

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from stagingnextgenearth.platform.models import (
    InstitutionalPartner,
    Membership,
    OrganizationRecordAuditEvent,
    PartnerAgreement,
    PartnerDueDiligenceReview,
)

from .dependencies import (
    Principal,
    get_current_principal,
    get_session,
    membership_has_any_role,
    require_membership,
)
from .partner_access import partner_records_for_membership

router = APIRouter(tags=["partner-governance"])
_ADMIN_ROLES = {"admin", "founder", "executive"}
_AGREEMENT_TRANSITIONS = {
    "draft": {"review"},
    "review": {"draft", "approved"},
    "approved": {"signed"},
    "signed": {"active"},
    "active": {"expired", "terminated"},
    "expired": set(),
    "terminated": set(),
}


class DueDiligenceCreate(BaseModel):
    review_type: Literal[
        "legal_registration",
        "sanctions_screening",
        "safeguarding",
        "data_protection",
        "financial_controls",
        "references",
        "other",
    ]
    status: Literal["pending", "passed", "failed", "remediation_required"] = "pending"
    findings: str | None = Field(default=None, max_length=10000)
    evidence_reference: str | None = Field(default=None, max_length=500)
    next_review_at: datetime | None = None

    @field_validator("evidence_reference")
    @classmethod
    def private_reference_only(cls, value: str | None) -> str | None:
        if value is not None and ("://" in value or value.startswith("/") or ".." in value):
            raise ValueError("Use a private storage reference, not a public URL or path")
        return value


class DueDiligenceUpdate(BaseModel):
    status: Literal["pending", "passed", "failed", "remediation_required"] | None = None
    findings: str | None = Field(default=None, max_length=10000)
    evidence_reference: str | None = Field(default=None, max_length=500)
    next_review_at: datetime | None = None

    @field_validator("evidence_reference")
    @classmethod
    def private_reference_only(cls, value: str | None) -> str | None:
        if value is not None and ("://" in value or value.startswith("/") or ".." in value):
            raise ValueError("Use a private storage reference, not a public URL or path")
        return value


class DueDiligenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    partner_id: str
    review_type: str
    status: str
    findings: str | None
    evidence_reference: str | None
    reviewed_by: str | None
    reviewed_at: datetime | None
    next_review_at: datetime | None
    created_at: datetime


class AgreementCreate(BaseModel):
    agreement_type: Literal[
        "memorandum_of_understanding",
        "grant_agreement",
        "service_agreement",
        "data_sharing",
        "research_collaboration",
        "other",
    ]
    reference: str = Field(min_length=2, max_length=120)
    title: str = Field(min_length=2, max_length=240)
    scope: str | None = Field(default=None, max_length=12000)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    value: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)
    start_date: date | None = None
    end_date: date | None = None
    document_reference: str | None = Field(default=None, max_length=500)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        return value.upper() if value else None

    @field_validator("document_reference")
    @classmethod
    def private_reference_only(cls, value: str | None) -> str | None:
        if value is not None and ("://" in value or value.startswith("/") or ".." in value):
            raise ValueError("Use a private storage reference, not a public URL or path")
        return value

    @model_validator(mode="after")
    def validate_dates(self) -> "AgreementCreate":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Agreement end date must not precede its start date")
        return self


class AgreementUpdate(BaseModel):
    status: (
        Literal["draft", "review", "approved", "signed", "active", "expired", "terminated"] | None
    ) = None
    scope: str | None = Field(default=None, max_length=12000)
    document_reference: str | None = Field(default=None, max_length=500)
    start_date: date | None = None
    end_date: date | None = None

    @field_validator("document_reference")
    @classmethod
    def private_reference_only(cls, value: str | None) -> str | None:
        if value is not None and ("://" in value or value.startswith("/") or ".." in value):
            raise ValueError("Use a private storage reference, not a public URL or path")
        return value


class AgreementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    partner_id: str
    agreement_type: str
    reference: str
    title: str
    scope: str | None
    status: str
    currency: str | None
    value: Decimal | None
    start_date: date | None
    end_date: date | None
    document_reference: str | None
    approved_by: str | None
    approved_at: datetime | None
    signed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class PartnerAgreementSummary(BaseModel):
    partner_id: str
    partner_name: str
    agreements: list[dict[str, object]]


async def _admin(membership: Membership, session: AsyncSession) -> None:
    if not await membership_has_any_role(session, membership, _ADMIN_ROLES):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")


async def _partner(
    session: AsyncSession, organization_id: str, partner_id: str
) -> InstitutionalPartner:
    row = await session.scalar(
        select(InstitutionalPartner).where(
            InstitutionalPartner.id == partner_id,
            InstitutionalPartner.organization_id == organization_id,
        )
    )
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Partner not found")
    return row


async def _audit(
    session: AsyncSession,
    organization_id: str,
    partner_id: str,
    actor_id: str,
    action: str,
    fields: list[str],
    state: dict[str, object],
) -> None:
    session.add(
        OrganizationRecordAuditEvent(
            organization_id=organization_id,
            entity_type="partner",
            entity_id=partner_id,
            actor_user_id=actor_id,
            action=action,
            changed_fields=fields,
            state=state,
        )
    )


@router.get(
    "/organizations/{organization_id}/partners/{partner_id}/due-diligence",
    response_model=list[DueDiligenceRead],
)
async def list_due_diligence(
    organization_id: str,
    partner_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[DueDiligenceRead]:
    await _admin(membership, session)
    await _partner(session, organization_id, partner_id)
    rows = await session.scalars(
        select(PartnerDueDiligenceReview)
        .where(
            PartnerDueDiligenceReview.organization_id == organization_id,
            PartnerDueDiligenceReview.partner_id == partner_id,
        )
        .order_by(PartnerDueDiligenceReview.created_at.desc())
        .limit(200)
    )
    return [DueDiligenceRead.model_validate(row) for row in rows.all()]


@router.post(
    "/organizations/{organization_id}/partners/{partner_id}/due-diligence",
    response_model=DueDiligenceRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_due_diligence(
    organization_id: str,
    partner_id: str,
    body: DueDiligenceCreate,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> DueDiligenceRead:
    await _admin(membership, session)
    partner = await _partner(session, organization_id, partner_id)
    reviewed_at = datetime.now(UTC) if body.status != "pending" else None
    row = PartnerDueDiligenceReview(
        organization_id=organization_id,
        partner_id=partner.id,
        review_type=body.review_type,
        status=body.status,
        findings=body.findings,
        evidence_reference=body.evidence_reference,
        reviewed_by=principal.user_id if reviewed_at else None,
        reviewed_at=reviewed_at,
        next_review_at=body.next_review_at,
        created_by=principal.user_id,
        updated_at=datetime.now(UTC),
    )
    session.add(row)
    await session.flush()
    await _audit(
        session,
        organization_id,
        partner_id,
        principal.user_id,
        "record.updated",
        ["due_diligence"],
        {"review_id": row.id, "review_type": row.review_type, "status": row.status},
    )
    await session.commit()
    await session.refresh(row)
    return DueDiligenceRead.model_validate(row)


@router.patch(
    "/organizations/{organization_id}/partners/{partner_id}/due-diligence/{review_id}",
    response_model=DueDiligenceRead,
)
async def update_due_diligence(
    organization_id: str,
    partner_id: str,
    review_id: str,
    body: DueDiligenceUpdate,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> DueDiligenceRead:
    await _admin(membership, session)
    await _partner(session, organization_id, partner_id)
    row = await session.scalar(
        select(PartnerDueDiligenceReview)
        .where(
            PartnerDueDiligenceReview.id == review_id,
            PartnerDueDiligenceReview.organization_id == organization_id,
            PartnerDueDiligenceReview.partner_id == partner_id,
        )
        .with_for_update()
    )
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Due-diligence review not found")
    changes = body.model_dump(exclude_unset=True)
    next_status = changes.pop("status", None)
    for key, value in changes.items():
        setattr(row, key, value)
    row.updated_at = datetime.now(UTC)
    if next_status is not None:
        row.status = next_status
        if next_status == "pending":
            row.reviewed_by = None
            row.reviewed_at = None
        else:
            row.reviewed_by = principal.user_id
            row.reviewed_at = datetime.now(UTC)
    await _audit(
        session,
        organization_id,
        partner_id,
        principal.user_id,
        "record.state_changed" if next_status else "record.updated",
        sorted([*changes, *(["status"] if next_status else [])]),
        {"review_id": row.id, "review_type": row.review_type, "status": row.status},
    )
    await session.commit()
    await session.refresh(row)
    return DueDiligenceRead.model_validate(row)


@router.get(
    "/organizations/{organization_id}/partners/{partner_id}/agreements",
    response_model=list[AgreementRead],
)
async def list_agreements(
    organization_id: str,
    partner_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[AgreementRead]:
    await _admin(membership, session)
    await _partner(session, organization_id, partner_id)
    rows = await session.scalars(
        select(PartnerAgreement)
        .where(
            PartnerAgreement.organization_id == organization_id,
            PartnerAgreement.partner_id == partner_id,
        )
        .order_by(PartnerAgreement.created_at.desc())
        .limit(200)
    )
    return [AgreementRead.model_validate(row) for row in rows.all()]


@router.post(
    "/organizations/{organization_id}/partners/{partner_id}/agreements",
    response_model=AgreementRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_agreement(
    organization_id: str,
    partner_id: str,
    body: AgreementCreate,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AgreementRead:
    await _admin(membership, session)
    partner = await _partner(session, organization_id, partner_id)
    if body.start_date and body.end_date and body.end_date < body.start_date:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Agreement end date must not precede its start date",
        )
    row = PartnerAgreement(
        organization_id=organization_id,
        partner_id=partner.id,
        agreement_type=body.agreement_type,
        reference=body.reference.strip(),
        title=body.title.strip(),
        scope=body.scope,
        status="draft",
        currency=body.currency,
        value=body.value,
        start_date=body.start_date,
        end_date=body.end_date,
        document_reference=body.document_reference,
        created_by=principal.user_id,
    )
    session.add(row)
    await session.flush()
    await _audit(
        session,
        organization_id,
        partner_id,
        principal.user_id,
        "record.created",
        ["agreement"],
        {"agreement_id": row.id, "reference": row.reference, "status": row.status},
    )
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Agreement reference already exists in this organisation"
        ) from exc
    await session.refresh(row)
    return AgreementRead.model_validate(row)


@router.patch(
    "/organizations/{organization_id}/partners/{partner_id}/agreements/{agreement_id}",
    response_model=AgreementRead,
)
async def update_agreement(
    organization_id: str,
    partner_id: str,
    agreement_id: str,
    body: AgreementUpdate,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AgreementRead:
    await _admin(membership, session)
    await _partner(session, organization_id, partner_id)
    row = await session.scalar(
        select(PartnerAgreement)
        .where(
            PartnerAgreement.id == agreement_id,
            PartnerAgreement.organization_id == organization_id,
            PartnerAgreement.partner_id == partner_id,
        )
        .with_for_update()
    )
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Agreement not found")
    changes = body.model_dump(exclude_unset=True)
    next_status = changes.pop("status", None)
    signed_document_attachment = (
        row.status == "approved"
        and next_status == "signed"
        and set(changes) == {"document_reference"}
    )
    if row.status not in {"draft", "review"} and changes and not signed_document_attachment:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Signed or approved agreement details are immutable"
        )
    start_date = changes.get("start_date", row.start_date)
    end_date = changes.get("end_date", row.end_date)
    if start_date and end_date and end_date < start_date:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Agreement end date must not precede its start date",
        )
    for key, value in changes.items():
        setattr(row, key, value)
    if next_status is not None:
        if next_status not in _AGREEMENT_TRANSITIONS[row.status]:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Invalid agreement transition: {row.status} to {next_status}",
            )
        if next_status == "signed" and not row.document_reference:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "A private signed-document reference is required before signing",
            )
        if next_status == "active" and row.signed_at is None:
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Agreement must be signed before activation"
            )
        if next_status == "active" and row.start_date and row.start_date > date.today():
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Agreement cannot activate before its effective date"
            )
        if next_status == "expired" and row.end_date and row.end_date > date.today():
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Agreement cannot expire before its end date"
            )
        row.status = next_status
        if next_status == "approved":
            row.approved_by = principal.user_id
            row.approved_at = datetime.now(UTC)
        elif next_status == "signed":
            row.signed_at = datetime.now(UTC)
    fields = sorted([*changes, *(["status"] if next_status else [])])
    await _audit(
        session,
        organization_id,
        partner_id,
        principal.user_id,
        "record.state_changed" if next_status else "record.updated",
        fields,
        {"agreement_id": row.id, "reference": row.reference, "status": row.status},
    )
    await session.commit()
    await session.refresh(row)
    return AgreementRead.model_validate(row)


@router.get(
    "/organizations/{organization_id}/partner-portal/agreements",
    response_model=list[PartnerAgreementSummary],
)
async def partner_portal_agreements(
    organization_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[PartnerAgreementSummary]:
    partners = await partner_records_for_membership(session, membership, organization_id)
    if not partners:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "No active partner access grant exists")
    results: list[PartnerAgreementSummary] = []
    for partner in partners:
        rows = await session.scalars(
            select(PartnerAgreement)
            .where(
                PartnerAgreement.organization_id == organization_id,
                PartnerAgreement.partner_id == partner.id,
                PartnerAgreement.status.in_(
                    {"approved", "signed", "active", "expired", "terminated"}
                ),
            )
            .order_by(PartnerAgreement.created_at.desc())
        )
        results.append(
            PartnerAgreementSummary(
                partner_id=partner.id,
                partner_name=partner.name,
                agreements=[
                    {
                        "id": row.id,
                        "reference": row.reference,
                        "title": row.title,
                        "agreement_type": row.agreement_type,
                        "status": row.status,
                        "currency": row.currency,
                        "value": str(row.value) if row.value is not None else None,
                        "start_date": row.start_date.isoformat() if row.start_date else None,
                        "end_date": row.end_date.isoformat() if row.end_date else None,
                    }
                    for row in rows.all()
                ],
            )
        )
    return results
