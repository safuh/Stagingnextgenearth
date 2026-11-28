"""Trusted, tenant-scoped climate provider ingestion endpoint."""

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from importlib.util import find_spec
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from stagingnextgenearth.climate_ingestion import (
    ClimateBoundingBox,
    ClimatePoint,
    ClimateProviderRequest,
    ClimateProviderUnavailable,
)
from stagingnextgenearth.climate_persistence import persist_provider_measurements
from stagingnextgenearth.core.config import get_settings
from stagingnextgenearth.platform.models import (
    ClimateIngestionRun,
    ClimateObservation,
    Membership,
    OrganizationAuditEvent,
)

from .dependencies import (
    Principal,
    get_current_principal,
    get_session,
    membership_has_any_role,
    require_membership,
)

router = APIRouter(
    prefix="/organizations/{organization_id}/climate-ingestion",
    tags=["climate-ingestion"],
)
_INGEST_ROLES = {"admin", "founder", "executive", "researcher"}
logger = logging.getLogger(__name__)
_CHIRPS_ADVISORY_LOCK_KEY = 0x434849525053
_CHIRPS_REQUEST_INTERVAL_SECONDS = 1.1
_CHIRPS_PROVIDER_BLOCK_COOLDOWN_SECONDS = 3 * 60 * 60


async def _last_finished_provider_run(
    session: AsyncSession, provider_id: str
) -> ClimateIngestionRun | None:
    return await session.scalar(
        select(ClimateIngestionRun)
        .where(
            ClimateIngestionRun.provider_id == provider_id,
            ClimateIngestionRun.finished_at.is_not(None),
        )
        .order_by(ClimateIngestionRun.finished_at.desc())
        .limit(1)
    )


def _is_provider_blocked(last_run: ClimateIngestionRun | None) -> bool:
    if last_run is None:
        return False
    error_type = (last_run.error_summary or "").split(":", 1)[0]
    # Older deployments recorded the raw httpx timeout class before the
    # provider-specific unavailable exception was introduced.
    return error_type == "ClimateProviderUnavailable" or error_type.endswith("Timeout")


def _provider_cooldown_details(
    last_run: ClimateIngestionRun | None,
) -> tuple[datetime | None, int]:
    if last_run is None or last_run.finished_at is None or not _is_provider_blocked(last_run):
        return None, 0
    finished_at = last_run.finished_at
    if finished_at.tzinfo is None or finished_at.utcoffset() is None:
        finished_at = finished_at.replace(tzinfo=UTC)
    retry_at = finished_at + timedelta(seconds=_CHIRPS_PROVIDER_BLOCK_COOLDOWN_SECONDS)
    wait_seconds = (retry_at - datetime.now(UTC)).total_seconds()
    if wait_seconds <= 0:
        return None, 0
    return retry_at, max(1, int(wait_seconds) + 1)


@asynccontextmanager
async def _provider_ingestion_guard(session: AsyncSession, provider_id: str) -> AsyncIterator[None]:
    """Serialize CHIRPS requests across API instances using a PostgreSQL advisory lock."""
    engine = session.bind
    if provider_id != "chirps-v3" or engine is None or engine.dialect.name != "postgresql":
        yield
        return

    acquired = await session.scalar(
        text("SELECT pg_try_advisory_xact_lock(:lock_key)"),
        {"lock_key": _CHIRPS_ADVISORY_LOCK_KEY},
    )
    if not acquired:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "A CHIRPS ingestion is already running. Wait for it to finish before "
            "starting another request.",
        )
    # Persisted run completion times carry the cooldown across new provider instances
    # and Render API instances. A run's finished_at is written before the route commits
    # and releases this transaction-scoped advisory lock.
    last_run = await _last_finished_provider_run(session, provider_id)
    if last_run is not None and last_run.finished_at is not None:
        provider_blocked = _is_provider_blocked(last_run)
        finished_at = last_run.finished_at
        if finished_at.tzinfo is None or finished_at.utcoffset() is None:
            finished_at = finished_at.replace(tzinfo=UTC)
        cooldown = timedelta(
            seconds=(
                _CHIRPS_PROVIDER_BLOCK_COOLDOWN_SECONDS
                if provider_blocked
                else _CHIRPS_REQUEST_INTERVAL_SECONDS
            )
        )
        retry_at = finished_at + cooldown
        wait_seconds = (retry_at - datetime.now(UTC)).total_seconds()
        if wait_seconds > 0:
            if provider_blocked:
                retry_at_text = retry_at.astimezone(UTC).isoformat().replace("+00:00", "Z")
                raise HTTPException(
                    status.HTTP_503_SERVICE_UNAVAILABLE,
                    "CHIRPS provider cooldown is active after a timeout or rate-limit "
                    f"response. Do not retry before {retry_at_text}.",
                    headers={"Retry-After": str(max(1, int(wait_seconds) + 1))},
                )
            await asyncio.sleep(wait_seconds)
    yield
    # The transaction-scoped lock is released by the route's commit or rollback.


