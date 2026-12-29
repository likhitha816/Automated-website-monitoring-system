
from pathlib import Path
from datetime import datetime

from . import database
from .analytics import get_dashboard_data

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"


def generate_csv_report():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    history = database.get_history(limit=1000)

    file_path = REPORT_DIR / "monitoring_report.csv"

    import csv

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "id",
                "website_url",
                "status",
                "response_time",
                "content_changed",
                "checked_at"
            ]
        )

        writer.writeheader()
        writer.writerows(history)

    return str(file_path)


def generate_pdf_report():
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    dashboard = get_dashboard_data()
    history = database.get_history(limit=20)

    file_path = REPORT_DIR / "monitoring_report.pdf"

    pdf = canvas.Canvas(str(file_path), pagesize=A4)

    width, height = A4
    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "Website Monitoring Report")

    y -= 35
    pdf.setFont("Helvetica", 10)
    pdf.drawString(
        50, y,
        f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
    )

    y -= 40
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Dashboard Summary")

    y -= 25
    pdf.setFont("Helvetica", 10)

    summary_items = [
        f"Total Websites: {dashboard['total_websites']}",
        f"Online Websites: {dashboard['online_websites']}",
        f"Offline Websites: {dashboard['offline_websites']}",
        f"Uptime: {dashboard['uptime_percentage']}%",
        f"Average Response Time: {dashboard['average_response_time']} ms",
        f"Total Alerts: {dashboard['total_alerts']}"
    ]

    for item in summary_items:
        pdf.drawString(50, y, item)
        y -= 20

    y -= 15
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Recent Monitoring History")

    y -= 25
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(50, y, "Website")
    pdf.drawString(270, y, "Status")
    pdf.drawString(350, y, "Response (ms)")
    pdf.drawString(460, y, "Checked At")

    y -= 15
    pdf.setFont("Helvetica", 8)

    for record in history:
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 8)

        website = record["website_url"][:35]
        status = record["status"]
        response = str(record["response_time"] or "-")
        checked = record["checked_at"][:16]

        pdf.drawString(50, y, website)
        pdf.drawString(270, y, status)
        pdf.drawString(350, y, response)
        pdf.drawString(460, y, checked)

        y -= 15

    pdf.save()

    return str(file_path)
