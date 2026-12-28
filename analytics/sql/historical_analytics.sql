-- ==========================================
-- SkyPulse Historical Analytics
-- ==========================================

-- 1. Overall historical data summary

SELECT
    COUNT(*) AS total_records,
    MIN(snapshot_time) AS earliest_snapshot,
    MAX(snapshot_time) AS latest_snapshot,
    COUNT(DISTINCT icao24) AS unique_aircraft,
    COUNT(DISTINCT origin_country) AS countries
FROM aircraft_snapshots;


-- 2. Snapshot-wise aircraft observations

SELECT
    DATE_TRUNC('minute', snapshot_time) AS snapshot_minute,
    COUNT(*) AS aircraft_records,
    COUNT(DISTINCT icao24) AS unique_aircraft,
    COUNT(DISTINCT origin_country) AS countries
FROM aircraft_snapshots
GROUP BY DATE_TRUNC('minute', snapshot_time)
ORDER BY snapshot_minute;


-- 3. Country-wise historical traffic

SELECT
    origin_country,
    COUNT(*) AS total_records,
    COUNT(DISTINCT icao24) AS unique_aircraft,
    ROUND(AVG(velocity)::numeric, 2) AS average_velocity
FROM aircraft_snapshots
WHERE origin_country IS NOT NULL
GROUP BY origin_country
ORDER BY total_records DESC
LIMIT 10;


-- 4. India vs United States comparison

SELECT
    DATE_TRUNC('minute', snapshot_time) AS snapshot_minute,
    COUNT(DISTINCT icao24)
        FILTER (WHERE origin_country = 'India') AS india_aircraft,
    COUNT(DISTINCT icao24)
        FILTER (WHERE origin_country = 'United States') AS us_aircraft
FROM aircraft_snapshots
GROUP BY DATE_TRUNC('minute', snapshot_time)
ORDER BY snapshot_minute;
-- 6. Historical country diversity

SELECT
    DATE_TRUNC('minute', snapshot_time) AS snapshot_minute,
    COUNT(DISTINCT origin_country) AS country_count,
    COUNT(DISTINCT icao24) AS aircraft_count
FROM aircraft_snapshots
GROUP BY DATE_TRUNC('minute', snapshot_time)
ORDER BY snapshot_minute;
-- 7. Historical data quality analysis

SELECT
    DATE_TRUNC('minute', snapshot_time) AS snapshot_minute,
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE latitude IS NULL
    ) AS missing_latitude,

    COUNT(*) FILTER (
        WHERE longitude IS NULL
    ) AS missing_longitude,

    COUNT(*) FILTER (
        WHERE velocity IS NULL
    ) AS missing_velocity,

    COUNT(*) FILTER (
        WHERE origin_country IS NULL
    ) AS missing_country

FROM aircraft_snapshots

GROUP BY DATE_TRUNC('minute', snapshot_time)
ORDER BY snapshot_minute;
-- 8. Invalid aircraft data checks

SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE latitude < -90 OR latitude > 90
    ) AS invalid_latitude,

    COUNT(*) FILTER (
        WHERE longitude < -180 OR longitude > 180
    ) AS invalid_longitude,

    COUNT(*) FILTER (
        WHERE velocity < 0
    ) AS negative_velocity,

    COUNT(*) FILTER (
        WHERE baro_altitude < 0
    ) AS negative_altitude,

    COUNT(*) FILTER (
        WHERE icao24 IS NULL
    ) AS missing_icao24

FROM aircraft_snapshots;
-- 9. Investigate negative geometric altitude

SELECT
    icao24,
    callsign,
    origin_country,
    latitude,
    longitude,
    baro_altitude,
    geo_altitude,
    on_ground,
    snapshot_time
FROM aircraft_snapshots
WHERE geo_altitude < 0
ORDER BY geo_altitude ASC;
-- 10. Consolidated historical data quality report

SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE latitude IS NULL OR longitude IS NULL
    ) AS missing_coordinates,

    COUNT(*) FILTER (
        WHERE latitude NOT BETWEEN -90 AND 90
           OR longitude NOT BETWEEN -180 AND 180
    ) AS invalid_coordinates,

    COUNT(*) FILTER (
        WHERE velocity IS NULL
    ) AS missing_velocity,

    COUNT(*) FILTER (
        WHERE baro_altitude < 0
    ) AS negative_baro_altitude,

    COUNT(*) FILTER (
        WHERE geo_altitude < 0
    ) AS negative_geo_altitude,

    COUNT(*) FILTER (
        WHERE icao24 IS NULL
    ) AS missing_icao24

FROM aircraft_snapshots;
