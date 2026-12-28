
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


def get_all_aircraft(limit=100):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    icao24,
                    callsign,
                    origin_country,
                    longitude,
                    latitude,
                    baro_altitude,
                    velocity,
                    on_ground
                FROM aircraft
                WHERE longitude IS NOT NULL
                  AND latitude IS NOT NULL
                LIMIT %s;
                """,
                (limit,)
            )

            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()

            return [
                dict(zip(columns, row))
                for row in rows
            ]

    finally:
        connection.close()
