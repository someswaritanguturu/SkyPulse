
# SkyPulse ETL Workflow

## Overview

SkyPulse uses an automated ETL pipeline to collect, validate, store, and analyse real-time aircraft data from the OpenSky Network API.

## ETL Architecture

```mermaid
flowchart TD
    A["Scheduler - Every 5 Minutes"] --> B["run_pipeline.py"]

    B --> C["OpenSky API"]
    C --> D["opensky_client.py"]
    D --> E["Aircraft CSV Data"]

    E --> F["data_quality.py"]
    F --> G{"Data Valid?"}

    G -->|Yes| H["load_to_database.py"]
    G -->|No| I["Log Quality Issues"]

    H --> J["PostgreSQL Database"]

    J --> K["Latest Aircraft Table"]
    J --> L["Historical Snapshots Table"]

    K --> M["analytics_engine.py"]
    L --> M

    M --> N["Analytics Outputs"]

    J --> O["Pipeline Monitoring"]
    B --> O

    N --> P["FastAPI Backend"]
    J --> P

    P --> Q["SkyPulse Dashboard"]

    Q --> R["Live Flight Tracking"]
    Q --> S["Historical Analytics"]
    Q --> T["Pipeline Monitoring"]

    B --> U{"Pipeline Failed?"}
    U -->|Yes| V["Record Failure and Log Error"]
    V --> A
    U -->|No| W["Pipeline Completed Successfully"]
```

## Pipeline Stages

### 1. Data Ingestion
- Connects to the OpenSky Network API.
- Retrieves aircraft information.
- Saves the collected data into a CSV file.

### 2. Data Validation
- Removes records without valid aircraft identifiers.
- Checks latitude and longitude ranges.
- Removes duplicate aircraft identifiers.
- Validates aircraft data quality.

### 3. Database Loading
- Updates the latest aircraft records.
- Stores historical aircraft snapshots.
- Prevents duplicate historical records using a unique constraint.

### 4. Analytics Processing
- Generates country-wise traffic statistics.
- Calculates flight status distributions.
- Produces altitude and speed analytics.
- Generates historical analytics outputs.

### 5. Pipeline Monitoring
- Tracks pipeline execution status.
- Records individual stage execution times.
- Tracks successful and failed executions.
- Stores error messages for failed stages.

### 6. Dashboard Delivery
- FastAPI exposes aircraft, analytics, and monitoring endpoints.
- The frontend retrieves data from the backend.
- Leaflet displays aircraft locations.
- Plotly renders analytics and historical charts.

## Technologies Used

- Python
- PostgreSQL
- FastAPI
- Pandas
- Plotly
- Leaflet.js
- OpenSky Network API

## Automation

The SkyPulse scheduler triggers the data pipeline every five minutes after the previous execution finishes. Failed executions are logged and the scheduler attempts the next scheduled cycle.
