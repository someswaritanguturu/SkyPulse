// ============================================================
// SKYPULSE - GLOBAL FLIGHT INTELLIGENCE PLATFORM
// Complete Frontend Dashboard
// ============================================================

// 1. CONFIGURATION
const API_BASE = window.SKYPULSE_API_BASE || "http://127.0.0.1:8000";
let flightMap = null;
let aircraftMarkers = null;


// 2. API HELPER
async function fetchAPI(endpoint) {
    const response = await fetch(`${API_BASE}${endpoint}`);

    if (!response.ok) {
        throw new Error(
            `API request failed: ${response.status} ${response.statusText}`
        );
    }

    return await response.json();
}


// 3. UTILITY FUNCTIONS
function formatNumber(value) {
    const number = Number(value);

    return Number.isFinite(number)
        ? number.toLocaleString("en-IN")
        : "--";
}

function safeValue(value) {
    return value === null || value === undefined || value === ""
        ? "N/A"
        : value;
}

function escapeHTML(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function getArray(response) {
    if (Array.isArray(response)) return response;

    if (response && Array.isArray(response.data)) {
        return response.data;
    }

    return [];
}

function getElement(id) {
    return document.getElementById(id);
}

function numeric(value) {
    const result = Number(value);

    return Number.isFinite(result) ? result : 0;
}


const baseChartLayout = {
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: {
        color: "#cbd5e1",
        family: "Inter"
    },
    margin: {
        l: 65,
        r: 25,
        t: 35,
        b: 55
    },
    xaxis: {
        gridcolor: "#26364b",
        zerolinecolor: "#26364b"
    },
    yaxis: {
        gridcolor: "#26364b",
        zerolinecolor: "#26364b"
    },
    autosize: true
};

const chartConfig = {
    responsive: true,
    displayModeBar: false
};


// ============================================================
// 4. INITIALIZE FLIGHT MAP
// ============================================================

function initializeMap() {

    const mapElement = getElement("flight-map");

    if (!mapElement) {
        console.error("Flight map container not found.");
        return;
    }

    if (typeof L === "undefined") {
        console.error("Leaflet library is not loaded.");
        return;
    }

    if (flightMap) return;

    flightMap = L.map("flight-map", {
    dragging: true,
    touchZoom: true,
    scrollWheelZoom: true,
    doubleClickZoom: true
}).setView([20, 0], 3.5);

    const worldBounds = L.latLngBounds(
        [-85.05112878, -180],
        [85.05112878, 180]
    );

    L.tileLayer(
        "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
        {
            attribution: "&copy; OpenStreetMap contributors",
            maxZoom: 19,
            noWrap: true,
            bounds: worldBounds
        }
    ).addTo(flightMap);

    aircraftMarkers = L.layerGroup().addTo(flightMap);
    flightMap.dragging.enable();

    // Recalculate map dimensions when Live Tracking is opened
document.querySelectorAll('a[href="#map-section"]').forEach(link => {
    link.addEventListener("click", () => {
        setTimeout(() => {
            flightMap.invalidateSize(true);
        }, 300);
    });
});

    console.log("SkyPulse flight map initialized.");
}


// ============================================================
// 5. LOAD AIRCRAFT POSITIONS
// ============================================================

async function loadAircraft() {

    try {

        const response = await fetchAPI("/aircraft/?limit=1000");

        const aircraftList = getArray(response);

        if (!flightMap || !aircraftMarkers) return;

        aircraftMarkers.clearLayers();

        aircraftList.forEach(aircraft => {

            const latitude = Number(aircraft.latitude);
            const longitude = Number(aircraft.longitude);

            if (
                !Number.isFinite(latitude) ||
                !Number.isFinite(longitude)
            ) {
                return;
            }

            const marker = L.circleMarker(
                [latitude, longitude],
                {
                    radius: 4,
                    color: "#38bdf8",
                    fillColor: "#38bdf8",
                    fillOpacity: 0.85,
                    weight: 1
                }
            );

            marker.bindPopup(`
                <strong>
                    ${escapeHTML(safeValue(aircraft.callsign))}
                </strong><br>

                Country:
                ${escapeHTML(safeValue(aircraft.origin_country))}<br>

                ICAO24:
                ${escapeHTML(safeValue(aircraft.icao24))}<br>

                Altitude:
                ${escapeHTML(safeValue(aircraft.baro_altitude))} m<br>

                Speed:
                ${escapeHTML(safeValue(aircraft.velocity))} m/s<br>

                Status:
                ${aircraft.on_ground ? "On Ground" : "Airborne"}
            `);

            marker.addTo(aircraftMarkers);

        });

    } catch (error) {

        console.error("Aircraft loading failed:", error);

    }

}


// ============================================================
// 6. LOAD SUMMARY STATISTICS
// ============================================================

async function loadSummary() {

    try {

        const response = await fetchAPI("/analytics/summary");

        const data =
            response.analytics ||
            response.data ||
            response;

        const fields = {

            "total-aircraft": data.total_aircraft,

            "total-countries": data.total_countries,

            "airborne": data.airborne,

            "on-ground": data.on_ground

        };

        Object.entries(fields).forEach(([id, value]) => {

            const element = getElement(id);

            if (element) {
                element.textContent = formatNumber(value);
            }

        });

    } catch (error) {

        console.error("Summary loading failed:", error);

    }

}


// ============================================================
// 7. LOAD COUNTRY TRAFFIC
// ============================================================

async function loadCountryTraffic() {

    try {

        if (typeof Plotly === "undefined") {
            throw new Error("Plotly library is not loaded.");
        }

        const countries = getArray(
            await fetchAPI("/analytics/country-traffic")
        );

        const topCountries = countries.slice(0, 10);

        await Plotly.newPlot(
            "country-chart",
            [
                {
                    x: topCountries.map(
                        item => numeric(item.aircraft_count)
                    ),

                    y: topCountries.map(
                        item => item.origin_country
                    ),

                    name: "Total Aircraft",

                    type: "bar",

                    orientation: "h",

                    marker: {
                        color: "#38bdf8"
                    }
                },

                {
                    x: topCountries.map(
                        item => numeric(item.airborne)
                    ),

                    y: topCountries.map(
                        item => item.origin_country
                    ),

                    name: "Airborne",

                    type: "bar",

                    orientation: "h",

                    marker: {
                        color: "#2dd4bf"
                    }
                }

            ],
            {
                ...baseChartLayout,

                barmode: "group",

                margin: {
                    l: 130,
                    r: 25,
                    t: 20,
                    b: 55
                },

                xaxis: {
                    title: "Aircraft count",
                    gridcolor: "#26364b"
                },

                yaxis: {
                    autorange: "reversed",
                    gridcolor: "#26364b"
                },

                legend: {
                    orientation: "h",
                    y: -0.2
                }

            },
            chartConfig
        );

    } catch (error) {

        console.error("Country traffic loading failed:", error);

    }

}


// ============================================================
// 8. LOAD AIRPORT ACTIVITY
// ============================================================

async function loadAirportActivity() {

    try {

        if (typeof Plotly === "undefined") {
            throw new Error("Plotly library is not loaded.");
        }

        const airports = getArray(
            await fetchAPI("/analytics/airport-activity?radius_km=50")
        );

        await Plotly.newPlot(
            "airport-chart",
            [
                {
                    x: airports.map(item => item.code),

                    y: airports.map(
                        item => numeric(item.airborne)
                    ),

                    name: "Airborne",

                    type: "bar",

                    marker: {
                        color: "#38bdf8"
                    }
                },

                {
                    x: airports.map(item => item.code),

                    y: airports.map(
                        item => numeric(item.on_ground)
                    ),

                    name: "On Ground",

                    type: "bar",

                    marker: {
                        color: "#2dd4bf"
                    }
                }

            ],
            {
                ...baseChartLayout,

                barmode: "group",

                margin: {
                    l: 60,
                    r: 25,
                    t: 20,
                    b: 55
                },

                xaxis: {
                    title: "Airport",
                    gridcolor: "#26364b"
                },

                yaxis: {
                    title: "Aircraft within 50 km",
                    gridcolor: "#26364b"
                },

                legend: {
                    orientation: "h",
                    y: -0.2
                }

            },
            chartConfig
        );

    } catch (error) {

        console.error("Airport activity loading failed:", error);

    }

}


// ============================================================
// 9. LOAD FLIGHT DENSITY HOTSPOTS
// ============================================================

async function loadHotspots() {

    const container = getElement("hotspot-table");

    if (!container) return;

    try {

        const hotspots = getArray(
            await fetchAPI("/analytics/flight-hotspots")
        );

        if (!hotspots.length) {

            container.innerHTML =
                "<p>No hotspot data available.</p>";

            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Latitude</th>
                        <th>Longitude</th>
                        <th>Aircraft</th>
                        <th>Average Speed</th>
                    </tr>
                </thead>
                <tbody>
        `;

        hotspots.forEach((item, index) => {

            html += `
                <tr>

                    <td>${index + 1}</td>

                    <td>
                        ${numeric(item.hotspot_latitude).toFixed(2)}°
                    </td>

                    <td>
                        ${numeric(item.hotspot_longitude).toFixed(2)}°
                    </td>

                    <td>
                        ${formatNumber(item.aircraft_count)}
                    </td>

                    <td>
                        ${numeric(item.average_speed).toFixed(1)} m/s
                    </td>

                </tr>
            `;

        });

        container.innerHTML = html + "</tbody></table>";

    } catch (error) {

        container.textContent =
            "Could not load flight hotspots.";

        console.error("Hotspot loading failed:", error);

    }

}


// ============================================================
// 10. LOAD ANOMALY DETECTION
// ============================================================

async function loadAnomalies() {

    const container = getElement("anomaly-table");

    if (!container) return;

    try {

        const anomalies = getArray(
            await fetchAPI("/analytics/anomalies")
        );

        const countElement = getElement("anomaly-count");

        if (countElement) {
            countElement.textContent = `${anomalies.length} Alerts`;
        }

        if (!anomalies.length) {

            container.innerHTML = `
                <p>
                    No aircraft currently flagged by the
                    configured screening rules.
                </p>
            `;

            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>Callsign</th>
                        <th>Country</th>
                        <th>Speed (m/s)</th>
                        <th>Altitude (m)</th>
                        <th>Alerts</th>
                    </tr>
                </thead>
                <tbody>
        `;

        anomalies.forEach(item => {

            const alerts = [
                ...(item.data_quality_alerts || []),
                ...(item.flight_alerts || [])
            ];

            html += `
                <tr>

                    <td>
                        ${escapeHTML(safeValue(item.callsign))}
                    </td>

                    <td>
                        ${escapeHTML(safeValue(item.origin_country))}
                    </td>

                    <td>
                        ${
                            item.velocity == null
                                ? "N/A"
                                : numeric(item.velocity).toFixed(1)
                        }
                    </td>

                    <td>
                        ${
                            item.baro_altitude == null
                                ? "N/A"
                                : numeric(item.baro_altitude).toFixed(1)
                        }
                    </td>

                    <td>
                        ${alerts.map(escapeHTML).join("<br>")}
                    </td>

                </tr>
            `;

        });

        container.innerHTML = html + "</tbody></table>";

    } catch (error) {

        container.textContent =
            "Could not load anomaly data.";

        console.error("Anomaly loading failed:", error);

    }

}


// ============================================================
// 11. LOAD PIPELINE MONITOR
// ============================================================

async function loadSystemStatus() {

    const container = getElement("pipeline-info");

    if (!container) return;

    try {

        await fetchAPI("/health");

        const runs = getArray(
            await fetchAPI("/pipeline/history?limit=100")
        );

        const totalRuns = runs.length;

        const successfulRuns = runs.filter(
            run => run.status === "SUCCESS"
        ).length;

        const failedRuns = runs.filter(
            run => run.status === "FAILED"
        ).length;

        const successRate = totalRuns
            ? ((successfulRuns / totalRuns) * 100).toFixed(2)
            : "0.00";

        const averageDuration = totalRuns
            ? (
                runs.reduce(
                    (sum, run) =>
                        sum + numeric(run.duration_seconds),
                    0
                ) / totalRuns
            ).toFixed(2)
            : "0.00";

        const totalRecords = runs.reduce(
            (sum, run) =>
                sum + numeric(run.records_processed),
            0
        );

        const chronologicalRuns = [...runs].reverse();

        const runLabels = chronologicalRuns.map(
            run => `Run #${run.run_id}`
        );

        const runColors = chronologicalRuns.map(
            run =>
                run.status === "SUCCESS"
                    ? "#22c55e"
                    : "#ef4444"
        );

        const historyHTML = runs.length

            ? runs.slice(0, 5).map(run => `
                <tr>
                    <td>${escapeHTML(run.run_id)}</td>
                    <td>${escapeHTML(run.pipeline_name)}</td>
                    <td>${escapeHTML(run.status)}</td>
                    <td>
                        ${numeric(run.duration_seconds).toFixed(2)} sec
                    </td>
                    <td>
                        ${formatNumber(run.records_processed)}
                    </td>
                </tr>
            `).join("")

            : `
                <tr>
                    <td colspan="5">
                        No pipeline runs found.
                    </td>
                </tr>
            `;

        container.innerHTML = `

            <p class="system-message">
                <span class="status-dot"></span>
                Backend API connected successfully.
            </p>

            <h3>Pipeline Performance Overview</h3>

            <div class="pipeline-stats">

                <div class="pipeline-stat">
                    <h4>Total Runs</h4>
                    <p>${totalRuns}</p>
                </div>

                <div class="pipeline-stat">
                    <h4>Successful Runs</h4>
                    <p>${successfulRuns}</p>
                </div>

                <div class="pipeline-stat">
                    <h4>Failed Runs</h4>
                    <p>${failedRuns}</p>
                </div>

                <div class="pipeline-stat">
                    <h4>Success Rate</h4>
                    <p>${successRate}%</p>
                </div>

                <div class="pipeline-stat">
                    <h4>Average Duration</h4>
                    <p>${averageDuration} sec</p>
                </div>

                <div class="pipeline-stat">
                    <h4>Records Processed</h4>
                    <p>${formatNumber(totalRecords)}</p>
                </div>

            </div>

            <h3>Pipeline Execution Duration</h3>

            <div
                id="pipeline-duration-chart"
                style="height:320px;"
            ></div>

            <h3>Records Processed Per Run</h3>

            <div
                id="pipeline-records-chart"
                style="height:320px;"
            ></div>

            <h3>Pipeline Run Status Distribution</h3>

            <div
                id="pipeline-status-chart"
                style="height:320px;"
            ></div>

            <h3>Recent Pipeline Executions</h3>

            <div class="table-container">

                <table>

                    <thead>
                        <tr>
                            <th>Run ID</th>
                            <th>Pipeline</th>
                            <th>Status</th>
                            <th>Duration</th>
                            <th>Records</th>
                        </tr>
                    </thead>

                    <tbody>
                        ${historyHTML}
                    </tbody>

                </table>

            </div>

            <p>
                Last dashboard refresh:
                ${new Date().toLocaleString()}
            </p>

            <p>Data source: OpenSky Network</p>

            <p>Dashboard refresh interval: 60 seconds</p>

            <p>Pipeline history: PostgreSQL</p>

        `;

        if (typeof Plotly === "undefined") {
            throw new Error("Plotly library is not loaded.");
        }

        // Pipeline duration chart
        await Plotly.newPlot(
            "pipeline-duration-chart",
            [
                {
                    x: runLabels,

                    y: chronologicalRuns.map(
                        run => numeric(run.duration_seconds)
                    ),

                    type: "bar",

                    marker: {
                        color: runColors
                    },

                    name: "Duration"
                }
            ],
            {
                ...baseChartLayout,

                title: "Execution Time (seconds)",

                yaxis: {
                    ...baseChartLayout.yaxis,
                    title: "Seconds"
                }
            },
            chartConfig
        );


        // Records processed chart
        await Plotly.newPlot(
            "pipeline-records-chart",
            [
                {
                    x: runLabels,

                    y: chronologicalRuns.map(
                        run => numeric(run.records_processed)
                    ),

                    type: "bar",

                    marker: {
                        color: "#38bdf8"
                    },

                    name: "Records"
                }
            ],
            {
                ...baseChartLayout,

                title: "Records Processed",

                yaxis: {
                    ...baseChartLayout.yaxis,
                    title: "Records"
                }
            },
            chartConfig
        );


        // Pipeline status distribution
        await Plotly.newPlot(
            "pipeline-status-chart",
            [
                {
                    labels: [
                        "Successful",
                        "Failed"
                    ],

                    values: [
                        successfulRuns,
                        failedRuns
                    ],

                    type: "pie",

                    hole: 0.55,

                    marker: {
                        colors: [
                            "#22c55e",
                            "#ef4444"
                        ]
                    },

                    textinfo: "label+value+percent"
                }
            ],
            {
                ...baseChartLayout,
                showlegend: true
            },
            chartConfig
        );

    } catch (error) {

        container.innerHTML = `
            <p class="system-message">
                Backend health check or pipeline history
                could not be loaded.
            </p>

            <p>
                ${escapeHTML(error.message)}
            </p>
        `;

        console.error("Pipeline monitoring failed:", error);

    }

}


// ============================================================
// 12. PIPELINE STAGE INTELLIGENCE
// ============================================================

function getOrCreateStageContainer() {

    let container = getElement(
        "pipeline-stage-intelligence"
    );

    if (container) return container;

    const pipelineInfo = getElement("pipeline-info");

    if (!pipelineInfo) {

        console.error(
            "Pipeline info container not found; cannot place stage intelligence."
        );

        return null;
    }

    container = document.createElement("section");

    container.id = "pipeline-stage-intelligence";

    container.className = "pipeline-stage-section";

    pipelineInfo.insertAdjacentElement(
        "afterend",
        container
    );

    return container;
}


function stageDisplayName(name) {

    const names = {

        opensky_client: "OpenSky Ingestion",

        data_quality: "Data Quality Validation",

        load_to_database: "Database Loading",

        analytics_engine: "Analytics Engine"

    };

    return names[name] ||
        String(name || "Unknown Stage").replace(/_/g, " ");

}


async function loadPipelineStageIntelligence() {

    const container = getOrCreateStageContainer();

    if (!container) return;

    try {

        const response = await fetchAPI(
            "/pipeline/stage-performance"
        );

        const stages = getArray(response);

        if (!stages.length) {

            container.innerHTML = `
                <h3>Pipeline Stage Intelligence</h3>

                <p>
                    No stage performance data is available yet.
                    Run the pipeline to generate stage metrics.
                </p>
            `;

            return;
        }

        const totalExecutions = stages.reduce(
            (sum, stage) =>
                sum + numeric(stage.total_executions),
            0
        );

        const totalSuccesses = stages.reduce(
            (sum, stage) =>
                sum + numeric(stage.successful_executions),
            0
        );

        const totalFailures = stages.reduce(
            (sum, stage) =>
                sum + numeric(stage.failed_executions),
            0
        );

        const overallRate = totalSuccesses + totalFailures
            ? (
                totalSuccesses /
                (totalSuccesses + totalFailures) *
                100
            ).toFixed(2)
            : "0.00";

        const labels = stages.map(
            stage => stageDisplayName(stage.stage_name)
        );

        const averageDurations = stages.map(
            stage => numeric(stage.average_duration_seconds)
        );


        // Prepare table rows
        const tableRows = stages.map(stage => `

            <tr>

                <td>
                    ${escapeHTML(stageDisplayName(stage.stage_name))}
                </td>

                <td>
                    ${formatNumber(stage.total_executions)}
                </td>

                <td>
                    ${formatNumber(stage.successful_executions)}
                </td>

                <td>
                    ${formatNumber(stage.failed_executions)}
                </td>

                <td>
                    ${numeric(stage.average_duration_seconds).toFixed(2)} sec
                </td>

                <td>
                    ${numeric(stage.minimum_duration_seconds).toFixed(2)} sec
                </td>

                <td>
                    ${numeric(stage.maximum_duration_seconds).toFixed(2)} sec
                </td>

                <td>
                    ${numeric(stage.success_rate).toFixed(2)}%
                </td>

            </tr>

        `).join("");


        // Render stage intelligence
        container.innerHTML = `

            <style>

                #pipeline-stage-intelligence {
                    margin-top: 28px;
                    padding: 22px;
                    border: 1px solid rgba(148,163,184,.18);
                    border-radius: 16px;
                    background: rgba(15,23,42,.42);
                    color: #cbd5e1;
                }

                #pipeline-stage-intelligence h3 {
                    color: #f1f5f9;
                    margin: 8px 0 18px;
                }

                .stage-intel-subtitle {
                    color: #94a3b8;
                    margin-top: -10px;
                    margin-bottom: 20px;
                    font-size: .9rem;
                }

                .stage-intel-stats {
                    display: grid;
                    grid-template-columns: repeat(
                        auto-fit,
                        minmax(155px,1fr)
                    );
                    gap: 14px;
                    margin: 18px 0 26px;
                }

                .stage-intel-card {
                    padding: 17px;
                    border: 1px solid rgba(148,163,184,.18);
                    border-radius: 12px;
                    background: rgba(30,41,59,.72);
                }

                .stage-intel-card span {
                    display: block;
                    color: #94a3b8;
                    font-size: .82rem;
                    margin-bottom: 9px;
                }

                .stage-intel-card strong {
                    color: #f8fafc;
                    font-size: 1.45rem;
                }

                .stage-intel-charts {
                    display: grid;
                    grid-template-columns: repeat(
                        auto-fit,
                        minmax(min(100%,350px),1fr)
                    );
                    gap: 18px;
                }

                .stage-intel-chart {
                    min-width: 0;
                    min-height: 320px;
                    border: 1px solid rgba(148,163,184,.14);
                    border-radius: 12px;
                    padding: 8px;
                    background: rgba(2,6,23,.22);
                }

                .stage-intel-table-wrap {
                    overflow-x: auto;
                    margin-top: 12px;
                }

                .stage-intel-table-wrap table {
                    width: 100%;
                    min-width: 760px;
                    border-collapse: collapse;
                }

                .stage-intel-table-wrap th,
                .stage-intel-table-wrap td {
                    padding: 12px 14px;
                    text-align: left;
                    border-bottom: 1px solid rgba(148,163,184,.14);
                    white-space: nowrap;
                }

                .stage-intel-table-wrap th {
                    color: #7dd3fc;
                    font-weight: 600;
                }

                @media (max-width: 600px) {
                    #pipeline-stage-intelligence {
                        padding: 14px;
                    }
                }

            </style>


            <h3>Pipeline Stage Intelligence</h3>

            <p class="stage-intel-subtitle">
                Execution-level metrics for each ingestion
                and analytics stage.
            </p>


            <div class="stage-intel-stats">

                <div class="stage-intel-card">
                    <span>Pipeline Stages</span>
                    <strong>${stages.length}</strong>
                </div>

                <div class="stage-intel-card">
                    <span>Total Stage Executions</span>
                    <strong>${formatNumber(totalExecutions)}</strong>
                </div>

                <div class="stage-intel-card">
                    <span>Successful Executions</span>
                    <strong>${formatNumber(totalSuccesses)}</strong>
                </div>

                <div class="stage-intel-card">
                    <span>Failed Executions</span>
                    <strong>${formatNumber(totalFailures)}</strong>
                </div>

                <div class="stage-intel-card">
                    <span>Overall Stage Success Rate</span>
                    <strong>${overallRate}%</strong>
                </div>

            </div>


            <div class="stage-intel-charts">

                <div>

                    <h3>Average Stage Execution Time</h3>

                    <div
                        id="pipeline-stage-duration-chart"
                        class="stage-intel-chart"
                    ></div>

                </div>


                <div>

                    <h3>Successful vs Failed Executions</h3>

                    <div
                        id="pipeline-stage-success-chart"
                        class="stage-intel-chart"
                    ></div>

                </div>

            </div>


            <h3>Detailed Stage Performance</h3>

            <div class="stage-intel-table-wrap">

                <table>

                    <thead>

                        <tr>

                            <th>Stage</th>
                            <th>Executions</th>
                            <th>Successful</th>
                            <th>Failed</th>
                            <th>Average</th>
                            <th>Minimum</th>
                            <th>Maximum</th>
                            <th>Success Rate</th>

                        </tr>

                    </thead>

                    <tbody>
                        ${tableRows}
                    </tbody>

                </table>

            </div>


            <p class="stage-intel-subtitle">

                Metrics are calculated from recorded stage
                executions. Success rates may change as more
                pipeline runs are recorded.

            </p>

        `;


        if (typeof Plotly === "undefined") {

            throw new Error(
                "Plotly library is not loaded; stage table is shown without charts."
            );

        }


        // Average stage execution time chart
        await Plotly.newPlot(
            "pipeline-stage-duration-chart",
            [
                {
                    x: labels,

                    y: averageDurations,

                    type: "bar",

                    marker: {
                        color: "#38bdf8"
                    },

                    text: averageDurations.map(
                        value => `${value.toFixed(2)} sec`
                    ),

                    textposition: "auto",

                    hovertemplate:
                        "%{x}<br>Average duration: %{y:.2f} sec<extra></extra>"
                }
            ],
            {
                ...baseChartLayout,

                margin: {
                    l: 65,
                    r: 30,
                    t: 40,
                    b: 180
                },

                xaxis: {
                    title: {
                        text: ""
                    },
                    tickangle: -45,
                    automargin: true
                },

                legend: {
                    orientation: "h",
                    x: 0.5,
                    xanchor: "center",
                    y: -0.20,
                    yanchor: "top"
                },
                yaxis: {
                    ...baseChartLayout.yaxis,
                    title: "Seconds"
                }

            },
            chartConfig
        );


        // Successful vs failed stage executions
        await Plotly.newPlot(
            "pipeline-stage-success-chart",
            [
                {
                    x: labels,

                    y: stages.map(
                        stage => numeric(stage.successful_executions)
                    ),

                    name: "Successful",

                    type: "bar",

                    marker: {
                        color: "#22c55e"
                    }
                },

                {
                    x: labels,

                    y: stages.map(
                        stage => numeric(stage.failed_executions)
                    ),

                    name: "Failed",

                    type: "bar",

                    marker: {
                        color: "#ef4444"
                    }
                }
            ],
            {
                ...baseChartLayout,

                barmode: "group",

                margin: {
                    l: 55,
                    r: 20,
                    t: 20,
                    b: 90
                },

                xaxis: {
                    ...baseChartLayout.xaxis,
                    tickangle: -20
                },

                yaxis: {
                    ...baseChartLayout.yaxis,
                    title: "Executions"
                },

                legend: {
                    orientation: "h",
                    y: 1.15
                }

            },
            chartConfig
        );

    } catch (error) {

        container.innerHTML = `
            <h3>Pipeline Stage Intelligence</h3>

            <p>
                Stage performance could not be loaded:
                ${escapeHTML(error.message)}
            </p>
        `;

        console.error(
            "Pipeline stage intelligence failed:",
            error
        );

    }

}


// ============================================================
// 13. HISTORICAL ANALYTICS
// ============================================================

function historicalError(elementId, message) {

    const element = getElement(elementId);

    if (element) {

        element.innerHTML = `
            <p class="system-message">
                ${escapeHTML(message)}
            </p>
        `;

    }

    console.error(message);

}



// ------------------------------------------------------------
// 13A. HISTORICAL SNAPSHOT TRENDS
// ------------------------------------------------------------

async function loadHistoricalSnapshots() {

    const containerId = "historical-snapshot-chart";

    try {

        if (typeof Plotly === "undefined") {
            throw new Error("Plotly library is not loaded.");
        }

        const snapshots = getArray(
            await fetchAPI("/analytics/historical/snapshots")
        );

        if (!snapshots.length) {
            throw new Error("No historical snapshot data available.");
        }

        const labels = snapshots.map(
            item => new Date(item.snapshot_minute).toLocaleTimeString(
                "en-IN",
                {
                    hour: "2-digit",
                    minute: "2-digit"
                }
            )
        );

        const chartElement = document.getElementById(containerId);

        await Plotly.newPlot(
            containerId,

            [
                {
                    x: labels,

                    y: snapshots.map(
                        item => numeric(item.aircraft_records)
                    ),

                    type: "scatter",
                    mode: "lines+markers",

                    name: "Aircraft observations",

                    line: {
                        color: "#38bdf8",
                        width: 3
                    },

                    marker: {
                        size: 8
                    },

                    customdata: snapshots.map(
                        item => numeric(item.countries)
                    ),

                    hovertemplate:
                        "Time: %{x}<br>" +
                        "Aircraft observations: %{y:,}<br>" +
                        "Countries: %{customdata}<extra></extra>"
                }
            ],

            {
                ...baseChartLayout,

                margin: {
                    l: 65,
                    r: 30,
                    t: 35,
                    b: 100
                },

                xaxis: {
                    ...baseChartLayout.xaxis,

                    title: {
                        text: ""
                    },

                    tickangle: -45,
                    nticks: 12,
                    automargin: true,

                    tickfont: {
                        size: 10
                    }
                },

                yaxis: {
                    ...baseChartLayout.yaxis,
                    title: "Aircraft observations"
                }
            },

            chartConfig
        );

        // Remove previously created external title
        const oldTitle = document.getElementById(
            "historical-snapshot-axis-title"
        );

        if (oldTitle) {
            oldTitle.remove();
        }

        // Create separate X-axis title below the chart
        const axisTitle = document.createElement("div");

        axisTitle.id = "historical-snapshot-axis-title";
        axisTitle.textContent = "Snapshot Time (IST)";

        axisTitle.style.textAlign = "center";
        axisTitle.style.fontSize = "13px";
        axisTitle.style.fontWeight = "500";
        axisTitle.style.color = "#e2e8f0";
        axisTitle.style.marginTop = "6px";
        axisTitle.style.marginBottom = "12px";

        chartElement.insertAdjacentElement(
            "afterend",
            axisTitle
        );

    } catch (error) {

        historicalError(
            containerId,
            "Snapshot chart could not be loaded: " + error.message
        );

    }

}


// ------------------------------------------------------------
// 13B. COUNTRY-WISE HISTORICAL TRAFFIC
// ------------------------------------------------------------

async function loadHistoricalCountries() {

    const containerId = "historical-country-chart";

    try {

        if (typeof Plotly === "undefined") {
            throw new Error("Plotly library is not loaded.");
        }

        const countries = getArray(
            await fetchAPI("/analytics/historical/countries")
        );

        if (!countries.length) {
            throw new Error("No historical country data available.");
        }

        const sortedCountries = [...countries].reverse();

        await Plotly.newPlot(
            containerId,
            [
                {
                    x: sortedCountries.map(
                        item => numeric(item.total_observations)
                    ),

                    y: sortedCountries.map(
                        item => item.origin_country
                    ),

                    type: "bar",

                    orientation: "h",

                    marker: {
                        color: "#38bdf8"
                    },

                    customdata: sortedCountries.map(
                        item => [
                            numeric(item.unique_aircraft),
                            numeric(item.average_speed)
                        ]
                    ),

                    hovertemplate:
                        "Country: %{y}<br>" +
                        "Observations: %{x:,}<br>" +
                        "Unique aircraft: %{customdata[0]:,}<br>" +
                        "Average speed: %{customdata[1]:.2f}<extra></extra>"
                }
            ],
            {
                ...baseChartLayout,

                margin: {
                    l: 160,
                    r: 25,
                    t: 20,
                    b: 55
                },

                xaxis: {
                    ...baseChartLayout.xaxis,
                    title: "Total observations"
                },

                yaxis: {
                    ...baseChartLayout.yaxis,
                    automargin: true
                }

            },
            chartConfig
        );

    } catch (error) {

        historicalError(
            containerId,
            "Country chart could not be loaded: " + error.message
        );

    }

}



 // ------------------------------------------------------------
 // 13C. INDIA VS UNITED STATES COMPARISON
 // ------------------------------------------------------------

async function loadHistoricalComparison() {

    const containerId = "historical-comparison-chart";

    try {

        if (typeof Plotly === "undefined") {
            throw new Error("Plotly library is not loaded.");
        }

        const comparison = getArray(
            await fetchAPI("/analytics/historical/comparison")
        );

        if (!comparison.length) {
            throw new Error("No comparison data available.");
        }

        const labels = comparison.map(
            item => new Date(item.snapshot_minute).toLocaleTimeString(
                "en-IN",
                {
                    hour: "2-digit",
                    minute: "2-digit"
                }
            )
        );

        const chartElement = document.getElementById(containerId);

        await Plotly.newPlot(
            containerId,

            [
                {
                    x: labels,

                    y: comparison.map(
                        item => numeric(item.india_records)
                    ),

                    type: "scatter",
                    mode: "lines+markers",
                    name: "India",

                    line: {
                        color: "#f59e0b",
                        width: 3
                    },

                    marker: {
                        size: 8
                    }
                },

                {
                    x: labels,

                    y: comparison.map(
                        item => numeric(item.us_records)
                    ),

                    type: "scatter",
                    mode: "lines+markers",
                    name: "United States",

                    line: {
                        color: "#38bdf8",
                        width: 3
                    },

                    marker: {
                        size: 8
                    }
                }
            ],

            {
                ...baseChartLayout,

                height: 390,

                margin: {
                    l: 65,
                    r: 30,
                    t: 35,
                    b: 115
                },

                xaxis: {
                    ...baseChartLayout.xaxis,

                    title: {
                        text: ""
                    },

                    tickangle: -35,
                    nticks: 6,
                    automargin: true,

                    tickfont: {
                        size: 11
                    }
                },

                yaxis: {
                    ...baseChartLayout.yaxis,
                    title: "Aircraft observations"
                },

                legend: {
                    orientation: "h",
                    x: 0.5,
                    xanchor: "center",
                    y: -0.30,
                    yanchor: "top"
                }
            },

            chartConfig
        );

        // Remove the previous external axis title if it exists
        const oldTitle = document.getElementById(
            "historical-comparison-axis-title"
        );

        if (oldTitle) {
            oldTitle.remove();
        }

        // Create a separate title below the chart
        const axisTitle = document.createElement("div");

        axisTitle.id = "historical-comparison-axis-title";
        axisTitle.textContent = "Snapshot Time (IST)";

        axisTitle.style.textAlign = "center";
        axisTitle.style.fontSize = "13px";
        axisTitle.style.fontWeight = "500";
        axisTitle.style.color = "#e2e8f0";
        axisTitle.style.marginTop = "4px";
        axisTitle.style.marginBottom = "12px";

        chartElement.insertAdjacentElement(
            "afterend",
            axisTitle
        );

    } catch (error) {

        historicalError(
            containerId,
            "Country comparison could not be loaded: " + error.message
        );

    }

}


// ------------------------------------------------------------
// 13D. HISTORICAL DATA QUALITY
// ------------------------------------------------------------

async function loadHistoricalDataQuality() {

    const containerId = "historical-quality-cards";

    try {

        const response = await fetchAPI(
            "/analytics/historical/data-quality"
        );

        const quality = response.analytics;

        if (!quality) {
            throw new Error("Historical quality metrics are unavailable.");
        }

        const metrics = [

            {
                label: "Total Records",
                value: quality.total_records
            },

            {
                label: "Missing Coordinates",
                value: quality.missing_coordinates
            },

            {
                label: "Invalid Coordinates",
                value: quality.invalid_coordinates
            },

            {
                label: "Missing Velocity",
                value: quality.missing_velocity
            },

            {
                label: "Negative Barometric Altitude",
                value: quality.negative_baro_altitude
            },

            {
                label: "Negative Geometric Altitude",
                value: quality.negative_geo_altitude
            },

            {
                label: "Missing Aircraft ID",
                value: quality.missing_icao24
            }

        ];

        const container = getElement(containerId);

        if (!container) {
            throw new Error("Historical quality container not found.");
        }

        container.innerHTML = metrics.map(metric => `

            <div class="quality-card">

                <span>
                    ${escapeHTML(metric.label)}
                </span>

                <strong>
                    ${formatNumber(metric.value)}
                </strong>

            </div>

        `).join("");

    } catch (error) {

        historicalError(
            containerId,
            "Data quality metrics could not be loaded: " + error.message
        );

    }

}


// ------------------------------------------------------------
// 13E. LOAD ALL HISTORICAL ANALYTICS
// ------------------------------------------------------------

async function loadHistoricalAnalytics() {

    console.log("Loading historical flight analytics...");

    const tasks = await Promise.allSettled([

        loadHistoricalSnapshots(),

        loadHistoricalCountries(),

        loadHistoricalComparison(),

        loadHistoricalDataQuality()

    ]);

    tasks.forEach((task, index) => {

        if (task.status === "rejected") {

            console.error(
                `Historical analytics task ${index + 1} failed:`,
                task.reason
            );

        }

    });

    console.log("Historical analytics refresh completed.");

}


// ============================================================
// 14. LOAD COMPLETE DASHBOARD
// ============================================================

async function loadDashboard() {

    console.log("Loading SkyPulse dashboard...");

    const tasks = await Promise.allSettled([

        loadSummary(),

        loadAircraft(),

        loadCountryTraffic(),

        loadAirportActivity(),

        loadHotspots(),

        loadAnomalies(),

        loadSystemStatus(),

        loadPipelineStageIntelligence(),

        loadHistoricalAnalytics()

    ]);

    tasks.forEach((task, index) => {

        if (task.status === "rejected") {

            console.error(
                `Dashboard task ${index + 1} failed:`,
                task.reason
            );

        }

    });

    console.log("SkyPulse dashboard refresh completed.");

}


// ============================================================
// 15. START APPLICATION
// ============================================================

document.addEventListener("DOMContentLoaded", () => {

    console.log("SkyPulse initializing...");

    initializeMap();

    loadDashboard();

    // Refresh dashboard and all analytics every 60 seconds.
    setInterval(() => {

        loadDashboard();

    }, 60000);

});