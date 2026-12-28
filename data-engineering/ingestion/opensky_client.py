from pathlib import Path
import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_URL = "https://opensky-network.org/api/states/all"
# Automatic retry configuration
retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    status=3,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods={"GET"},
    respect_retry_after_header=True
)

session = requests.Session()

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)
session.mount("http://", adapter)
COLUMNS = [
    "icao24",
    "callsign",
    "origin_country",
    "time_position",
    "last_contact",
    "longitude",
    "latitude",
    "baro_altitude",
    "on_ground",
    "velocity",
    "true_track",
    "vertical_rate",
    "sensors",
    "geo_altitude",
    "squawk",
    "spi",
    "position_source"
]


def fetch_aircraft_data():
    print("Connecting to OpenSky...")
    response = session.get(
    API_URL,
    timeout=(5, 30)
)
    response.raise_for_status()

    payload = response.json()
    states = payload.get("states") or []

    print("Records received:", len(states))

    df = pd.DataFrame(states, columns=COLUMNS)

    return df, payload.get("time")


def clean_aircraft_data(df):
    # Remove extra spaces from callsigns
    df["callsign"] = df["callsign"].str.strip()

    # Remove aircraft without location coordinates
    df = df.dropna(subset=["latitude", "longitude"])

    # Remove invalid geographic coordinates
    df = df[
        df["latitude"].between(-90, 90)
        & df["longitude"].between(-180, 180)
    ]

    # Remove duplicate aircraft identifiers
    df = df.drop_duplicates(subset=["icao24"])

    return df

if __name__ == "__main__":

    df, snapshot_time = fetch_aircraft_data()

    if snapshot_time is None:
        raise ValueError("OpenSky did not provide a snapshot timestamp.")

    clean_df = clean_aircraft_data(df)

    # Convert OpenSky Unix timestamp to UTC datetime
    snapshot_datetime = pd.to_datetime(
        snapshot_time,
        unit="s",
        utc=True
    )

    # Store the same API snapshot time for every aircraft
    clean_df.insert(0, "snapshot_time", snapshot_datetime)

    print("\nSnapshot time:", snapshot_datetime)
    print("Clean records:", len(clean_df))

    print("\nFirst five aircraft:")
    print(
        clean_df[
            ["icao24", "callsign", "origin_country",
             "latitude", "longitude", "velocity"]
        ].head()
    )

    print("\nMissing values:")
    print(clean_df.isnull().sum())

    print("\nDATA QUALITY REPORT")

    missing_percentage = (
        clean_df.isnull().mean() * 100
    ).round(2)

    print(missing_percentage.sort_values(ascending=False))

    # Save CSV
    csv_path = (
        Path(__file__).resolve().parent / "aircraft_data.csv"
    )

    clean_df.to_csv(csv_path, index=False)

    print("\nDataset saved successfully!")