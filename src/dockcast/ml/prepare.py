from pathlib import Path

import pandas as pd

REQUIRED_TRIP_COLUMNS = (
    "started_at",
    "ended_at",
    "start_station_id",
    "end_station_id",
)


def load_trip_csv(path: str | Path) -> pd.DataFrame:
    path = Path(path)

    header = pd.read_csv(path, nrows=0)
    missing_columns = [
        column for column in REQUIRED_TRIP_COLUMNS if column not in header.columns
    ]

    if missing_columns:
        raise ValueError(
            "Unsupported Bluebikes trip schema. "
            f"Missing required columns: {', '.join(missing_columns)}"
        )

    trips = pd.read_csv(
        path,
        usecols=list(REQUIRED_TRIP_COLUMNS),
        dtype={
            "start_station_id": "string",
            "end_station_id": "string",
        },
    )

    trips["started_at"] = pd.to_datetime(trips["started_at"], errors="raise")
    trips["ended_at"] = pd.to_datetime(trips["ended_at"], errors="raise")

    return trips.loc[:, list(REQUIRED_TRIP_COLUMNS)]

def floor_to_forecast_bucket(timestamps: pd.Series, minutes: int = 30) -> pd.Series:
    if minutes <= 0:
        raise ValueError("Bucket size must be greater than zero.")

    return timestamps.dt.floor(f"{minutes}min")

def aggregate_station_flows(
    trips: pd.DataFrame,
    minutes: int = 30,
) -> pd.DataFrame:
    departures = (
        trips.loc[
            trips["start_station_id"].notna(),
            ["started_at", "start_station_id"],
        ]
        .assign(
            bucket_start=lambda df: floor_to_forecast_bucket(
                df["started_at"], minutes
            )
        )
        .groupby(["start_station_id", "bucket_start"], as_index=False)
        .size()
        .rename(
            columns={
                "start_station_id": "station_id",
                "size": "departures",
            }
        )
    )

    arrivals = (
        trips.loc[
            trips["end_station_id"].notna(),
            ["ended_at", "end_station_id"],
        ]
        .assign(
            bucket_start=lambda df: floor_to_forecast_bucket(
                df["ended_at"], minutes
            )
        )
        .groupby(["end_station_id", "bucket_start"], as_index=False)
        .size()
        .rename(
            columns={
                "end_station_id": "station_id",
                "size": "arrivals",
            }
        )
    )

    flows = departures.merge(
        arrivals,
        on=["station_id", "bucket_start"],
        how="outer",
    )

    flows[["departures", "arrivals"]] = (
        flows[["departures", "arrivals"]].fillna(0).astype(int)
    )

    flows["net_flow"] = flows["arrivals"] - flows["departures"]

    return (
        flows[
            [
                "station_id",
                "bucket_start",
                "departures",
                "arrivals",
                "net_flow",
            ]
        ]
        .sort_values(["bucket_start", "station_id"])
        .reset_index(drop=True)
    )