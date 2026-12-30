import requests
import hashlib

from bs4 import BeautifulSoup


def get_website_content(url):

    try:

        headers = {
            "User-Agent": "PulseWatch-Monitor/1.0"
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()

        # Extract HTML content

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove unnecessary elements

        for element in soup(
            ["script", "style", "noscript"]
        ):
            element.decompose()

        # Extract meaningful text

        content = soup.get_text(
            separator=" ",
            strip=True
        )

        return content

    except requests.exceptions.RequestException as e:

        print("Website request failed:", e)

        return None


def generate_content_hash(content):

    content = content.strip()

    hash_object = hashlib.sha256(
        content.encode("utf-8")
    )

    return hash_object.hexdigest()


def detect_content_change(url, previous_hash=None):

    content = get_website_content(url)

    if content is None:

        return {
            "success": False,
            "content_changed": False,
            "current_hash": None,
            "message": "Unable to retrieve website content."
        }

    current_hash = generate_content_hash(content)

    # First monitoring attempt

    if previous_hash is None:

        return {
            "success": True,
            "content_changed": False,
            "current_hash": current_hash,
            "message": "Initial content baseline created."
        }

    # Compare previous and current hashes

    if current_hash != previous_hash:

        return {
            "success": True,
            "content_changed": True,
            "current_hash": current_hash,
            "message": "Website content has changed."
        }

    return {
        "success": True,
        "content_changed": False,
        "current_hash": current_hash,
        "message": "Website content has not changed."
    }


if __name__ == "__main__":

    url = "https://example.com"

    result = detect_content_change(url)

    print("\nWEBSITE CONTENT DETECTION")
    print("------------------------")

    for key, value in result.items():

        print(f"{key}: {value}")