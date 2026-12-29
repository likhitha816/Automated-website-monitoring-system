
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from backend import database
from backend.alerts import process_alerts
from backend.analytics import (
    get_dashboard_data,
    get_response_time_data
)

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Flask application
app = Flask(__name__)
CORS(app)

# Initialize database
database.init_db()


# --------------------------------
# FRONTEND ROUTES
# --------------------------------

@app.route("/")
def home():
    return send_from_directory(str(FRONTEND_DIR), "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(str(FRONTEND_DIR), filename)


# --------------------------------
# BACKEND HEALTH CHECK
# --------------------------------

@app.route("/api/health")
def health():
    return jsonify({
        "success": True,
        "message": "Website Monitoring System is running"
    })


# --------------------------------
# DASHBOARD
# --------------------------------

@app.route("/api/dashboard")
def dashboard():
    return jsonify(get_dashboard_data())


# --------------------------------
# HISTORICAL DATA
# --------------------------------

@app.route("/api/history")
def history():
    return jsonify(database.get_history(limit=100))


# --------------------------------
# ALERT NOTIFICATIONS
# --------------------------------

@app.route("/api/alerts")
def alerts():
    return jsonify(database.get_alerts(limit=100))


@app.route("/api/alerts/<int:alert_id>/read", methods=["POST"])
def mark_alert_read(alert_id):
    success = database.mark_alert_read(alert_id)

    return jsonify({
        "success": success,
        "message": "Alert updated"
    })


# --------------------------------
# PERFORMANCE ANALYTICS
# --------------------------------

@app.route("/api/analytics/response-times")
def response_times():
    return jsonify(get_response_time_data())


# --------------------------------
# RECEIVE MONITORING RESULTS
# --------------------------------

@app.route("/api/monitoring-result", methods=["POST"])
def monitoring_result():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "No monitoring data received"
        }), 400

    required_fields = [
        "website_url",
        "status",
        "response_time"
    ]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "success": False,
                "message": f"Missing field: {field}"
            }), 400

    try:
        created_alerts = process_alerts(
            website_url=data["website_url"],
            status=data["status"],
            response_time=data["response_time"],
            content_changed=data.get("content_changed", False)
        )

        return jsonify({
            "success": True,
            "message": "Monitoring result saved successfully",
            "alerts_created": created_alerts
        })

    except Exception as error:
        app.logger.exception("Monitoring result error")

        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# --------------------------------
# CSV REPORT GENERATION
# --------------------------------

@app.route("/api/reports/history.csv")
def csv_report():
    from backend.reports import generate_csv_report

    file_path = generate_csv_report()

    return send_from_directory(
        str(Path(file_path).parent),
        Path(file_path).name,
        as_attachment=True
    )


# --------------------------------
# PDF REPORT GENERATION
# --------------------------------

@app.route("/api/reports/summary.pdf")
def pdf_report():
    from backend.reports import generate_pdf_report

    file_path = generate_pdf_report()

    return send_from_directory(
        str(Path(file_path).parent),
        Path(file_path).name,
        as_attachment=True
    )


# --------------------------------
# LOAD DEMO DATA
# --------------------------------

@app.route("/api/demo-data", methods=["POST"])
def demo_data():

    import random

    sample_websites = [
        "https://google.com",
        "https://github.com",
        "https://python.org",
        "https://example.com",
        "https://stackoverflow.com"
    ]

    try:
        for website in sample_websites:

            status = random.choices(
                ["UP", "DOWN"],
                weights=[9, 1]
            )[0]

            response_time = (
                random.randint(150, 1800)
                if status == "UP"
                else None
            )

            process_alerts(
                website_url=website,
                status=status,
                response_time=response_time,
                content_changed=False
            )

        return jsonify({
            "success": True,
            "message": "Demo data generated successfully",
            "websites": len(sample_websites)
        })

    except Exception as error:
        app.logger.exception("Demo data generation failed")

        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# --------------------------------
# RUN APPLICATION
# --------------------------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
