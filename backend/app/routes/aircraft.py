
from fastapi import APIRouter, HTTPException, Query

from backend.app.services.aircraft_service import get_all_aircraft

router = APIRouter(
    prefix="/aircraft",
    tags=["Aircraft"]
)


@router.get("/")
def fetch_aircraft(limit: int = Query(default=100, ge=1, le=1000)):
    try:
        aircraft = get_all_aircraft(limit)

        return {
            "status": "success",
            "count": len(aircraft),
            "data": aircraft
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not fetch aircraft data: {str(error)}"
        )
