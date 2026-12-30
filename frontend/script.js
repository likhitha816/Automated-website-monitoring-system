
const API_BASE_URL = "http://127.0.0.1:5000";

// Wait until the page is completely loaded
document.addEventListener("DOMContentLoaded", () => {
    initializeDashboard();
    setupEventListeners();

    // Automatically refresh dashboard every 30 seconds
    setInterval(() => {
        initializeDashboard();
    }, 30000);
});

// Connect to Flask backend
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...(options.headers || {})
            }
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        return await response.json();

    } catch (error) {
        console.error("Backend connection error:", error);
        throw error;
    }
}

// Initialize dashboard
async function initializeDashboard() {
    try {
        await loadDashboard();
        await loadAlerts();
        await loadHistory();
        await loadResponseTimes();

        showConnectionStatus(true);

    } catch (error) {
        showConnectionStatus(false);
        showNotification(
            "Cannot connect to backend. Start the Flask server first.",
            "error"
        );
    }
}

// Load dashboard statistics
async function loadDashboard() {
    const data = await apiRequest("/api/dashboard");

    setText("totalWebsites", data.total_websites ?? 0);
    setText("onlineWebsites", data.online_websites ?? 0);
    setText("offlineWebsites", data.offline_websites ?? 0);
    setText("uptimePercentage", `${data.uptime_percentage ?? 0}%`);
    setText(
        "averageResponseTime",
        `${data.average_response_time ?? 0} ms`
    );
    setText("totalAlerts", data.total_alerts ?? 0);

    displayWebsites(data.websites || []);
}

// Display website information
function displayWebsites(websites) {
    const container = document.getElementById("websiteList");

    if (!container) return;

    if (websites.length === 0) {
        container.innerHTML = `
            <p class="empty-state">No monitoring records available.</p>
        `;
        return;
    }

    container.innerHTML = websites.map(website => {
        const isOnline = website.status === "UP";

        return `
            <div class="website-item">
                <div class="website-info">
                    <strong>${escapeHTML(website.website_url)}</strong>
                    <span class="status ${isOnline ? "online" : "offline"}">
                        ${isOnline ? "Online" : "Offline"}
                    </span>
                </div>
                <div class="website-response">
                    Response: ${
                        website.response_time ?? "-"
                    } ms
                </div>
                <small>
                    Last checked: ${escapeHTML(website.checked_at || "-")}
                </small>
            </div>
        `;
    }).join("");
}

// Load historical monitoring data
async function loadHistory() {
    const history = await apiRequest("/api/history");

    const container = document.getElementById("historyList");

    if (!container) return;

    if (!history.length) {
        container.innerHTML = `
            <p class="empty-state">No historical data available.</p>
        `;
        return;
    }

    container.innerHTML = history.map(record => `
        <div class="history-item">
            <strong>${escapeHTML(record.website_url)}</strong>
            <span>${escapeHTML(record.status)}</span>
            <span>${record.response_time ?? "-"} ms</span>
            <small>${escapeHTML(record.checked_at)}</small>
        </div>
    `).join("");
}

// Load alerts
async function loadAlerts() {
    const alerts = await apiRequest("/api/alerts");

    const container = document.getElementById("alertList");

    if (!container) return;

    if (!alerts.length) {
        container.innerHTML = `
            <p class="empty-state">No alerts available.</p>
        `;
        return;
    }

    container.innerHTML = alerts.map(alert => `
        <div class="alert-item">
            <div>
                <strong>${escapeHTML(alert.alert_type)}</strong>
                <p>${escapeHTML(alert.message)}</p>
                <small>${escapeHTML(alert.created_at)}</small>
            </div>

            <button
                class="mark-read-btn"
                data-alert-id="${alert.id}"
                ${alert.is_read ? "disabled" : ""}
            >
                ${alert.is_read ? "Read" : "Mark as read"}
            </button>
        </div>
    `).join("");

    container.querySelectorAll(".mark-read-btn").forEach(button => {
        button.addEventListener("click", async () => {
            await markAlertRead(button.dataset.alertId);
        });
    });
}

// Mark alert as read
async function markAlertRead(alertId) {
    try {
        await apiRequest(`/api/alerts/${alertId}/read`, {
            method: "POST"
        });

        await loadAlerts();
        showNotification("Alert marked as read.", "success");

    } catch (error) {
        showNotification("Unable to update alert.", "error");
    }
}

