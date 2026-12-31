<p align="center">
  <a href="https://someswaritanguturu.github.io/SkyPulse/">
    <img src="https://img.shields.io/badge/Live_Demo-Open_SkyPulse-16A34A?style=for-the-badge&logo=googlechrome&logoColor=white" />
  </a>
</p>
# SkyPulse ✈️
### Global Flight Intelligence & Real-Time Data Engineering Platform

SkyPulse is an end-to-end flight intelligence platform that ingests live aircraft data from the OpenSky Network, processes and validates flight records, stores current and historical aircraft information in PostgreSQL, and transforms the data into interactive analytics.

The platform combines data engineering, backend API development, historical analytics, pipeline monitoring, and interactive geospatial visualization.

## Key Features

- **Live Flight Tracking:** Interactive aircraft tracking on a global map.
- **Data Ingestion:** Aircraft data collection through the OpenSky Network API.
- **Data Quality:** Validation, missing-coordinate handling, and duplicate removal.
- **Historical Storage:** Timestamped aircraft snapshots in PostgreSQL.
- **Analytics Engine:** Country traffic, flight status, altitude, hourly activity, and speed analytics.
- **Pipeline Monitoring:** Execution history, duration tracking, and stage-level status monitoring.
- **Failure Monitoring:** Records pipeline and stage failures with error messages.
- **Interactive Dashboard:** Flight maps, analytics charts, anomaly information, and pipeline intelligence.
- **Automated Scheduling:** Configurable recurring pipeline execution.

## Technology Stack

| Layer | Technology |
|---|---|
| Data Source | OpenSky Network API |
| Programming | Python |
| Data Processing | Pandas |
| Database | PostgreSQL |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Geospatial Visualization | Leaflet |
| Charts | Plotly |
| Automation | Python Scheduler |
| API Documentation | Swagger / OpenAPI |

## Data Pipeline

1. Fetch aircraft information from OpenSky Network.
2. Clean and validate the incoming records.
3. Load current aircraft data into PostgreSQL.
4. Store historical aircraft snapshots.
5. Generate analytical datasets.
6. Expose analytics through FastAPI.
7. Display flight intelligence through the interactive dashboard.

## Project Status

Core ingestion, validation, database storage, analytics, API development, dashboard integration, and pipeline monitoring have been implemented.

Final testing, documentation, and deployment are in progress.