class ClimateIngestionCreate(BaseModel):
    """A bounded provider retrieval request; never accepts arbitrary source URLs."""

    model_config = ConfigDict(extra="forbid")

    provider: Literal["nasa-power", "chirps-v3", "copernicus-era5"]
    start: datetime
    end: datetime
    point: ClimatePoint | None = None
    area: ClimateBoundingBox | None = None
    area_label: str | None = Field(default=None, min_length=2, max_length=200)
    chirps_variant: Literal["rnl", "sat"] = "rnl"

    @model_validator(mode="after")
    def validate_request_bounds(self) -> "ClimateIngestionCreate":
        for name, value in (("start", self.start), ("end", self.end)):
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(f"{name} must include a timezone")
        if self.end <= self.start:
            raise ValueError("end must be later than start")
        if (self.point is None) == (self.area is None):
            raise ValueError("specify exactly one point or bounding box")
        return self


class ClimateProviderCooldownRead(BaseModel):
    """Persisted CHIRPS provider cooldown visible to authorised workspace members."""

    provider_id: Literal["chirps-v3"]
    active: bool
    retry_after_seconds: int = 0
    retry_at: datetime | None = None
    reason: Literal["provider_block"] | None = None


class ClimateIngestionQueueStatus(BaseModel):
    enabled: bool


class ClimateIngestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    provider_id: str
    source_name: str
    status: str
    records_received: int
    records_inserted: int
    records_skipped: int
    error_summary: str | None = None
    started_at: datetime
    finished_at: datetime | None = None
    requested_start: datetime
    requested_end: datetime
    requested_area: dict[str, object] | None = None
    licence: str | None = None
    pending_observations: int = 0
    verified_observations: int = 0
    rejected_observations: int = 0
    attempt_count: int = 0
    max_attempts: int = 3
    next_attempt_at: datetime | None = None


@router.get("/queue/status", response_model=ClimateIngestionQueueStatus)
async def get_climate_ingestion_queue_status(
    organization_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ClimateIngestionQueueStatus:
    """Report whether this deployment has explicitly enabled durable ingestion."""
    if not await membership_has_any_role(
        session, membership, _INGEST_ROLES | {"executive", "founder", "programme_manager"}
    ):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Climate ingestion access is not permitted")
    return ClimateIngestionQueueStatus(enabled=get_settings().climate_ingestion_queue_enabled)


@router.post(
    "/queue",
    response_model=ClimateIngestionRead,
    status_code=status.HTTP_202_ACCEPTED,
)
async def queue_climate_ingestion(
    organization_id: str,
    body: ClimateIngestionCreate,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ClimateIngestionRead:
    """Queue a provider retrieval for a separately deployed climate worker."""
    if not await membership_has_any_role(session, membership, _INGEST_ROLES):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Climate ingestion requires an administrator or researcher role",
        )
    if not get_settings().climate_ingestion_queue_enabled:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Durable climate ingestion is not enabled on this deployment. "
            "Use the bounded ingestion workflow until a worker is provisioned.",
        )
    try:
        request = ClimateProviderRequest(
            start=body.start,
            end=body.end,
            point=body.point,
            area=body.area,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc

    provider = _provider_for(body)
    if provider is None:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "The selected climate provider is not enabled on this deployment",
        )
    requested_area = (
        {
            **request.area.model_dump(),
            **({"label": body.area_label.strip()} if body.area_label else {}),
            **({"product_variant": body.chirps_variant} if body.provider == "chirps-v3" else {}),
        }
        if request.area is not None
        else {
            "point": request.point.model_dump(),
            **({"product_variant": body.chirps_variant} if body.provider == "chirps-v3" else {}),
        }
        if request.point is not None
        else None
    )
    run = ClimateIngestionRun(
        organization_id=organization_id,
        provider_id=provider.provider_id,
        source_name=provider.source_name,
        licence=provider.licence,
        requested_start=request.start,
        requested_end=request.end,
        requested_area=requested_area,
        request_payload=body.model_dump(mode="json"),
        status="queued",
        attempt_count=0,
        max_attempts=3,
        started_by=principal.user_id,
    )
    session.add(run)
    await session.commit()
    await session.refresh(run)
    return ClimateIngestionRead.model_validate(run)


