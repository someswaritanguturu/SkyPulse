from database.pipeline_monitor import (
    start_pipeline_run,
    finish_pipeline_run,
    start_stage_run,
    finish_stage_run
)

print("Starting simulated SkyPulse failure test...")

run_id = start_pipeline_run("SkyPulse Failure Test")

stage_id = start_stage_run(
    run_id,
    "simulated_failure_stage"
)

error_message = "Simulated failure for monitoring verification"

finish_stage_run(
    stage_id,
    "FAILED",
    1.25,
    0,
    error_message
)

finish_pipeline_run(
    run_id,
    "FAILED",
    1.25,
    0,
    error_message
)

print("Simulated failure recorded successfully!")
print("Pipeline Run ID:", run_id)
print("Stage ID:", stage_id)