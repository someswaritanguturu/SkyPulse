
import subprocess
import sys
import time
import logging

from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent
PIPELINE = PROJECT_ROOT / "run_pipeline.py"

INTERVAL = 300  # 5 minutes

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "scheduler.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("SkyPulseScheduler")


def run_scheduler():

    logger.info("SKYPULSE SCHEDULER STARTED")

    try:
        while True:

            start_time = time.time()

            logger.info("=" * 45)
            logger.info("Automatic ingestion started")
            logger.info("Time: %s", datetime.now())
            logger.info("=" * 45)

            try:
                result = subprocess.run(
                    [sys.executable, str(PIPELINE)],
                    cwd=PROJECT_ROOT
                )

                duration = time.time() - start_time

                if result.returncode == 0:
                    logger.info(
                        "Pipeline completed successfully!"
                    )
                else:
                    logger.error(
                        "Pipeline failed with return code: %s",
                        result.returncode
                    )
                    logger.warning(
                        "Scheduler will retry on next cycle."
                    )

                logger.info(
                    "Execution duration: %.2f seconds",
                    duration
                )

            except Exception:
                logger.exception("Scheduler execution error")

            logger.info("Next run in 5 minutes...")

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        logger.info("SkyPulse scheduler stopped safely.")

    finally:
        logger.info("SKYPULSE SCHEDULER SHUTDOWN")


if __name__ == "__main__":
    run_scheduler()
