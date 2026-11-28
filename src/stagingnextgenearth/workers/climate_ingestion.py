"""Durable database-polled worker for climate-provider ingestion jobs."""

import asyncio
import logging
import socket
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from stagingnextgenearth.api.climate_ingestion import (
    ClimateIngestionCreate,
    _provider_for,
    _provider_ingestion_guard,
)
from stagingnextgenearth.climate_ingestion import (
    ClimateProviderRequest,
    ClimateProviderUnavailable,
)
from stagingnextgenearth.climate_persistence import persist_provider_measurements
from stagingnextgenearth.platform.models import ClimateIngestionRun

logger = logging.getLogger(__name__)
_LEASE_DURATION = timedelta(minutes=20)
_RETRY_BASE_SECONDS = 15
_RETRY_MAX_SECONDS = 300


@dataclass(frozen=True, slots=True)
class ClimateIngestionBatchResult:
    """Counts returned by one bounded climate ingestion worker poll."""

    claimed: int
    completed: int
    retried: int
    failed: int


async def _claim_next(
    session_factory: async_sessionmaker[AsyncSession], worker_id: str
) -> str | None:
    """Atomically claim one due or abandoned job without blocking other workers."""
    now = datetime.now(UTC)
    async with session_factory() as session:
        # A worker can disappear after claiming its final allowed attempt. Do
        # not increment beyond the database invariant when that lease expires.
        await session.execute(
            update(ClimateIngestionRun)
            .where(
                ClimateIngestionRun.status == "running",
                ClimateIngestionRun.lease_expires_at < now,
                ClimateIngestionRun.attempt_count >= ClimateIngestionRun.max_attempts,
            )
            .values(
                status="failed",
                finished_at=now,
                next_attempt_at=None,
                lease_expires_at=None,
                worker_id=None,
                error_summary="Worker lease expired after the maximum number of attempts",
            )
        )
        # Persist terminal cleanup even when there is no other job to claim;
        # otherwise closing this session would roll the cleanup back.
        await session.commit()
        run = await session.scalar(
            select(ClimateIngestionRun)
            .where(
                ClimateIngestionRun.attempt_count < ClimateIngestionRun.max_attempts,
                or_(
                    (
                        (ClimateIngestionRun.status == "queued")
                        & (
                            ClimateIngestionRun.next_attempt_at.is_(None)
                            | (ClimateIngestionRun.next_attempt_at <= now)
                        )
                    ),
                    (
                        (ClimateIngestionRun.status == "running")
                        & ClimateIngestionRun.request_payload.is_not(None)
                        & (ClimateIngestionRun.lease_expires_at < now)
                    ),
                )
            )
            .order_by(ClimateIngestionRun.started_at, ClimateIngestionRun.id)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if run is None:
            return None
        run.status = "running"
        run.attempt_count += 1
        run.started_at = now
        run.finished_at = None
        run.next_attempt_at = None
        run.lease_expires_at = now + _LEASE_DURATION
        run.worker_id = worker_id
        await session.commit()
        return run.id


async def _renew_lease(
    session_factory: async_sessionmaker[AsyncSession],
    run_id: str,
    worker_id: str,
    stop_event: asyncio.Event,
) -> None:
    """Keep long-running provider retrievals leased to the current worker."""
    while not stop_event.is_set():
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=60)
        except TimeoutError:
            try:
                async with session_factory() as heartbeat_session:
                    result = await heartbeat_session.execute(
                        update(ClimateIngestionRun)
                        .where(
                            ClimateIngestionRun.id == run_id,
                            ClimateIngestionRun.status == "running",
                            ClimateIngestionRun.worker_id == worker_id,
                        )
                        .values(lease_expires_at=datetime.now(UTC) + _LEASE_DURATION)
                    )
                    await heartbeat_session.commit()
                    if getattr(result, "rowcount", 0) != 1:
                        return
            except Exception as exc:
                logger.warning(
                    "Climate ingestion lease heartbeat failed",
                    extra={"run_id": run_id, "exception_type": type(exc).__name__},
                )
                await asyncio.sleep(10)


