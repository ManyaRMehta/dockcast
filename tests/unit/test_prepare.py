import pandas as pd
import pytest

from dockcast.ml.prepare import (
    REQUIRED_TRIP_COLUMNS,
    aggregate_station_flows,
    floor_to_forecast_bucket,
    load_trip_csv,
)


def test_load_trip_csv_normalizes_required_columns(tmp_path):
    csv_path = tmp_path / "trips.csv"
    csv_path.write_text(
        "ride_id,started_at,ended_at,start_station_id,end_station_id\n"
        "ride-1,2026-06-17 14:21:40.339,2026-06-17 14:43:17.583,B32037,C3298\n"
        "ride-2,2026-06-03 16:29:12.311,2026-06-03 16:43:19.751,A32023,\n"
    )

    trips = load_trip_csv(csv_path)

    assert list(trips.columns) == list(REQUIRED_TRIP_COLUMNS)
    assert len(trips) == 2
    assert pd.api.types.is_datetime64_any_dtype(trips["started_at"])
    assert pd.api.types.is_datetime64_any_dtype(trips["ended_at"])
    assert trips.loc[0, "start_station_id"] == "B32037"
    assert pd.isna(trips.loc[1, "end_station_id"])


def test_load_trip_csv_rejects_missing_required_column(tmp_path):
    csv_path = tmp_path / "trips.csv"
    csv_path.write_text(
        "started_at,ended_at,start_station_id\n"
        "2026-06-17 14:21:40.339,2026-06-17 14:43:17.583,B32037\n"
    )

    with pytest.raises(ValueError, match="end_station_id"):
        load_trip_csv(csv_path)

def test_floor_to_forecast_bucket_uses_30_minute_boundaries():
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-06-17 14:00:00",
                "2026-06-17 14:21:40",
                "2026-06-17 14:29:59",
                "2026-06-17 14:30:00",
                "2026-06-17 14:43:17",
            ]
        )
    )

    buckets = floor_to_forecast_bucket(timestamps)

    expected = pd.Series(
        pd.to_datetime(
            [
                "2026-06-17 14:00:00",
                "2026-06-17 14:00:00",
                "2026-06-17 14:00:00",
                "2026-06-17 14:30:00",
                "2026-06-17 14:30:00",
            ]
        )
    )

    pd.testing.assert_series_equal(buckets, expected)


def test_floor_to_forecast_bucket_rejects_invalid_size():
    timestamps = pd.Series(pd.to_datetime(["2026-06-17 14:21:40"]))

    with pytest.raises(ValueError, match="greater than zero"):
        floor_to_forecast_bucket(timestamps, minutes=0)

def test_aggregate_station_flows_counts_arrivals_and_departures():
    trips = pd.DataFrame(
        {
            "started_at": pd.to_datetime(
                [
                    "2026-06-01 08:05:00",
                    "2026-06-01 08:25:00",
                    "2026-06-01 08:32:00",
                    "2026-06-01 08:40:00",
                    "2026-06-01 08:45:00",
                ]
            ),
            "ended_at": pd.to_datetime(
                [
                    "2026-06-01 08:20:00",
                    "2026-06-01 08:35:00",
                    "2026-06-01 08:48:00",
                    "2026-06-01 08:50:00",
                    "2026-06-01 08:55:00",
                ]
            ),
            "start_station_id": ["A", "A", "B", "A", None],
            "end_station_id": ["B", "B", "A", None, "A"],
        }
    )

    flows = aggregate_station_flows(trips)

    expected = pd.DataFrame(
        {
            "station_id": ["A", "B", "A", "B"],
            "bucket_start": pd.to_datetime(
                [
                    "2026-06-01 08:00:00",
                    "2026-06-01 08:00:00",
                    "2026-06-01 08:30:00",
                    "2026-06-01 08:30:00",
                ]
            ),
            "departures": [2, 0, 1, 1],
            "arrivals": [0, 1, 2, 1],
            "net_flow": [-2, 1, 1, 0],
        }
    )

    pd.testing.assert_frame_equal(flows, expected)