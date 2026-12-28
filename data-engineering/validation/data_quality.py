
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = (
    PROJECT_ROOT
    / "data-engineering"
    / "ingestion"
    / "aircraft_data.csv"
)


def validate_aircraft_data():

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Aircraft CSV not found: {CSV_PATH}"
        )

    df = pd.read_csv(CSV_PATH)

    print("\n========== SKYPULSE DATA QUALITY ==========")

    total_records = len(df)

    print("Total records:", total_records)

    if total_records == 0:
        raise ValueError("Aircraft dataset is empty.")

    required_columns = [
        "icao24",
        "latitude",
        "longitude",
        "velocity",
        "baro_altitude",
        "vertical_rate"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Critical data checks
    missing_ids = df["icao24"].isna().sum()

    duplicate_ids = df["icao24"].duplicated().sum()

    missing_coordinates = (
        df[["latitude", "longitude"]]
        .isna()
        .any(axis=1)
        .sum()
    )

    invalid_coordinates = (
        ~df["latitude"].between(-90, 90)
        | ~df["longitude"].between(-180, 180)
    ).sum()

    print("\n========== CRITICAL CHECKS ==========")

    print("Missing aircraft IDs:", missing_ids)
    print("Duplicate aircraft IDs:", duplicate_ids)
    print("Missing coordinates:", missing_coordinates)
    print("Invalid coordinates:", invalid_coordinates)

    # Physical value checks: warnings, not automatic failures
    speed_flags = df[
        (df["velocity"] < 0)
        | (df["velocity"] > 400)
    ]

    altitude_flags = df[
        (df["baro_altitude"] < -500)
        | (df["baro_altitude"] > 20000)
    ]

    vertical_rate_flags = df[
        df["vertical_rate"].abs() > 100
    ]

    print("\n========== PHYSICAL VALUE CHECKS ==========")

    print("Unusual speed records:", len(speed_flags))
    print("Unusual altitude records:", len(altitude_flags))
    print("Unusual vertical rate records:", len(vertical_rate_flags))

    # Fail pipeline only for critical integrity issues
    if (
        missing_ids > 0
        or duplicate_ids > 0
        or missing_coordinates > 0
        or invalid_coordinates > 0
    ):
        raise ValueError(
            "Critical data quality checks failed."
        )

    print("\nDATA QUALITY VALIDATION PASSED")


if __name__ == "__main__":
    validate_aircraft_data()
