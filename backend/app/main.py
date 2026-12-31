import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routes import aircraft, analytics, pipeline


app = FastAPI(
    title="SkyPulse API",
    description="Global Flight Intelligence and Analytics Platform",
    version="1.0.0"
)


# CORS Configuration

allowed_origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500"
]

frontend_origins = os.getenv("FRONTEND_ORIGINS", "")

allowed_origins.extend(
    origin.strip()
    for origin in frontend_origins.split(",")
    if origin.strip()
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Home Endpoint
@app.get("/")
def home():
    return {
        "project": "SkyPulse",
        "message": "Global Flight Intelligence API is running!",
        "status": "online"
    }


# Health Check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SkyPulse Backend"
    }


# Register API Routes
app.include_router(aircraft.router)
app.include_router(analytics.router)
app.include_router(pipeline.router)
