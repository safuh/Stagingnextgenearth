# Climate ingestion worker operations

## Runtime architecture

The API persists accepted climate ingestion requests in `climate_ingestion_runs`. A dedicated Render background worker polls the same PostgreSQL database, atomically claims due jobs, renews leases during provider I/O, records observations and provenance, and retries transient failures within the configured attempt budget. Expired leases are recoverable after worker restarts.

The worker runs independently from the web/API processes using `python -m stagingnextgenearth.workers.run_climate_ingestion --batch-size 2 --poll-interval-seconds 5`. It uses a bounded batch size and a five-second idle poll. Render process health and worker logs provide process-level monitoring; queue/run status remains visible through the authenticated climate ingestion API.

## Provider runtime

The worker image includes Rasterio for CHIRPS GeoTIFF extraction and CDS API, xarray and netCDF4 for Copernicus ERA5 NetCDF retrieval and decoding. NASA POWER and CHIRPS do not require private provider credentials. Copernicus credentials are injected at runtime as `CDSAPI_URL` and `CDSAPI_KEY`; they are not committed to the repository.

## Staging configuration

- `ENVIRONMENT=production` enables production-safe settings and structured logging.
- `DEPLOYMENT_STAGE=staging` retains staging-only identity and demo policies.
- `CLIMATE_INGESTION_QUEUE_ENABLED=true` must be enabled on both the worker and API only after the worker is deployed and connected to the same database.
- `DATABASE_URL` is injected from the existing `nextgen-postgres` Render database.
- `JWT_SECRET_KEY` is generated independently for the worker to satisfy shared settings validation; the worker does not issue user tokens.
- SMTP is intentionally not configured and is not required for this worker.

## Operational acceptance

1. Confirm the Render worker is live and logs `Climate ingestion worker started`.
2. Enable the queue flag on the API service after the worker is live.
3. Submit a bounded NASA POWER point request and verify the run transitions from queued to succeeded with persisted observations.
4. Submit a CHIRPS request within the supported date/area limits and verify raster decoding and provenance.
5. If Copernicus credentials are configured, submit a bounded ERA5 request and verify NetCDF decoding.
6. Verify retry/lease recovery through worker tests; do not use live provider requests as a substitute for deterministic tests.
7. Keep public climate releases gated by data-quality, licensing, provenance and editorial review. Synthetic staging fixtures must remain clearly labelled and must never be represented as provider observations.