@router.get("/jobs/{run_id}", response_model=ClimateIngestionRead)
async def get_climate_ingestion_job(
    organization_id: str,
    run_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ClimateIngestionRead:
    """Read one queued or completed ingestion job within the current tenant."""
    if not await membership_has_any_role(
        session, membership, _INGEST_ROLES | {"executive", "founder", "programme_manager"}
    ):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Climate ingestion access is not permitted")
    run = await session.scalar(
        select(ClimateIngestionRun).where(
            ClimateIngestionRun.id == run_id,
            ClimateIngestionRun.organization_id == organization_id,
        )
    )
    if run is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Climate ingestion job not found")
    return ClimateIngestionRead.model_validate(run)


@router.get("/cooldown", response_model=ClimateProviderCooldownRead)
async def get_climate_provider_cooldown(
    organization_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
    provider_id: Literal["chirps-v3"] = Query(default="chirps-v3"),
) -> ClimateProviderCooldownRead:
    """Read the global CHIRPS safety cooldown without contacting the provider."""
    if not await membership_has_any_role(
        session, membership, _INGEST_ROLES | {"programme_manager"}
    ):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Climate ingestion access is not permitted",
        )
    last_run = await _last_finished_provider_run(session, provider_id)
    retry_at, retry_after_seconds = _provider_cooldown_details(last_run)
    active = retry_after_seconds > 0
    return ClimateProviderCooldownRead(
        provider_id=provider_id,
        active=active,
        retry_after_seconds=retry_after_seconds,
        retry_at=retry_at if active else None,
        reason="provider_block" if active else None,
    )


@router.get("", response_model=list[ClimateIngestionRead])
async def list_climate_ingestion_runs(
    organization_id: str,
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: int = Query(default=50, ge=1, le=100),
) -> list[ClimateIngestionRead]:
    """List recent provider runs within the caller's organisation."""
    if not await membership_has_any_role(
        session, membership, _INGEST_ROLES | {"executive", "founder", "programme_manager"}
    ):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Climate ingestion access is not permitted")
    rows = await session.scalars(
        select(ClimateIngestionRun)
        .where(ClimateIngestionRun.organization_id == organization_id)
        .order_by(ClimateIngestionRun.started_at.desc())
        .limit(limit)
    )
    runs = rows.all()
    if not runs:
        return []
    counts = (
        await session.execute(
            select(
                ClimateObservation.ingestion_run_id,
                ClimateObservation.quality_status,
                func.count(ClimateObservation.id),
            )
            .where(
                ClimateObservation.organization_id == organization_id,
                ClimateObservation.ingestion_run_id.in_([run.id for run in runs]),
            )
            .group_by(
                ClimateObservation.ingestion_run_id,
                ClimateObservation.quality_status,
            )
        )
    ).all()
    quality_by_run: dict[str, dict[str, int]] = {}
    for run_id, quality_status, count in counts:
        quality_by_run.setdefault(str(run_id), {})[str(quality_status)] = int(count)
    result: list[ClimateIngestionRead] = []
    for run in runs:
        quality = quality_by_run.get(run.id, {})
        result.append(
            ClimateIngestionRead.model_validate(run).model_copy(
                update={
                    "pending_observations": quality.get("pending", 0),
                    "verified_observations": quality.get("verified", 0),
                    "rejected_observations": quality.get("rejected", 0),
                }
            )
        )
    return result


class ClimateIngestionReview(BaseModel):
    decision: Literal["verified", "rejected"]
    note: str = Field(min_length=5, max_length=2000)


class ClimateIngestionReviewResult(BaseModel):
    ingestion_run_id: str
    reviewed_count: int
    decision: Literal["verified", "rejected"]