async def _execute_claimed(
    session_factory: async_sessionmaker[AsyncSession],
    run_id: str,
    worker_id: str,
) -> str:
    """Execute one claimed job and return completed, retried or failed."""
    async with session_factory() as session:
        run = await session.get(ClimateIngestionRun, run_id)
        if run is None or run.status != "running" or run.worker_id != worker_id:
            return "failed"
        heartbeat_stop = asyncio.Event()
        heartbeat_task = asyncio.create_task(
            _renew_lease(session_factory, run_id, worker_id, heartbeat_stop)
        )
        try:
            if not run.request_payload:
                raise ValueError("queued climate job has no request payload")
            body = ClimateIngestionCreate.model_validate(run.request_payload)
            provider = _provider_for(body)
            if provider is None:
                raise RuntimeError("selected climate provider is not enabled")
            request = ClimateProviderRequest(
                start=body.start,
                end=body.end,
                point=body.point,
                area=body.area,
            )
            async with _provider_ingestion_guard(session, provider.provider_id):
                await persist_provider_measurements(
                    session,
                    organization_id=run.organization_id,
                    actor_user_id=run.started_by,
                    provider_id=provider.provider_id,
                    source_name=provider.source_name,
                    licence=provider.licence,
                    request=request,
                    measurements=provider.fetch(request),
                    area_label=body.area_label,
                    product_variant=(body.chirps_variant if body.provider == "chirps-v3" else None),
                    existing_run=run,
                )
                run.lease_expires_at = None
                run.worker_id = None
                await session.commit()
            return "completed"
        except Exception as exc:
            await session.rollback()
            current = await session.get(ClimateIngestionRun, run_id)
            if current is None:
                logger.error("Climate ingestion job disappeared: %s", run_id)
                return "failed"
            now = datetime.now(UTC)
            chirps_blocked = current.provider_id == "chirps-v3" and (
                isinstance(exc, ClimateProviderUnavailable)
                or (
                    isinstance(exc, HTTPException)
                    and exc.status_code == 503
                    and "cooldown is active" in str(exc.detail).casefold()
                )
            )
            safe_detail = (
                str(exc).strip()[:1800]
                if isinstance(exc, ClimateProviderUnavailable)
                else (
                    "CHIRPS provider cooldown is active"
                    if chirps_blocked
                    else "climate provider execution failed"
                )
            )
            error_type = "ClimateProviderUnavailable" if chirps_blocked else type(exc).__name__
            current.error_summary = f"{error_type}: {safe_detail}"[:2000]
            current.lease_expires_at = None
            current.worker_id = None
            current.records_inserted = 0
            if not chirps_blocked and current.attempt_count < current.max_attempts:
                delay = min(
                    _RETRY_MAX_SECONDS,
                    _RETRY_BASE_SECONDS * (2 ** max(0, current.attempt_count - 1)),
                )
                current.status = "queued"
                current.next_attempt_at = now + timedelta(seconds=delay)
                current.finished_at = None
                outcome = "retried"
            else:
                current.status = "failed"
                current.next_attempt_at = None
                current.finished_at = now
                outcome = "failed"
            await session.commit()
            logger.error(
                "Climate ingestion job attempt failed",
                extra={
                    "run_id": run_id,
                    "provider_id": current.provider_id,
                    "attempt": current.attempt_count,
                    "outcome": outcome,
                    "exception_type": type(exc).__name__,
                },
            )
            return outcome
        finally:
            heartbeat_stop.set()
            heartbeat_task.cancel()
            try:
                await heartbeat_task
            except asyncio.CancelledError:
                pass


async def process_pending_climate_ingestions(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    batch_size: int = 2,
    worker_id: str | None = None,
) -> ClimateIngestionBatchResult:
    """Claim and process a bounded batch of durable climate ingestion jobs."""
    if not 1 <= batch_size <= 20:
        raise ValueError("batch_size must be between 1 and 20")
    identity = worker_id or f"{socket.gethostname()}:{uuid.uuid4().hex[:12]}"
    claimed = completed = retried = failed = 0
    for _ in range(batch_size):
        run_id = await _claim_next(session_factory, identity)
        if run_id is None:
            break
        claimed += 1
        outcome = await _execute_claimed(session_factory, run_id, identity)
        if outcome == "completed":
            completed += 1
        elif outcome == "retried":
            retried += 1
        else:
            failed += 1
    return ClimateIngestionBatchResult(
        claimed=claimed,
        completed=completed,
        retried=retried,
        failed=failed,
    )


async def run_worker(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    batch_size: int = 2,
    poll_interval_seconds: float = 5.0,
) -> None:
    """Run until stopped by the process supervisor."""
    if poll_interval_seconds <= 0:
        raise ValueError("poll_interval_seconds must be positive")
    worker_id = f"{socket.gethostname()}:{uuid.uuid4().hex[:12]}"
    logger.info("Climate ingestion worker started: %s", worker_id)
    while True:
        result = await process_pending_climate_ingestions(
            session_factory,
            batch_size=batch_size,
            worker_id=worker_id,
        )
        if result.claimed:
            logger.info(
                "Climate ingestion batch: claimed=%s completed=%s retried=%s failed=%s",
                result.claimed,
                result.completed,
                result.retried,
                result.failed,
            )
        await asyncio.sleep(poll_interval_seconds)
