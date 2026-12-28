
import sys
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import get_connection


def start_pipeline_run(pipeline_name):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO pipeline_runs
                (pipeline_name, start_time, status)
                VALUES (%s, %s, %s)
                RETURNING run_id;
                """,
                (pipeline_name, datetime.now(timezone.utc), "RUNNING")
            )
            run_id = cursor.fetchone()[0]

        connection.commit()
        print(f"Monitoring started. Run ID: {run_id}")
        return run_id

    finally:
        connection.close()


def finish_pipeline_run(
    run_id,
    status,
    duration,
    records_processed=0,
    error_message=None
):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE pipeline_runs
                SET end_time = %s,
                    status = %s,
                    duration_seconds = %s,
                    records_processed = %s,
                    error_message = %s
                WHERE run_id = %s;
                """,
                (
                    datetime.now(timezone.utc),
                    status,
                    duration,
                    records_processed,
                    error_message,
                    run_id
                )
            )

        connection.commit()
        print(f"Monitoring updated. Status: {status}")

    finally:
        connection.close()


def start_stage_run(run_id, stage_name):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO pipeline_stages
                (run_id, stage_name, start_time, status)
                VALUES (%s, %s, %s, %s)
                RETURNING stage_id;
                """,
                (
                    run_id,
                    stage_name,
                    datetime.now(timezone.utc),
                    "RUNNING"
                )
            )

            stage_id = cursor.fetchone()[0]

        connection.commit()
        return stage_id

    finally:
        connection.close()


def finish_stage_run(
    stage_id,
    status,
    duration,
    records_processed=0,
    error_message=None
):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE pipeline_stages
                SET end_time = %s,
                    status = %s,
                    duration_seconds = %s,
                    records_processed = %s,
                    error_message = %s
                WHERE stage_id = %s;
                """,
                (
                    datetime.now(timezone.utc),
                    status,
                    duration,
                    records_processed,
                    error_message,
                    stage_id
                )
            )

        connection.commit()

    finally:
        connection.close()
