
import sys
import json
from pathlib import Path

# Locate project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection

# SQL analytics queries
QUERIES = {
    "overview": """
        SELECT * FROM v_aircraft_overview;
    """,

    "country_traffic": """
        SELECT *
        FROM v_country_traffic
        LIMIT 10;
    """,

    "flight_status": """
        SELECT * FROM v_flight_status;
    """,

    "altitude_distribution": """
        SELECT * FROM v_altitude_distribution;
    """,

    "hourly_activity": """
        SELECT *
        FROM v_hourly_aircraft_activity
        LIMIT 24;
    """,

    "speed_analytics": """
        SELECT *
        FROM v_speed_analytics
        ORDER BY aircraft_count DESC
        LIMIT 10;
    """
}


def fetch_analytics(cursor, query):

    cursor.execute(query)

    columns = [
        description[0]
        for description in cursor.description
    ]

    records = cursor.fetchall()

    return [
        dict(zip(columns, record))
        for record in records
    ]


def run_analytics():

    connection = get_connection()

    results = {}

    try:
        with connection.cursor() as cursor:

            for name, query in QUERIES.items():

                print(f"Generating {name}...")

                results[name] = fetch_analytics(
                    cursor, query
                )

        # Create output directory
        output_dir = Path(__file__).resolve().parent / "outputs"
        output_dir.mkdir(exist_ok=True)

        output_file = output_dir / "analytics_summary.json"

        # Save analytics results
        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(
                results,
                file,
                indent=4,
                default=str
            )

        print("\nSkyPulse analytics generated successfully!")
        print(f"Saved at: {output_file}")

        for name, records in results.items():
            print(f"{name}: {len(records)} records")

    except Exception as error:
        print("Analytics generation failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    run_analytics()
