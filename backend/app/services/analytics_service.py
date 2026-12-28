
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


def get_aircraft_summary():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    COUNT(*) AS total_aircraft,
                    COUNT(DISTINCT origin_country) AS total_countries,
                    COUNT(*) FILTER (WHERE on_ground = FALSE) AS airborne,
                    COUNT(*) FILTER (WHERE on_ground = TRUE) AS on_ground,
                    ROUND(AVG(velocity)::numeric, 2) AS average_speed
                FROM aircraft;
            """)

            columns = [description[0] for description in cursor.description]
            row = cursor.fetchone()

            return dict(zip(columns, row))

    finally:
        connection.close()


def get_country_traffic():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    origin_country,
                    COUNT(*) AS aircraft_count,
                    COUNT(*) FILTER (
                        WHERE on_ground = FALSE
                    ) AS airborne
                FROM aircraft
                WHERE origin_country IS NOT NULL
                GROUP BY origin_country
                ORDER BY aircraft_count DESC
                LIMIT 20;
            """)

            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()

            return [
                dict(zip(columns, row))
                for row in rows
            ]

    finally:
        connection.close()

def get_flight_hotspots():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    FLOOR(latitude * 2) / 2.0 + 0.25
                        AS hotspot_latitude,

                    FLOOR(longitude * 2) / 2.0 + 0.25
                        AS hotspot_longitude,

                    COUNT(*) AS aircraft_count,

                    ROUND(AVG(velocity)::numeric, 2)
                        AS average_speed

                FROM aircraft

                WHERE on_ground = FALSE
                  AND latitude IS NOT NULL
                  AND longitude IS NOT NULL

                GROUP BY 1, 2

                HAVING COUNT(*) >= 3

                ORDER BY aircraft_count DESC

                LIMIT 20;
            """)

            columns = [
                description[0]
                for description in cursor.description
            ]

            rows = cursor.fetchall()

            return [
                dict(zip(columns, row))
                for row in rows
            ]

    finally:
        connection.close()