@router.post("/{run_id}/review", response_model=ClimateIngestionReviewResult)
async def review_climate_ingestion_run(
    organization_id: str,
    run_id: str,
    body: ClimateIngestionReview,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ClimateIngestionReviewResult:
    """Apply one independent quality decision to all pending records in a provider run."""
    if not await membership_has_any_role(session, membership, {"admin", "programme_manager"}):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Climate quality reviewer role required",
        )
    run = await session.scalar(
        select(ClimateIngestionRun).where(
            ClimateIngestionRun.id == run_id,
            ClimateIngestionRun.organization_id == organization_id,
            ClimateIngestionRun.status == "completed",
        )
    )
    if run is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Completed provider run not found")
    observations = await session.scalars(
        select(ClimateObservation).where(
            ClimateObservation.organization_id == organization_id,
            ClimateObservation.ingestion_run_id == run_id,
            ClimateObservation.quality_status == "pending",
        )
    )
    pending = observations.all()
    if not pending:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "This provider run has no pending observations"
        )
    if any(item.created_by == principal.user_id for item in pending):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "A submitter cannot quality-review their own provider observations",
        )
    now = datetime.now(UTC)
    for item in pending:
        item.quality_status = body.decision
        item.reviewed_by = principal.user_id
        item.reviewed_at = now
        item.review_note = body.note.strip()
        session.add(
            OrganizationAuditEvent(
                organization_id=organization_id,
                actor_user_id=principal.user_id,
                subject_user_id=item.created_by,
                action="climate.observation.reviewed",
                changes={
                    "observation_id": item.id,
                    "ingestion_run_id": run_id,
                    "decision": body.decision,
                    "variable": item.variable,
                    "source": item.source,
                    "observed_at": item.observed_at.isoformat(),
                    "note": item.review_note,
                },
            )
        )
    await session.commit()
    return ClimateIngestionReviewResult(
        ingestion_run_id=run_id,
        reviewed_count=len(pending),
        decision=body.decision,
    )


@router.post("", response_model=ClimateIngestionRead, status_code=status.HTTP_200_OK)
async def run_climate_ingestion(
    organization_id: str,
    body: ClimateIngestionCreate,
    principal: Annotated[Principal, Depends(get_current_principal)],
    membership: Annotated[Membership, Depends(require_membership)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ClimateIngestionRead:
    """Run a bounded allow-listed provider job and persist results as pending review."""
    if not await membership_has_any_role(session, membership, _INGEST_ROLES):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Climate ingestion requires an administrator or researcher role",
        )
    if (body.point is None) == (body.area is None):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Specify exactly one point or bounding box",
        )
    try:
        request = ClimateProviderRequest(
            start=body.start,
            end=body.end,
            point=body.point,
            area=body.area,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc

    provider = _provider_for(body)
    if provider is None:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "The selected climate provider is not enabled on this deployment",
        )

    async with _provider_ingestion_guard(session, provider.provider_id):
        try:
            run = await persist_provider_measurements(
                session,
                organization_id=organization_id,
                actor_user_id=principal.user_id,
                provider_id=provider.provider_id,
                source_name=provider.source_name,
                licence=provider.licence,
                request=request,
                measurements=provider.fetch(request),
                area_label=body.area_label,
                product_variant=body.chirps_variant if body.provider == "chirps-v3" else None,
            )
        except Exception as exc:
            # Persistence records a failed run and rolls back partial observations.
            # Keep the traceback in server logs; never expose upstream payloads or secrets.
            logger.exception(
                "Climate provider ingestion failed",
                extra={
                    "organization_id": organization_id,
                    "provider_id": provider.provider_id,
                    "exception_type": type(exc).__name__,
                },
            )
            try:
                await session.commit()
            except Exception:
                await session.rollback()
            if isinstance(exc, ClimateProviderUnavailable):
                headers = (
                    {"Retry-After": str(_CHIRPS_PROVIDER_BLOCK_COOLDOWN_SECONDS)}
                    if provider.provider_id == "chirps-v3"
                    else None
                )
                raise HTTPException(
                    status.HTTP_503_SERVICE_UNAVAILABLE,
                    str(exc),
                    headers=headers,
                ) from exc
            raise HTTPException(
                status.HTTP_502_BAD_GATEWAY,
                (
                    "Climate provider ingestion failed. Refresh the ingestion ledger "
                    "for the recorded failure details."
                ),
            ) from exc
        await session.commit()
        await session.refresh(run)
        return ClimateIngestionRead.model_validate(run)


def _provider_for(body: ClimateIngestionCreate):
    if body.provider == "nasa-power":
        if body.point is None or body.area is not None:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "NASA POWER requires a point location",
            )
        from stagingnextgenearth.providers.nasa_power import NASAPowerProvider

        return NASAPowerProvider()
    if body.provider == "chirps-v3":
        if find_spec("rasterio") is None:
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                "CHIRPS area ingestion requires the rasterio runtime dependency",
            )
        from stagingnextgenearth.providers.chirps import CHIRPSProvider

        return CHIRPSProvider(variant=body.chirps_variant)
    if any(find_spec(name) is None for name in ("cdsapi", "xarray", "netCDF4")):
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Copernicus provider dependencies are not installed",
        )
    from stagingnextgenearth.providers.copernicus import CopernicusERA5Provider

    return CopernicusERA5Provider()
