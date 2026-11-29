"""Copernicus Climate Data Store ERA5 single-levels adapter.

This adapter uses the official CDS API client and normalizes NetCDF output into
provider-neutral measurements. It deliberately bounds retrieval windows and
spatial output; it does not bypass dataset licence acceptance or CDS account
requirements.
"""

import asyncio
import tempfile
from collections.abc import AsyncIterator, Callable, Mapping
from datetime import UTC, datetime, timedelta
from math import isfinite
from pathlib import Path
from typing import Any

from stagingnextgenearth.climate_ingestion import (
    ClimateMeasurement,
    ClimateProviderRequest,
)
from stagingnextgenearth.core.config import get_settings

ERA5_SINGLE_LEVELS_DATASET = "reanalysis-era5-single-levels"
COPERNICUS_CITATION = (
    "Copernicus Climate Change Service (C3S), ERA5 hourly data on single levels, "
    "https://doi.org/10.24381/cds.adbb2d47"
)

_DEFAULT_VARIABLES = {
    "2m_temperature": "air_temperature_2m",
    "total_precipitation": "precipitation_hourly",
}
# CDS request identifiers differ from the variable names stored in NetCDF.
_NETCDF_VARIABLE_NAMES = {
    "2m_temperature": "t2m",
    "total_precipitation": "tp",
}


