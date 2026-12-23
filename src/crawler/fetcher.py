import requests

def fetch_page(url):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers, timeout=20)

    response.raise_for_status()
    content_type = response.headers.get("Content-Type")
    return response.text , content_type