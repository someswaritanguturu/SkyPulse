
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


MAX_SPEED = 400
MAX_ALTITUDE = 20000
MAX_VERTICAL_RATE = 100


def detect_anomalies():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    icao24,
                    callsign,
                    origin_country,
                    latitude,
                    longitude,
                    baro_altitude,
                    velocity,
                    vertical_rate,
                    on_ground
                FROM aircraft
                WHERE on_ground = FALSE
            """)

            columns = [
                description[0]
                for description in cursor.description
            ]

            rows = cursor.fetchall()
            results = []

            for row in rows:
                aircraft = dict(zip(columns, row))

                data_quality_alerts = []
                flight_alerts = []

                speed = aircraft["velocity"]
                altitude = aircraft["baro_altitude"]
                vertical_rate = aircraft["vertical_rate"]

                if speed is not None and speed > MAX_SPEED:
                    data_quality_alerts.append(
                        "Speed exceeds configured plausibility threshold"
                    )

                if altitude is not None and altitude > MAX_ALTITUDE:
                    data_quality_alerts.append(
                        "Altitude exceeds configured plausibility threshold"
                    )

                if speed is not None and speed < 0:
                    data_quality_alerts.append(
                        "Negative speed measurement"
                    )

                if vertical_rate is not None and abs(vertical_rate) > MAX_VERTICAL_RATE:
                    data_quality_alerts.append(
                        "Vertical rate exceeds configured plausibility threshold"
                    )

                if (
                    vertical_rate is not None
                    and 30 < abs(vertical_rate) <= MAX_VERTICAL_RATE
                ):
                    flight_alerts.append(
                        "Unusual vertical movement"
                    )

                if data_quality_alerts or flight_alerts:
                    aircraft["data_quality_alerts"] = data_quality_alerts
                    aircraft["flight_alerts"] = flight_alerts

                    results.append(aircraft)

            return results

    finally:
        connection.close()
