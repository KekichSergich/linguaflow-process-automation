import os

import requests
from dotenv import load_dotenv

load_dotenv()

base_url = os.environ["LINGUAFLOW_BASE_URL"]
api_key = os.environ["LINGUAFLOW_API_KEY"]


def sandbox(method, path, json=None, params=None, headers=None, files=None):
    url = f"{base_url}{path}"
    all_headers = {"X-Api-Key": api_key}
    if headers:
        all_headers.update(headers)
    response = requests.request(
        method,
        url,
        headers=all_headers,
        json=json,
        params=params,
        files=files,
        timeout=30,
    )
    response.raise_for_status()
    if response.content:
        return response.json()
    return None


if __name__ == "__main__":
    events = sandbox("GET", "/events", params={"limit": 5})
    print(events)