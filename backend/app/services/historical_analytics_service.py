
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


def get_historical_snapshots():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    DATE_TRUNC('minute', snapshot_time)
                        AS snapshot_minute,
                    COUNT(*) AS aircraft_records,
                    COUNT(DISTINCT icao24) AS unique_aircraft,
                    COUNT(DISTINCT origin_country) AS countries
                FROM aircraft_snapshots
                GROUP BY 1
                ORDER BY 1;
            """)

            columns = [d[0] for d in cursor.description]
            rows = cursor.fetchall()

            return [dict(zip(columns, row)) for row in rows]

    finally:
        connection.close()


def get_historical_countries():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    origin_country,
                    COUNT(*) AS total_observations,
                    COUNT(DISTINCT icao24) AS unique_aircraft,
                    ROUND(AVG(velocity)::numeric, 2)
                        AS average_speed
                FROM aircraft_snapshots
                WHERE origin_country IS NOT NULL
                GROUP BY origin_country
                ORDER BY total_observations DESC
                LIMIT 20;
            """)

            columns = [d[0] for d in cursor.description]
            rows = cursor.fetchall()

            return [dict(zip(columns, row)) for row in rows]

    finally:
        connection.close()


def get_historical_country_comparison():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    DATE_TRUNC('minute', snapshot_time)
                        AS snapshot_minute,

                    COUNT(*) FILTER (
                        WHERE origin_country = 'India'
                    ) AS india_records,

                    COUNT(*) FILTER (
                        WHERE origin_country = 'United States'
                    ) AS us_records

                FROM aircraft_snapshots

                GROUP BY 1
                ORDER BY 1;
            """)

            columns = [d[0] for d in cursor.description]
            rows = cursor.fetchall()

            return [dict(zip(columns, row)) for row in rows]

    finally:
        connection.close()


def get_historical_data_quality():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    COUNT(*) AS total_records,

                    COUNT(*) FILTER (
                        WHERE latitude IS NULL
                           OR longitude IS NULL
                    ) AS missing_coordinates,

                    COUNT(*) FILTER (
                        WHERE latitude NOT BETWEEN -90 AND 90
                           OR longitude NOT BETWEEN -180 AND 180
                    ) AS invalid_coordinates,

                    COUNT(*) FILTER (
                        WHERE velocity IS NULL
                    ) AS missing_velocity,

                    COUNT(*) FILTER (
                        WHERE baro_altitude < 0
                    ) AS negative_baro_altitude,

                    COUNT(*) FILTER (
                        WHERE geo_altitude < 0
                    ) AS negative_geo_altitude,

                    COUNT(*) FILTER (
                        WHERE icao24 IS NULL
                    ) AS missing_icao24

                FROM aircraft_snapshots;
            """)

            columns = [d[0] for d in cursor.description]
            row = cursor.fetchone()

            return dict(zip(columns, row))

    finally:
        connection.close()
