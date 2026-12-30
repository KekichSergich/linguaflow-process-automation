import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

adress = os.environ["ZEEBE_REST_ADDRESS"]

_token = None
_token_expires = 0


def get_token():
    global _token, _token_expires
    if _token and time.time() < _token_expires - 60:
        return _token

    response = requests.post(
        os.environ["CAMUNDA_OAUTH_URL"],
        data={
            "grant_type": "client_credentials",
            "client_id": os.environ["ZEEBE_CLIENT_ID"],
            "client_secret": os.environ["ZEEBE_CLIENT_SECRET"],
            "audience": os.environ["ZEEBE_TOKEN_AUDIENCE"],
        },
        timeout=15,
    )
    response.raise_for_status()
    body = response.json()
    _token = body["access_token"]
    _token_expires = time.time() + body["expires_in"]
    return _token


def camunda(method, path, json=None):
    url = f"{adress}/v2{path}"
    token = get_token()
    response = requests.request(
        method,
        url,
        headers={"Authorization": f"Bearer {token}"},
        json=json,
        timeout=30,
    )
    response.raise_for_status()
    if response.content:
        return response.json()
    return None


if __name__ == "__main__":
    print(camunda("GET", "/topology")["gatewayVersion"])