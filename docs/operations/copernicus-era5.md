# Copernicus ERA5 climate ingestion

The platform includes an optional Copernicus Climate Data Store (CDS) adapter
for hourly ERA5 single-level reanalysis. It complements (rather than replaces)
NASA POWER daily point observations and CHIRPS v3 daily precipitation rasters.

## Enablement

The current staging API image includes the production runtime dependencies
`cdsapi`, `xarray` and `netCDF4`. For a separate local environment, install the
project's locked dependencies with `uv sync`; do not install unpinned provider
packages independently of the project lockfile.

Create a CDS account, accept the ERA5 dataset terms in the CDS web interface,
and configure the official CDS API client credentials using the instructions
at <https://cds.climate.copernicus.eu/en/how-to-api>. Keep the token in the
runtime secret store or the operator's private CDS API configuration; never
commit it to the repository or expose it to the browser.

The adapter uses dataset `reanalysis-era5-single-levels`, NetCDF output, and
the official `cdsapi` client. Retrieval is blocking upstream work and is
executed off the asyncio event loop. The request window is capped (seven days
by default), and area extraction is capped (2,500 grid cells by default).
Increase these limits only after capacity, storage and CDS usage have been
reviewed.

## Supported defaults

| CDS variable | Platform variable |
|---|---|
| `2m_temperature` | `air_temperature_2m` |
| `total_precipitation` | `precipitation_hourly` |

ERA5 is hourly and grid-based. A point request selects the nearest grid cell
inside a small request envelope; an area request returns grid-cell
measurements. The adapter preserves the units reported by the source variable.
For ERA5 total precipitation this is metres of water equivalent per hourly
accumulation; it is not silently converted to millimetres or relabelled as a
daily total. Downstream analyses must explicitly convert units when required.

## Scientific and operational safeguards

- Dataset terms must be accepted by the CDS account before retrieval.
- Every output records dataset, source variable, citation, licence and temporal
  resolution in measurement metadata.
- Provider ingestion remains separate from platform quality review. Imported
  values must enter the existing pending-review workflow.
- ERA5 is a reanalysis product, not a direct station observation. Do not merge
  it with station observations without retaining source, resolution, units and
  quality status.
- CDS jobs may queue or fail. Operators should schedule ingestion with bounded
  windows, retry at the orchestration layer, and retain the returned request
  provenance.
- CDS request identifiers are not the NetCDF variable names: the adapter maps
  `2m_temperature` to `t2m` and `total_precipitation` to `tp`.
- NetCDF decoding uses the explicit `netcdf4` xarray backend and a short-lived
  private temporary file. Point extraction must handle scalar arrays as well
  as area grids.
- The current adapter supports ERA5 single-level variables only. It does not
  provide CMIP6 projections, ensemble uncertainty, bias correction or
  downscaling.

Official references:
- <https://cds.climate.copernicus.eu/en/how-to-api>
- <https://cds.climate.copernicus.eu/api/retrieve/v1/docs>
- <https://doi.org/10.24381/cds.adbb2d47>

## Staging acceptance record — 29 November 2026

After the CDS account accepted the ERA5 single-levels dataset terms, a bounded
request for `2m_temperature` at 2024-01-01 00:00 UTC over a one-cell area near
Nairobi returned a 25,615-byte NetCDF file. The file contained one `valid_time`,
one latitude, one longitude and the CDS NetCDF variable `t2m`. The application
decoder successfully normalized the file into one `air_temperature_2m`
measurement with unit `K` and the nearest grid-cell coordinates. The focused
Copernicus adapter suite passed (8 tests).

This is a provider retrieval/decoder smoke acceptance only. It is not an
authenticated organization API ingestion, independent quality review,
scientific validation, or public climate release. The durable worker remains
disabled until separately provisioned and accepted.
