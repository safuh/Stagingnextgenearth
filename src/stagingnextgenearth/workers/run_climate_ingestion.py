"""Executable polling process for durable climate-provider ingestion."""

import argparse
import asyncio
import logging

from stagingnextgenearth.core.config import get_settings
from stagingnextgenearth.core.database import create_engine, create_session_factory

from .climate_ingestion import run_worker


async def _main(*, batch_size: int, poll_interval_seconds: float) -> None:
    settings = get_settings()
    if not settings.climate_ingestion_queue_enabled:
        raise RuntimeError("climate ingestion worker requires CLIMATE_INGESTION_QUEUE_ENABLED=true")
    engine = create_engine(settings)
    factory = create_session_factory(engine)
    try:
        await run_worker(
            factory,
            batch_size=batch_size,
            poll_interval_seconds=poll_interval_seconds,
        )
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Poll and execute queued climate-provider ingestion jobs."
    )
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--poll-interval-seconds", type=float, default=5.0)
    args = parser.parse_args()
    if not 1 <= args.batch_size <= 20:
        parser.error("--batch-size must be between 1 and 20")
    if args.poll_interval_seconds <= 0:
        parser.error("--poll-interval-seconds must be positive")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    asyncio.run(
        _main(
            batch_size=args.batch_size,
            poll_interval_seconds=args.poll_interval_seconds,
        )
    )


if __name__ == "__main__":
    main()
