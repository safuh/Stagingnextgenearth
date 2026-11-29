"""Tests for the Copernicus ERA5 request planner and adapter boundaries."""

from datetime import UTC, datetime, timedelta

import pytest

from stagingnextgenearth.climate_ingestion import (
    ClimateBoundingBox,
    ClimatePoint,
    ClimateProviderRequest,
)
from stagingnextgenearth.providers.copernicus import (
    CopernicusERA5Provider,
)


def _request(**kwargs):
    return ClimateProviderRequest(
        start=datetime(2026, 1, 1, tzinfo=UTC),
        end=datetime(2026, 1, 2, tzinfo=UTC),
        **kwargs,
    )


def test_era5_builds_bounded_point_request() -> None:
    provider = CopernicusERA5Provider()
    request = _request(point=ClimatePoint(latitude=-1.28, longitude=36.82))
    payload = provider._build_request(
        request, request.start, request.end - timedelta(microseconds=1)
    )

    assert payload["product_type"] == ["reanalysis"]
    assert payload["variable"] == ["2m_temperature", "total_precipitation"]
    assert payload["year"] == ["2026"]
    assert payload["month"] == ["01"]
    assert payload["day"] == ["01"]
    assert len(payload["time"]) == 24
    assert payload["area"] == pytest.approx([-1.18, 36.72, -1.38, 36.92])
    assert payload["data_format"] == "netcdf"


def test_era5_builds_area_in_cds_north_west_south_east_order() -> None:
    provider = CopernicusERA5Provider()
    request = _request(
        area=ClimateBoundingBox(west=34, south=-5, east=42, north=5)
    )
    payload = provider._build_request(request, request.start, request.end)
    assert payload["area"] == [5, 34, -5, 42]


def test_era5_rejects_unbounded_or_ambiguous_spatial_requests() -> None:
    provider = CopernicusERA5Provider()
    request = _request()
    with pytest.raises(ValueError, match="exactly one"):
        provider._build_request(request, request.start, request.end)


def test_era5_enforces_small_retrieval_window() -> None:
    provider = CopernicusERA5Provider(max_days=2)
    request = ClimateProviderRequest(
        start=datetime(2026, 1, 1, tzinfo=UTC),
        end=datetime(2026, 1, 4, tzinfo=UTC),
        point=ClimatePoint(latitude=-1.28, longitude=36.82),
    )
    with pytest.raises(ValueError, match="2-day limit"):
        provider._validate_area_size(request)
        # The time-window guard runs before any CDS client is constructed.
        provider._validate_window(request)



def test_era5_rejects_area_that_exceeds_cell_budget_before_submission() -> None:
    provider = CopernicusERA5Provider(max_grid_cells=100)
    request = _request(
        area=ClimateBoundingBox(west=34, south=-5, east=42, north=5)
    )
    with pytest.raises(ValueError, match="cell request limit"):
        provider._validate_area_size(request)


def test_era5_preserves_hourly_request_boundaries() -> None:
    provider = CopernicusERA5Provider()
    request = ClimateProviderRequest(
        start=datetime(2026, 1, 1, 12, 30, tzinfo=UTC),
        end=datetime(2026, 1, 1, 14, 15, tzinfo=UTC),
        point=ClimatePoint(latitude=-1.28, longitude=36.82),
    )
    provider._validate_window(request)
    payload = provider._build_request(
        request,
        request.start.replace(minute=0),
        request.end - timedelta(microseconds=1),
    )
    assert payload["day"] == ["01"]


def test_era5_uses_configured_cds_credentials(monkeypatch) -> None:
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    from pydantic import SecretStr

    from stagingnextgenearth.providers import copernicus

    received: dict[str, str] = {}

    class FakeClient:
        def __init__(self, *, url: str, key: str) -> None:
            received["url"] = url
            received["key"] = key

        def retrieve(self, dataset: str, request: dict, target: str) -> None:
            assert dataset == "reanalysis-era5-single-levels"
            Path(target).write_bytes(b"fake-data")

    monkeypatch.setattr(
        copernicus,
        "get_settings",
        lambda: SimpleNamespace(
            cdsapi_url="https://cds.climate.copernicus.eu/api",
            cdsapi_key=SecretStr("dummy-key"),
        ),
    )
    monkeypatch.setitem(sys.modules, "cdsapi", SimpleNamespace(Client=FakeClient))

    assert CopernicusERA5Provider()._retrieve({}) == b"fake-data"
    assert received == {
        "url": "https://cds.climate.copernicus.eu/api",
        "key": "dummy-key",
    }


def test_era5_decodes_netcdf4_file_into_measurement(tmp_path) -> None:
    netcdf4 = pytest.importorskip("netCDF4")
    source = tmp_path / "era5.nc"
    with netcdf4.Dataset(source, "w") as dataset:
        dataset.createDimension("valid_time", 1)
        dataset.createDimension("latitude", 1)
        dataset.createDimension("longitude", 1)
        times = dataset.createVariable("valid_time", "i8", ("valid_time",))
        times.units = "hours since 2024-01-01 00:00:00"
        times[:] = [0]
        latitudes = dataset.createVariable("latitude", "f4", ("latitude",))
        latitudes[:] = [-1.25]
        longitudes = dataset.createVariable("longitude", "f4", ("longitude",))
        longitudes[:] = [36.75]
        temperature = dataset.createVariable(
            "t2m", "f4", ("valid_time", "latitude", "longitude")
        )
        temperature.units = "K"
        temperature[:] = [[[299.15]]]
        precipitation = dataset.createVariable(
            "tp", "f4", ("valid_time", "latitude", "longitude")
        )
        precipitation.units = "m"
        precipitation[:] = [[[0.001]]]

    request = ClimateProviderRequest(
        start=datetime(2024, 1, 1, tzinfo=UTC),
        end=datetime(2024, 1, 1, 1, tzinfo=UTC),
        point=ClimatePoint(latitude=-1.3, longitude=36.8),
    )
    provider = CopernicusERA5Provider()
    measurements = provider._decode(
        source.read_bytes(), request, request.start, request.end
    )

    assert len(measurements) == 2
    by_variable = {item.variable: item for item in measurements}
    assert by_variable["air_temperature_2m"].value == pytest.approx(299.15)
    assert by_variable["air_temperature_2m"].unit == "K"
    assert by_variable["precipitation_hourly"].value == pytest.approx(0.001)
    assert by_variable["precipitation_hourly"].unit == "m"
    assert by_variable["air_temperature_2m"].latitude == pytest.approx(-1.25)
    assert by_variable["air_temperature_2m"].longitude == pytest.approx(36.75)
    assert (
        by_variable["air_temperature_2m"].metadata["provider_dataset"]
        == "reanalysis-era5-single-levels"
    )
