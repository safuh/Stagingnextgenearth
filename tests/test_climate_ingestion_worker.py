"""Tests for durable climate-provider ingestion jobs."""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from stagingnextgenearth.climate_ingestion import ClimateProviderUnavailable
from stagingnextgenearth.core.config import Settings
from stagingnextgenearth.core.database import Base, create_engine, create_session_factory
from stagingnextgenearth.identity.models import User
from stagingnextgenearth.platform.models import ClimateIngestionRun, Organization
from stagingnextgenearth.workers import climate_ingestion as worker


def _queued_payload() -> dict[str, object]:
    return {
        "provider": "nasa-power",
        "start": "2026-01-01T00:00:00Z",
        "end": "2026-01-03T00:00:00Z",
        "point": {"latitude": -1.2, "longitude": 36.8},
    }


async def _database(tmp_path):
    settings = Settings.for_profile("test").model_copy(
        update={"database_url": f"sqlite+aiosqlite:///{tmp_path / 'climate-queue.db'}"}
    )
    engine = create_engine(settings)
    factory = create_session_factory(engine)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with factory() as session:
        user = User(
            id="worker-user",
            identifier="climate-worker@example.test",
            password_hash="not-used",
        )
        organization = Organization(
            id="worker-org",
            name="Climate Worker Lab",
            slug="climate-worker-lab",
            owner_user_id=user.id,
        )
        session.add_all([user, organization])
        await session.flush()
        session.add(
            ClimateIngestionRun(
                id="queued-run",
                organization_id=organization.id,
                provider_id="nasa-power",
                source_name="NASA POWER",
                requested_start=datetime(2026, 1, 1, tzinfo=UTC),
                requested_end=datetime(2026, 1, 3, tzinfo=UTC),
                requested_area={"point": {"latitude": -1.2, "longitude": 36.8}},
                request_payload=_queued_payload(),
                status="queued",
                attempt_count=0,
                max_attempts=2,
                started_by=user.id,
            )
        )
        await session.commit()
    return engine, factory


@pytest.mark.asyncio
async def test_worker_completes_queued_climate_ingestion(tmp_path, monkeypatch) -> None:
    engine, factory = await _database(tmp_path)

    @asynccontextmanager
    async def no_provider_lock(*_args, **_kwargs):
        yield

    async def persist(session, **kwargs):
        run = kwargs["existing_run"]
        run.status = "completed"
        run.records_received = 2
        run.records_inserted = 2
        run.finished_at = datetime.now(UTC)
        await session.flush()
        return run

    provider = SimpleNamespace(
        provider_id="nasa-power",
        source_name="NASA POWER",
        licence=None,
        fetch=lambda _request: None,
    )
    monkeypatch.setattr(worker, "_provider_for", lambda _body: provider)
    monkeypatch.setattr(worker, "_provider_ingestion_guard", no_provider_lock)
    monkeypatch.setattr(worker, "persist_provider_measurements", persist)

    try:
        result = await worker.process_pending_climate_ingestions(
            factory, batch_size=2, worker_id="test-worker"
        )
        assert result.claimed == 1
        assert result.completed == 1
        assert result.retried == 0
        assert result.failed == 0
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            assert run.status == "completed"
            assert run.attempt_count == 1
            assert run.records_inserted == 2
            assert run.lease_expires_at is None
            assert run.worker_id is None
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_worker_retries_then_marks_exhausted_climate_job_failed(
    tmp_path, monkeypatch
) -> None:
    engine, factory = await _database(tmp_path)

    def unavailable(_body):
        raise RuntimeError("provider temporarily unavailable")

    monkeypatch.setattr(worker, "_provider_for", unavailable)

    try:
        first = await worker.process_pending_climate_ingestions(
            factory, batch_size=1, worker_id="retry-worker"
        )
        assert first.claimed == 1
        assert first.retried == 1
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            assert run.status == "queued"
            assert run.attempt_count == 1
            assert run.next_attempt_at is not None
            assert run.finished_at is None
            run.next_attempt_at = datetime.now(UTC) - timedelta(seconds=1)
            await session.commit()

        second = await worker.process_pending_climate_ingestions(
            factory, batch_size=1, worker_id="retry-worker"
        )
        assert second.claimed == 1
        assert second.failed == 1
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            assert run.status == "failed"
            assert run.attempt_count == 2
            assert run.next_attempt_at is None
            assert run.finished_at is not None
            assert "RuntimeError" in (run.error_summary or "")
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_worker_reclaims_expired_climate_job_lease(tmp_path) -> None:
    engine, factory = await _database(tmp_path)
    try:
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            run.status = "running"
            run.worker_id = "dead-worker"
            run.lease_expires_at = datetime.now(UTC) - timedelta(minutes=1)
            await session.commit()

        claimed_id = await worker._claim_next(factory, "replacement-worker")
        assert claimed_id == "queued-run"
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            assert run.status == "running"
            assert run.worker_id == "replacement-worker"
            assert run.attempt_count == 1
            assert run.lease_expires_at is not None
            lease_expiry = run.lease_expires_at
            if lease_expiry.tzinfo is None:
                lease_expiry = lease_expiry.replace(tzinfo=UTC)
            assert lease_expiry > datetime.now(UTC)
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_chirps_provider_block_is_terminal_and_preserves_global_cooldown(
    tmp_path, monkeypatch
) -> None:
    engine, factory = await _database(tmp_path)

    provider = SimpleNamespace(
        provider_id="chirps-v3",
        source_name="CHIRPS v3",
        licence="CC-BY-4.0",
        fetch=lambda _request: None,
    )

    async def blocked_persist(*_args, **_kwargs):
        raise ClimateProviderUnavailable("CHIRPS returned HTTP 429; stop automated retries")

    monkeypatch.setattr(worker, "_provider_for", lambda _body: provider)
    monkeypatch.setattr(worker, "persist_provider_measurements", blocked_persist)

    try:
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            run.provider_id = "chirps-v3"
            await session.commit()
        result = await worker.process_pending_climate_ingestions(
            factory, batch_size=1, worker_id="chirps-worker"
        )
        assert result.claimed == 1
        assert result.failed == 1
        assert result.retried == 0
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            assert run.status == "failed"
            assert run.attempt_count == 1
            assert run.finished_at is not None
            assert run.next_attempt_at is None
            assert (run.error_summary or "").startswith("ClimateProviderUnavailable:")
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_worker_marks_expired_final_attempt_failed_without_exceeding_limit(tmp_path) -> None:
    engine, factory = await _database(tmp_path)
    try:
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            run.status = "running"
            run.attempt_count = run.max_attempts
            run.worker_id = "lost-final-worker"
            run.lease_expires_at = datetime.now(UTC) - timedelta(minutes=1)
            await session.commit()

        claimed_id = await worker._claim_next(factory, "replacement-worker")
        assert claimed_id is None
        async with factory() as session:
            run = await session.get(ClimateIngestionRun, "queued-run")
            assert run is not None
            assert run.status == "failed"
            assert run.attempt_count == run.max_attempts
            assert run.finished_at is not None
            assert run.lease_expires_at is None
            assert run.worker_id is None
            assert "maximum number of attempts" in (run.error_summary or "")
    finally:
        await engine.dispose()
