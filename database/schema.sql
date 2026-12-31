-- ==========================================
-- SKYPULSE DATABASE SCHEMA
-- Tables, constraints, indexes and views
-- ==========================================

-- 1. CURRENT AIRCRAFT
CREATE TABLE IF NOT EXISTS aircraft (
    icao24 VARCHAR PRIMARY KEY,
    callsign VARCHAR,
    origin_country VARCHAR,
    time_position BIGINT,
    last_contact BIGINT,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    baro_altitude DOUBLE PRECISION,
    on_ground BOOLEAN,
    velocity DOUBLE PRECISION,
    true_track DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,
    geo_altitude DOUBLE PRECISION,
    squawk VARCHAR,
    spi BOOLEAN,
    position_source INTEGER
);

-- 2. HISTORICAL AIRCRAFT SNAPSHOTS
CREATE TABLE IF NOT EXISTS aircraft_snapshots (
    snapshot_id BIGSERIAL PRIMARY KEY,
    snapshot_time TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    icao24 VARCHAR,
    callsign VARCHAR,
    origin_country VARCHAR,
    time_position BIGINT,
    last_contact BIGINT,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    baro_altitude DOUBLE PRECISION,
    on_ground BOOLEAN,
    velocity DOUBLE PRECISION,
    true_track DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,
    geo_altitude DOUBLE PRECISION,
    squawk VARCHAR,
    spi BOOLEAN,
    position_source INTEGER,
    CONSTRAINT uq_aircraft_snapshots_time_icao24
        UNIQUE (snapshot_time, icao24)
);

-- 3. PIPELINE RUN HISTORY
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id BIGSERIAL PRIMARY KEY,
    pipeline_name VARCHAR NOT NULL,
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ,
    status VARCHAR NOT NULL,
    duration_seconds DOUBLE PRECISION,
    records_processed INTEGER DEFAULT 0,
    error_message TEXT
);

-- 4. PIPELINE STAGE HISTORY
CREATE TABLE IF NOT EXISTS pipeline_stages (
    stage_id BIGSERIAL PRIMARY KEY,
    run_id BIGINT NOT NULL,
    stage_name VARCHAR NOT NULL,
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ,
    status VARCHAR NOT NULL,
    duration_seconds DOUBLE PRECISION,
    records_processed INTEGER DEFAULT 0,
    error_message TEXT,
    CONSTRAINT pipeline_stages_run_id_fkey
        FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id)
);

-- ==========================================
-- PERFORMANCE INDEXES
-- ==========================================

CREATE INDEX IF NOT EXISTS idx_snapshots_time
ON aircraft_snapshots(snapshot_time);

CREATE INDEX IF NOT EXISTS idx_snapshots_icao24
ON aircraft_snapshots(icao24);

CREATE INDEX IF NOT EXISTS idx_aircraft_country
ON aircraft(origin_country);

CREATE INDEX IF NOT EXISTS idx_aircraft_position
ON aircraft(latitude, longitude);

CREATE INDEX IF NOT EXISTS idx_pipeline_stages_run_id
ON pipeline_stages(run_id);

CREATE INDEX IF NOT EXISTS idx_pipeline_stages_status
ON pipeline_stages(status);

-- ==========================================
-- ANALYTICS VIEWS
-- ==========================================

-- 1. Global aircraft overview
CREATE OR REPLACE VIEW v_aircraft_overview AS
SELECT
    COUNT(*) AS total_aircraft,
    COUNT(*) FILTER (WHERE on_ground = FALSE) AS airborne_aircraft,
    COUNT(*) FILTER (WHERE on_ground = TRUE) AS ground_aircraft,
    ROUND(AVG(velocity)::numeric, 2) AS average_speed_mps,
    ROUND(AVG(baro_altitude)::numeric, 2) AS average_altitude_m
FROM aircraft;

-- 2. Aircraft distribution by country
CREATE OR REPLACE VIEW v_country_traffic AS
SELECT
    origin_country,
    COUNT(*) AS aircraft_count,
    ROUND(AVG(velocity)::numeric, 2) AS average_speed_mps,
    COUNT(*) FILTER (WHERE on_ground = FALSE) AS airborne_count
FROM aircraft
GROUP BY origin_country
ORDER BY aircraft_count DESC;

-- 3. Aircraft status distribution
CREATE OR REPLACE VIEW v_flight_status AS
SELECT
    CASE
        WHEN on_ground = TRUE THEN 'On Ground'
        WHEN on_ground = FALSE THEN 'Airborne'
        ELSE 'Unknown'
    END AS aircraft_status,
    COUNT(*) AS aircraft_count
FROM aircraft
GROUP BY aircraft_status;

-- 4. Aircraft altitude distribution
CREATE OR REPLACE VIEW v_altitude_distribution AS
SELECT
    CASE
        WHEN baro_altitude < 3000 THEN 'Below 3,000 m'
        WHEN baro_altitude < 6000 THEN '3,000 - 6,000 m'
        WHEN baro_altitude < 9000 THEN '6,000 - 9,000 m'
        ELSE 'Above 9,000 m'
    END AS altitude_band,
    COUNT(*) AS aircraft_count
FROM aircraft
WHERE on_ground = FALSE
  AND baro_altitude IS NOT NULL
GROUP BY altitude_band;

-- 5. Historical aircraft activity
CREATE OR REPLACE VIEW v_hourly_aircraft_activity AS
SELECT
    date_trunc('hour', snapshot_time) AS observation_hour,
    COUNT(*) AS total_observations,
    COUNT(DISTINCT icao24) AS unique_aircraft
FROM aircraft_snapshots
GROUP BY observation_hour
ORDER BY observation_hour DESC;

-- 6. Aircraft speed analytics by country
CREATE OR REPLACE VIEW v_speed_analytics AS
SELECT
    origin_country,
    COUNT(*) AS aircraft_count,
    ROUND(MIN(velocity)::numeric, 2) AS minimum_speed_mps,
    ROUND(MAX(velocity)::numeric, 2) AS maximum_speed_mps,
    ROUND(AVG(velocity)::numeric, 2) AS average_speed_mps
FROM aircraft
WHERE velocity IS NOT NULL
  AND on_ground = FALSE
GROUP BY origin_country;

-- 7. Pipeline stage performance
CREATE OR REPLACE VIEW pipeline_stage_performance AS
SELECT
    stage_name,
    COUNT(*) AS total_executions,
    COUNT(*) FILTER (WHERE status = 'SUCCESS') AS successful_executions,
    COUNT(*) FILTER (WHERE status = 'FAILED') AS failed_executions,
    ROUND(AVG(duration_seconds)::numeric, 2) AS average_duration_seconds,
    ROUND(MAX(duration_seconds)::numeric, 2) AS maximum_duration_seconds,
    ROUND(MIN(duration_seconds)::numeric, 2) AS minimum_duration_seconds,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'SUCCESS')
        / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate
FROM pipeline_stages
GROUP BY stage_name;

-- ==========================================
-- END OF SKYPULSE SCHEMA
-- ==========================================
