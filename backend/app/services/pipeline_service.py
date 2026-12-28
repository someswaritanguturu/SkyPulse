import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


def get_pipeline_history(limit=20):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    run_id,
                    pipeline_name,
                    start_time,
                    end_time,
                    status,
                    duration_seconds,
                    records_processed,
                    error_message
                FROM pipeline_runs
                ORDER BY run_id DESC
                LIMIT %s;
                """,
                (limit,)
            )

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

def get_pipeline_stage_performance():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    stage_name,
                    total_executions,
                    successful_executions,
                    failed_executions,
                    average_duration_seconds,
                    maximum_duration_seconds,
                    minimum_duration_seconds,
                    success_rate
                FROM pipeline_stage_performance
                ORDER BY average_duration_seconds DESC;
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