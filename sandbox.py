import os

import requests
from dotenv import load_dotenv

load_dotenv()

base_url = os.environ["LINGUAFLOW_BASE_URL"]
api_key = os.environ["LINGUAFLOW_API_KEY"]


def sandbox(method, path, json=None, params=None):
    url = f"{base_url}{path}"
    response = requests.request(
        method,
        url,
        headers={"X-Api-Key": api_key},
        json=json,
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    events = sandbox("GET", "/events", params={"limit": 5})
    print(events)
