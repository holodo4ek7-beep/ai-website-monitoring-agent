import requests
import certifi


def fetch_page(url: str, timeout: int, user_agent: str):
    headers = {
        "User-Agent": user_agent
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=timeout,
        verify=certifi.where()
    )
    response.raise_for_status()

    return response.text, str(response.url), response.status_code