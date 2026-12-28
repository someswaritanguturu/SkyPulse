from backend.app.services.anomaly_service import detect_anomalies
from fastapi import APIRouter, HTTPException, Query
from backend.app.services.historical_analytics_service import (
    get_historical_snapshots,
    get_historical_countries,
    get_historical_country_comparison,
    get_historical_data_quality
)
from backend.app.services.analytics_service import (
    get_aircraft_summary,
    get_country_traffic,
    get_flight_hotspots
)

from backend.app.services.airport_service import get_airport_activity

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.get("/summary")
def aircraft_analytics():
    try:
        return {
            "status": "success",
            "analytics": get_aircraft_summary()
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/country-traffic")
def country_traffic():
    try:
        traffic = get_country_traffic()

        return {
            "status": "success",
            "count": len(traffic),
            "data": traffic
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/airport-activity")
def airport_activity(
    radius_km: float = Query(default=50, ge=1, le=200)
):
    try:
        activity = get_airport_activity(radius_km)

        return {
            "status": "success",
            "count": len(activity),
            "radius_km": radius_km,
            "data": activity
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/flight-hotspots")
def flight_hotspots():
    try:
        hotspots = get_flight_hotspots()

        return {
            "status": "success",
            "count": len(hotspots),
            "data": hotspots
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
@router.get("/anomalies")
def aircraft_anomalies():
    try:
        anomalies = detect_anomalies()

        return {
            "status": "success",
            "count": len(anomalies),
            "data": anomalies
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
    
@router.get("/historical/snapshots")
def historical_snapshots():
    try:
        data = get_historical_snapshots()
        return {
            "status": "success",
            "count": len(data),
            "data": data
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/historical/countries")
def historical_countries():
    try:
        data = get_historical_countries()
        return {
            "status": "success",
            "count": len(data),
            "data": data
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/historical/comparison")
def historical_comparison():
    try:
        data = get_historical_country_comparison()
        return {
            "status": "success",
            "count": len(data),
            "data": data
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/historical/data-quality")
def historical_data_quality():
    try:
        data = get_historical_data_quality()
        return {
            "status": "success",
            "analytics": data
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