class CopernicusERA5Provider:
    """Retrieve ERA5 hourly single-level fields for a point or small area.

    The official `cdsapi` client reads credentials from the standard CDS API
    configuration. Install the optional `cdsapi`, `xarray` and `netCDF4` libraries and configure the
    token outside application source control. Dataset terms must be accepted
    in the CDS web interface before retrieval.
    """

    provider_id = "copernicus-era5"
    source_name = "Copernicus C3S ERA5"
    licence = "Copernicus licence; see the dataset terms of use"

    def __init__(
        self,
        *,
        variables: Mapping[str, str] | None = None,
        max_days: int = 7,
        max_grid_cells: int = 2500,
        client_factory: Callable[[], Any] | None = None,
    ) -> None:
        selected = dict(variables or _DEFAULT_VARIABLES)
        if not selected or len(selected) > 10:
            raise ValueError("ERA5 requires between 1 and 10 variables")
        if any(not key.strip() or not value.strip() for key, value in selected.items()):
            raise ValueError("ERA5 variable identifiers and names must not be blank")
        if not 1 <= max_days <= 31 or max_grid_cells < 1:
            raise ValueError("ERA5 request limits are invalid")
        self.variables = selected
        self.max_days = max_days
        self.max_grid_cells = max_grid_cells
        self._client_factory = client_factory

    async def fetch(
        self, request: ClimateProviderRequest
    ) -> AsyncIterator[ClimateMeasurement]:
        """Yield ERA5 hourly measurements from a bounded CDS retrieval."""
        if (request.point is None) == (request.area is None):
            raise ValueError("ERA5 requests require exactly one point or bounding box")
        start = request.start.astimezone(UTC)
        end = request.end.astimezone(UTC)
        retrieval_start = start.replace(minute=0, second=0, microsecond=0)
        last_instant = end - timedelta(microseconds=1)
        if last_instant < retrieval_start:
            raise ValueError("request must cover at least one hourly interval")
        self._validate_window(request)
        self._validate_area_size(request)
        cds_request = self._build_request(request, retrieval_start, last_instant)
        content = await asyncio.to_thread(self._retrieve, cds_request)
        for item in self._decode(content, request, start, end):
            yield item

    def _build_request(
        self, request: ClimateProviderRequest, start: datetime, last: datetime
    ) -> dict[str, object]:
        if (request.point is None) == (request.area is None):
            raise ValueError("ERA5 requests require exactly one point or bounding box")
        days = [
            start.date() + timedelta(days=i)
            for i in range((last.date() - start.date()).days + 1)
        ]
        result: dict[str, object] = {
            "product_type": ["reanalysis"],
            "variable": list(self.variables),
            "year": sorted({f"{day.year:04d}" for day in days}),
            "month": sorted({f"{day.month:02d}" for day in days}),
            "day": sorted({f"{day.day:02d}" for day in days}),
            "time": [f"{hour:02d}:00" for hour in range(24)],
            "data_format": "netcdf",
            "download_format": "unarchived",
        }
        if request.point is not None:
            point = request.point
            # A small envelope is used because ERA5 is a grid product.
            result["area"] = [
                min(90.0, point.latitude + 0.1),
                max(-180.0, point.longitude - 0.1),
                max(-90.0, point.latitude - 0.1),
                min(180.0, point.longitude + 0.1),
            ]
        else:
            assert request.area is not None
            result["area"] = [
                request.area.north,
                request.area.west,
                request.area.south,
                request.area.east,
            ]
        return result

    def _validate_window(self, request: ClimateProviderRequest) -> None:
        start = request.start.astimezone(UTC).replace(
            minute=0, second=0, microsecond=0
        )
        last = request.end.astimezone(UTC) - timedelta(microseconds=1)
        if last < start:
            raise ValueError("request must cover at least one hourly interval")
        day_count = (last.date() - start.date()).days + 1
        if day_count > self.max_days:
            raise ValueError(f"ERA5 request exceeds the {self.max_days}-day limit")

    def _validate_area_size(self, request: ClimateProviderRequest) -> None:
        if request.area is None:
            return
        # ERA5 single-levels has a nominal 0.25-degree grid. This conservative
        # estimate rejects oversized requests before submitting a costly CDS job.
        latitude_cells = int((request.area.north - request.area.south) / 0.25) + 2
        longitude_cells = int((request.area.east - request.area.west) / 0.25) + 2
        if latitude_cells * longitude_cells > self.max_grid_cells:
            raise ValueError(
                f"ERA5 area exceeds the {self.max_grid_cells}-cell request limit"
            )

    def _retrieve(self, request: dict[str, object]) -> bytes:
        factory = self._client_factory
        if factory is None:
            try:
                import cdsapi
            except ImportError as exc:
                raise RuntimeError(
                    "Copernicus ERA5 retrieval requires the optional CDS and NetCDF libraries"
                ) from exc
            settings = get_settings()
            if settings.cdsapi_key is not None:
                api_key = settings.cdsapi_key.get_secret_value()
                api_url = str(settings.cdsapi_url)
                def factory():
                    return cdsapi.Client(url=api_url, key=api_key)
            else:
                factory = cdsapi.Client
        with tempfile.TemporaryDirectory(prefix="nextgen-era5-") as directory:
            target = Path(directory) / "era5.nc"
            factory().retrieve(ERA5_SINGLE_LEVELS_DATASET, request, str(target))
            if not target.is_file() or target.stat().st_size == 0:
                raise ValueError("Copernicus CDS completed without a NetCDF result")
            return target.read_bytes()

    def _decode(
        self,
        content: bytes,
        request: ClimateProviderRequest,
        start: datetime,
        end: datetime,
    ) -> list[ClimateMeasurement]:
        try:
            import importlib

            xr = importlib.import_module("xarray")
        except ImportError as exc:
            raise RuntimeError(
                "ERA5 NetCDF decoding requires the project xarray and netCDF4 dependencies"
            ) from exc
        measurements: list[ClimateMeasurement] = []
        # The netCDF4 xarray backend requires a filesystem path; a BytesIO
        # object is not a supported input for this engine. Keep the temporary
        # file private and short-lived, and never persist provider data here.
        with tempfile.TemporaryDirectory(prefix="nextgen-era5-decode-") as directory:
            source = Path(directory) / "era5.nc"
            source.write_bytes(content)
            with xr.open_dataset(source, engine="netcdf4") as dataset:
                latitude_name = "latitude" if "latitude" in dataset.coords else "lat"
                longitude_name = "longitude" if "longitude" in dataset.coords else "lon"
                time_name = "valid_time" if "valid_time" in dataset.coords else "time"
                for source_variable, canonical_variable in self.variables.items():
                    netcdf_variable = _NETCDF_VARIABLE_NAMES.get(
                        source_variable, source_variable
                    )
                    if netcdf_variable not in dataset.data_vars:
                        raise ValueError(
                            "Copernicus NetCDF is missing variable "
                            f"{netcdf_variable!r} for requested field {source_variable!r}"
                        )
                    field = dataset[netcdf_variable]
                    unit = str(field.attrs.get("units", "")).strip()
                    if not unit:
                        raise ValueError(
                            f"Copernicus NetCDF is missing units for {source_variable!r}"
                        )
                    for timestamp in dataset[time_name].values:
                        observed_at = datetime.fromtimestamp(
                            timestamp.astype("datetime64[s]").astype(int), UTC
                        )
                        if observed_at < start or observed_at >= end:
                            continue
                        frame = field.sel({time_name: timestamp})
                        if request.point is not None:
                            frame = frame.sel(
                                {
                                    latitude_name: request.point.latitude,
                                    longitude_name: request.point.longitude,
                                },
                                method="nearest",
                            )
                        if frame.size > self.max_grid_cells:
                            raise ValueError(
                                f"ERA5 area exceeds the {self.max_grid_cells}-cell limit"
                            )
                        if frame.ndim == 0:
                            records = [
                                {
                                    "value": frame.item(),
                                    latitude_name: frame[latitude_name].item(),
                                    longitude_name: frame[longitude_name].item(),
                                }
                            ]
                        else:
                            table = frame.to_dataframe(name="value").reset_index()
                            records = table.to_dict(orient="records")
                        for record in records:
                            value = float(record["value"])
                            if not isfinite(value):
                                continue
                            latitude = float(record[latitude_name])
                            longitude = float(record[longitude_name])
                            record_id = (
                                f"{source_variable}:{observed_at.isoformat()}:"
                                f"{latitude:.5f}:{longitude:.5f}"
                            )
                            measurements.append(
                                ClimateMeasurement(
                                    provider_record_id=record_id,
                                    observed_at=observed_at,
                                    variable=canonical_variable,
                                    value=value,
                                    unit=unit,
                                    latitude=latitude,
                                    longitude=longitude,
                                    metadata={
                                        "provider_dataset": ERA5_SINGLE_LEVELS_DATASET,
                                        "provider_variable": source_variable,
                                        "citation": COPERNICUS_CITATION,
                                        "licence": self.licence,
                                        "temporal_resolution": "hourly",
                                        "spatial_resolution": "ERA5 native grid",
                                    },
                                )
                            )
        return measurements
