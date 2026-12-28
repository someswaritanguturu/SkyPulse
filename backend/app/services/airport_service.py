
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


AIRPORTS = [
    {"code": "DEL", "name": "Indira Gandhi International", "latitude": 28.5562, "longitude": 77.1000},
    {"code": "BOM", "name": "Chhatrapati Shivaji Maharaj International", "latitude": 19.0896, "longitude": 72.8656},
    {"code": "BLR", "name": "Kempegowda International", "latitude": 13.1986, "longitude": 77.7066},
    {"code": "LHR", "name": "London Heathrow", "latitude": 51.4700, "longitude": -0.4543},
    {"code": "JFK", "name": "John F. Kennedy International", "latitude": 40.6413, "longitude": -73.7781}
]


def get_airport_activity(radius_km=50):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            results = []

            for airport in AIRPORTS:
                cursor.execute("""
                    SELECT
                        COUNT(*) AS aircraft_count,
                        COUNT(*) FILTER (
                            WHERE on_ground = FALSE
                        ) AS airborne,
                        COUNT(*) FILTER (
                            WHERE on_ground = TRUE
                        ) AS on_ground
                    FROM aircraft
                    WHERE (
                        6371 * ACOS(
                            LEAST(1.0, GREATEST(-1.0,
                                COS(RADIANS(%s))
                                * COS(RADIANS(latitude))
                                * COS(RADIANS(longitude) - RADIANS(%s))
                                + SIN(RADIANS(%s))
                                * SIN(RADIANS(latitude))
                            ))
                        )
                    ) <= %s;
                """, (
                    airport["latitude"],
                    airport["longitude"],
                    airport["latitude"],
                    radius_km
                ))

                counts = cursor.fetchone()

                results.append({
                    **airport,
                    "radius_km": radius_km,
                    "aircraft_count": counts[0],
                    "airborne": counts[1],
                    "on_ground": counts[2]
                })

            return results

    finally:
        connection.close()