// Load response-time analytics
async function loadResponseTimes() {
    const records = await apiRequest("/api/analytics/response-times");

    const container = document.getElementById("responseTimeList");

    if (!container) return;

    if (!records.length) {
        container.innerHTML = `
            <p class="empty-state">No response-time data available.</p>
        `;
        return;
    }

    container.innerHTML = records.map(record => `
        <div class="response-item">
            <span>${escapeHTML(record.website_url)}</span>
            <strong>${record.response_time} ms</strong>
            <small>${escapeHTML(record.checked_at)}</small>
        </div>
    `).join("");

    drawResponseChart(records);
}

// Draw a simple response-time chart
function drawResponseChart(records) {
    const canvas = document.getElementById("responseChart");

    if (!canvas) return;

    const ctx = canvas.getContext("2d");

    const width = canvas.width;
    const height = canvas.height;

    ctx.clearRect(0, 0, width, height);

    const values = records.map(record => record.response_time);

    if (!values.length) return;

    const maxValue = Math.max(...values, 100);
    const padding = 35;
    const chartWidth = width - padding * 2;
    const chartHeight = height - padding * 2;

    // Chart background
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, width, height);

    // Grid lines
    ctx.strokeStyle = "#e5e7eb";
    ctx.lineWidth = 1;

    for (let i = 0; i <= 4; i++) {
        const y = padding + (chartHeight / 4) * i;

        ctx.beginPath();
        ctx.moveTo(padding, y);
        ctx.lineTo(width - padding, y);
        ctx.stroke();
    }

    // Draw response-time line
    ctx.strokeStyle = "#6366f1";
    ctx.lineWidth = 3;
    ctx.beginPath();

    values.forEach((value, index) => {
        const x = padding +
            (values.length === 1
                ? chartWidth / 2
                : (index / (values.length - 1)) * chartWidth);

        const y = height - padding -
            (value / maxValue) * chartHeight;

        if (index === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    });

    ctx.stroke();

    // Draw points
    values.forEach((value, index) => {
        const x = padding +
            (values.length === 1
                ? chartWidth / 2
                : (index / (values.length - 1)) * chartWidth);

        const y = height - padding -
            (value / maxValue) * chartHeight;

        ctx.fillStyle = "#4f46e5";
        ctx.beginPath();
        ctx.arc(x, y, 4, 0, Math.PI * 2);
        ctx.fill();
    });
}

// Setup dashboard buttons
function setupEventListeners() {
    const refreshButton = document.getElementById("refreshBtn");

    if (refreshButton) {
        refreshButton.addEventListener("click", async () => {
            await initializeDashboard();
        });
    }

    const demoButton = document.getElementById("demoDataBtn");

    if (demoButton) {
        demoButton.addEventListener("click", async () => {
            try {
                await apiRequest("/api/demo-data", {
                    method: "POST"
                });

                await initializeDashboard();

                showNotification(
                    "Demo monitoring data generated successfully.",
                    "success"
                );

            } catch (error) {
                showNotification("Unable to generate demo data.", "error");
            }
        });
    }

    const csvButton = document.getElementById("downloadCsvBtn");

    if (csvButton) {
        csvButton.addEventListener("click", () => {
            window.location.href =
                `${API_BASE_URL}/api/reports/history.csv`;
        });
    }

    const pdfButton = document.getElementById("downloadPdfBtn");

    if (pdfButton) {
        pdfButton.addEventListener("click", () => {
            window.location.href =
                `${API_BASE_URL}/api/reports/summary.pdf`;
        });
    }
}

// Display connection status
function showConnectionStatus(connected) {
    const element = document.getElementById("connectionStatus");

    if (!element) return;

    element.textContent = connected
        ? "Backend Connected"
        : "Backend Disconnected";

    element.className = connected
        ? "connection-status connected"
        : "connection-status disconnected";
}

// Helper: update HTML text
function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value;
    }
}

// Helper: show notifications
function showNotification(message, type = "success") {
    let notification = document.getElementById("notification");

    if (!notification) {
        notification = document.createElement("div");
        notification.id = "notification";
        document.body.appendChild(notification);
    }

    notification.textContent = message;
    notification.className = `notification ${type}`;
    notification.style.display = "block";

    setTimeout(() => {
        notification.style.display = "none";
    }, 3500);
}

// Helper: safely display text from the backend
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}
