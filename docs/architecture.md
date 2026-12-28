
# SkyPulse System Architecture

## High-Level Architecture

```mermaid
flowchart TD
    A["OpenSky Network API"]

    subgraph DE["Data Engineering Pipeline"]
        B["Aircraft Data Ingestion"]
        C["Data Cleaning & Validation"]
        D["Database Loading"]
        E["Analytics Engine"]
    end

    subgraph DB["PostgreSQL Database"]
        F["Latest Aircraft Table"]
        G["Historical Snapshots"]
        H["Pipeline Runs & Stages"]
    end

    subgraph BE["FastAPI Backend"]
        I["Aircraft API"]
        J["Analytics API"]
        K["Pipeline Monitoring API"]
        L["Historical Analytics API"]
    end

    subgraph FE["Frontend Dashboard"]
        M["Live Flight Map"]
        N["Analytics & Charts"]
        O["Pipeline Intelligence"]
        P["Historical Analytics"]
    end

    Q["Python Scheduler"]

    A --> B
    B --> C
    C --> D
    D --> F
    D --> G
    D --> E
    E --> DB

    Q --> B

    B -.-> H
    C -.-> H
    D -.-> H
    E -.-> H

    F --> I
    G --> L
    F --> J
    H --> K
    G --> J

    I --> M
    J --> N
    K --> O
    L --> P
```

## Architecture Explanation

1. **Data Source:** OpenSky Network provides aircraft information.
2. **Ingestion:** Python collects aircraft records.
3. **Validation:** Pandas processes and validates the incoming data.
4. **Storage:** PostgreSQL stores current aircraft records and historical snapshots.
5. **Analytics:** The analytics engine generates flight intelligence datasets.
6. **Backend:** FastAPI exposes aircraft, analytics, historical and monitoring endpoints.
7. **Frontend:** Leaflet and Plotly power the interactive dashboard.
8. **Automation:** The scheduler triggers recurring pipeline executions.
9. **Monitoring:** Pipeline runs and individual stage results are tracked in PostgreSQL.
