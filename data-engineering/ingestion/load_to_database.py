
import sys
from pathlib import Path

import pandas as pd
from psycopg2.extras import execute_values

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection

CSV_PATH = Path(__file__).resolve().parent / "aircraft_data.csv"

AIRCRAFT_COLUMNS = [
    "icao24", "callsign", "origin_country", "time_position",
    "last_contact", "longitude", "latitude", "baro_altitude",
    "on_ground", "velocity", "true_track", "vertical_rate",
    "geo_altitude", "squawk", "spi", "position_source"
]

SNAPSHOT_COLUMNS = ["snapshot_time"] + AIRCRAFT_COLUMNS


def load_aircraft_data():
    connection = None

    try:
        if not CSV_PATH.exists():
            raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

        df = pd.read_csv(CSV_PATH)

        missing_columns = [
            column for column in SNAPSHOT_COLUMNS
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(f"Missing CSV columns: {missing_columns}")

        df["snapshot_time"] = pd.to_datetime(
            df["snapshot_time"], utc=True, errors="raise"
        )

        df = df[SNAPSHOT_COLUMNS]

        rows = [
            tuple(None if pd.isna(value) else value for value in row)
            for row in df.itertuples(index=False, name=None)
        ]

        if not rows:
            raise ValueError("No aircraft records available.")

        latest_rows = [
            tuple(row[1:])
            for row in rows
        ]

        connection = get_connection()

        with connection.cursor() as cursor:

            # Update latest aircraft positions
            update_columns = [
                column for column in AIRCRAFT_COLUMNS
                if column != "icao24"
            ]

            update_clause = ", ".join(
                f"{column} = EXCLUDED.{column}"
                for column in update_columns
            )

            latest_query = f"""
                INSERT INTO aircraft ({", ".join(AIRCRAFT_COLUMNS)})
                VALUES %s
                ON CONFLICT (icao24)
                DO UPDATE SET {update_clause};
            """

            execute_values(cursor, latest_query, latest_rows)

            # Store historical observations without duplicates
            history_query = f"""
                INSERT INTO aircraft_snapshots
                ({", ".join(SNAPSHOT_COLUMNS)})
                VALUES %s
                ON CONFLICT (snapshot_time, icao24)
                DO NOTHING;
            """

            execute_values(cursor, history_query, rows)

        connection.commit()

        print(f"Latest aircraft records updated: {len(rows)}")
        print(f"Historical snapshot processed: {len(rows)}")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Data loading failed:", error)
        raise

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    load_aircraft_data()
