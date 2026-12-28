
import subprocess
import sys
import logging
import time
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.pipeline_monitor import (
    start_pipeline_run,
    finish_pipeline_run,
    start_stage_run,
    finish_stage_run
)

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("SkyPulse")

scripts = [
    PROJECT_ROOT / "data-engineering" / "ingestion" / "opensky_client.py",
    PROJECT_ROOT / "data-engineering" / "validation" / "data_quality.py",
    PROJECT_ROOT / "data-engineering" / "ingestion" / "load_to_database.py",
    PROJECT_ROOT / "analytics" / "analytics_engine.py"
]


def get_record_count():
    csv_path = (
        PROJECT_ROOT
        / "data-engineering"
        / "ingestion"
        / "aircraft_data.csv"
    )

    if not csv_path.exists():
        return 0

    with open(csv_path, "r", encoding="utf-8") as file:
        return max(sum(1 for _ in csv.reader(file)) - 1, 0)


def run_pipeline():
    pipeline_start = time.time()

    run_id = start_pipeline_run("SkyPulse Data Pipeline")

    logger.info("SKYPULSE PIPELINE STARTED")
    logger.info("Run ID: %s", run_id)

    try:
        for script in scripts:

            stage_name = script.stem
            logger.info("Starting stage: %s", stage_name)

            stage_id = start_stage_run(run_id, stage_name)
            stage_start = time.time()

            try:
                result = subprocess.run(
                    [sys.executable, str(script)],
                    cwd=PROJECT_ROOT,
                    capture_output=True,
                    text=True
                )

                if result.stdout:
                    print(result.stdout)
                    logger.info(
                        "%s output:\n%s",
                        script.name,
                        result.stdout
                    )

                if result.returncode != 0:
                    error = (
                        result.stderr
                        or "Stage failed without an error message."
                    )
                    raise RuntimeError(error)

                duration = time.time() - stage_start
                records = get_record_count()

                finish_stage_run(
                    stage_id,
                    "SUCCESS",
                    duration,
                    records
                )

                logger.info(
                    "Stage completed: %s | Duration: %.2f seconds",
                    stage_name,
                    duration
                )

                if result.stderr:
                    logger.warning(
                        "%s warnings:\n%s",
                        script.name,
                        result.stderr
                    )

            except Exception as stage_error:

                duration = time.time() - stage_start

                try:
                    finish_stage_run(
                        stage_id,
                        "FAILED",
                        duration,
                        get_record_count(),
                        str(stage_error)
                    )
                except Exception:
                    logger.exception(
                        "Could not update stage monitoring record"
                    )

                raise

        total_duration = time.time() - pipeline_start
        records = get_record_count()

        finish_pipeline_run(
            run_id,
            "SUCCESS",
            total_duration,
            records
        )

        logger.info("SKYPULSE PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("Records processed: %s", records)
        logger.info("Total duration: %.2f seconds", total_duration)

    except Exception as error:

        total_duration = time.time() - pipeline_start

        try:
            finish_pipeline_run(
                run_id,
                "FAILED",
                total_duration,
                get_record_count(),
                str(error)
            )
        except Exception:
            logger.exception(
                "Could not update pipeline monitoring record"
            )

        logger.exception("SKYPULSE PIPELINE FAILED")
        sys.exit(1)


if __name__ == "__main__":
    run_pipeline()
