
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


def generate_monitoring_report():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    COUNT(*) AS total_runs,

                    COUNT(*) FILTER (
                        WHERE status = 'SUCCESS'
                    ) AS successful_runs,

                    COUNT(*) FILTER (
                        WHERE status = 'FAILED'
                    ) AS failed_runs,

                    ROUND(
                        AVG(duration_seconds)::numeric, 2
                    ) AS average_duration,

                    COALESCE(
                        SUM(records_processed), 0
                    ) AS total_records_processed

                FROM pipeline_runs;
            """)

            result = cursor.fetchone()

            total_runs = result[0]
            successful_runs = result[1]
            failed_runs = result[2]
            average_duration = result[3] or 0
            total_records = result[4]

            success_rate = (
                (successful_runs / total_runs) * 100
                if total_runs > 0 else 0
            )

            print("\n" + "=" * 45)
            print("SKYPULSE PIPELINE PERFORMANCE REPORT")
            print("=" * 45)

            print("Total Pipeline Runs:", total_runs)
            print("Successful Runs:", successful_runs)
            print("Failed Runs:", failed_runs)
            print(f"Success Rate: {success_rate:.2f}%")
            print("Average Duration:", average_duration, "seconds")
            print("Total Records Processed:", total_records)

            print("=" * 45)

    except Exception as error:
        print("Monitoring report failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    generate_monitoring_report()
