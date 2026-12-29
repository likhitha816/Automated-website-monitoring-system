
from . import database


def get_dashboard_data():
    """Generate dashboard statistics."""

    websites = database.get_latest_per_website()
    alerts = database.get_alerts()

    total_websites = len(websites)

    online_websites = sum(
        1 for website in websites
        if website["status"].upper() == "UP"
    )

    offline_websites = total_websites - online_websites

    uptime_percentage = (
        round((online_websites / total_websites) * 100, 2)
        if total_websites else 0
    )

    response_times = [
        float(website["response_time"])
        for website in websites
        if website["status"].upper() == "UP"
        and website["response_time"] is not None
    ]

    average_response_time = (
        round(sum(response_times) / len(response_times), 2)
        if response_times else 0
    )

    return {
        "total_websites": total_websites,
        "online_websites": online_websites,
        "offline_websites": offline_websites,
        "uptime_percentage": uptime_percentage,
        "average_response_time": average_response_time,
        "total_alerts": len(alerts),
        "websites": websites
    }


def get_response_time_data():
    """Return recent response-time records for charts."""

    history = database.get_history(limit=20)

    chart_data = []

    for record in reversed(history):
        if record["response_time"] is not None:
            chart_data.append({
                "website_url": record["website_url"],
                "response_time": float(record["response_time"]),
                "checked_at": record["checked_at"]
            })

    return chart_data
