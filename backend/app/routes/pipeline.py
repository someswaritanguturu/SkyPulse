from fastapi import APIRouter, HTTPException, Query

from backend.app.services.pipeline_service import (
    get_pipeline_history,
    get_pipeline_stage_performance
)
router = APIRouter(
    prefix="/pipeline",
    tags=["Pipeline Monitoring"]
)


@router.get("/history")
def pipeline_history(
    limit: int = Query(default=20, ge=1, le=100)
):
    try:
        history = get_pipeline_history(limit)

        return {
            "status": "success",
            "count": len(history),
            "data": history
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not fetch pipeline history: {str(error)}"
        )

@router.get("/stage-performance")
def pipeline_stage_performance():
    try:
        performance = get_pipeline_stage_performance()

        return {
            "status": "success",
            "count": len(performance),
            "data": performance
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not fetch stage performance: {str(error)}"
        )