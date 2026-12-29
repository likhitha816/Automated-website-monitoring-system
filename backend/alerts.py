
from . import database

SLOW_RESPONSE_MS = 2000


def process_alerts(website_url, status, response_time=None, content_changed=False):
    """Save monitoring results and generate alerts."""

    previous = database.get_previous_result(website_url)
    status = (status or "UNKNOWN").upper()

    database.save_monitoring_result(
        website_url=website_url,
        status=status,
        response_time=response_time,
        content_changed=content_changed
    )

    created_alerts = []

    # Website DOWN alert
    if status != "UP":
        if not previous or previous["status"] == "UP":
            alert_id = database.add_alert(
                website_url,
                "DOWN",
                f"{website_url} is unavailable. Status: {status}."
            )
            created_alerts.append(alert_id)

    # Website recovery alert
    elif previous and previous["status"] != "UP":
        alert_id = database.add_alert(
            website_url,
            "RECOVERY",
            f"{website_url} is back online."
        )
        created_alerts.append(alert_id)

    # Slow response alert
    if status == "UP" and response_time is not None:
        response_time = float(response_time)

        was_slow = (
            previous
            and previous["status"] == "UP"
            and previous["response_time"] is not None
            and float(previous["response_time"]) > SLOW_RESPONSE_MS
        )

        if response_time > SLOW_RESPONSE_MS and not was_slow:
            alert_id = database.add_alert(
                website_url,
                "SLOW",
                f"{website_url} responded slowly ({response_time:.0f} ms)."
            )
            created_alerts.append(alert_id)

    # Content change alert
    if content_changed:
        alert_id = database.add_alert(
            website_url,
            "CONTENT_CHANGED",
            f"Content change detected on {website_url}."
        )
        created_alerts.append(alert_id)

    return created_alerts
