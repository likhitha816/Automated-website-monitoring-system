import requests
import time
from datetime import datetime, timezone
from backend.response_analyzer import analyze_response



def check_website(url):

    result = {
        "website_url": url,
        "status": "ERROR",
        "response_time": None,
        "checked_at": None
    }

    try:

        headers = {
            "User-Agent": "PulseWatch-Monitor/1.0"
        }

        start_time = time.perf_counter()

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000, 2
        )

        result["response_time"] = response_time


        if 200 <= response.status_code < 400:

            result["status"] = "UP"

        else:

            result["status"] = "ERROR"

        result["status_code"] = response.status_code
        analysis = analyze_response(
           response.status_code,
           response_time,
           response.headers,
          len(response.content)
        )

        result["http_analysis"] = analysis

    except requests.exceptions.Timeout:

        result["status"] = "TIMEOUT"

    except requests.exceptions.ConnectionError:

        result["status"] = "DOWN"

    except requests.exceptions.RequestException:

        result["status"] = "ERROR"

    finally:

        result["checked_at"] = datetime.now(
            timezone.utc
        ).isoformat()

    return result


if __name__ == "__main__":

    website = "https://example.com"

    data = check_website(website)

    print("\nWEBSITE MONITORING RESULT")
    print("-------------------------")

    for key, value in data.items():

        print(f"{key}: {value}")
