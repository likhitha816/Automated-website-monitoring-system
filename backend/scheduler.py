import requests

from apscheduler.schedulers.blocking import BlockingScheduler

from backend.website_monitor import check_website
from backend.content_detector import detect_content_change
from backend import database

# Websites to monitor
WEBSITES = [
    "https://google.com",
    "https://example.com",
    "https://github.com"
]


# Previous content hashes
#previous_hashes = {}


# Backend API
API_URL = "http://127.0.0.1:5000/api/monitoring-result"


def monitor_website(url):

    print("\nChecking website:", url)

    # Step 1: Check website availability
    result = check_website(url)

    print("Website Status:", result["status"])

    print("Response Time:", result["response_time"])


    # Step 2: Detect content changes
    content_changed = False

    if result["status"] == "UP":

        # Retrieve previous hash from SQLite database
        previous_hash = database.get_content_hash(url)

        content_result = detect_content_change(url, previous_hash)

        if content_result["success"]:

            current_hash = content_result["current_hash"]

            if previous_hash is not None:
                content_changed = content_result["content_changed"]

            # Save latest hash permanently in SQLite
            database.save_content_hash(url, current_hash)

            print("Content Status:", content_result["message"])

    else:
        print("Content Check Failed:", content_result["message"])

    # Step 3: Prepare backend data
    payload = {

        "website_url": url,

        "status": result["status"],

        "response_time": result["response_time"],

        "content_changed": content_changed

    }


    # Step 4: Send monitoring results to backend
    try:

        response = requests.post(
            API_URL,
            json=payload,
            timeout=5
        )

        response.raise_for_status()

        print("Monitoring result sent successfully.")

    except requests.exceptions.RequestException as error:

        print("Backend connection failed:", error)


    print("Monitoring completed for:", url)


def monitor_all_websites():

    print("\n================================")

    print("AUTOMATED WEBSITE MONITORING")

    print("================================")


    for website in WEBSITES:

        try:

            monitor_website(website)

        except Exception as error:

            print("Monitoring failed:", website, error)


    print("\nAll website checks completed.")


def start_scheduler():

    # Initialize database tables before monitoring
    database.init_db()

    scheduler = BlockingScheduler()

    print("Database initialized successfully.")

    monitor_all_websites()

    scheduler.add_job(
        monitor_all_websites,
        trigger="interval",
        minutes=5,
        id="website_monitoring",
        max_instances=1,
        coalesce=True
    )

    print("\nScheduler started successfully.")
    print("Monitoring interval: 5 minutes")

    try:
        scheduler.start()

    except KeyboardInterrupt:
        scheduler.shutdown()
        print("\nScheduler stopped.")

if __name__ == "__main__":

    start_scheduler()
