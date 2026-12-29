import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()
adress = os.environ["ZEEBE_REST_ADDRESS"]

def get_token():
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
    return body["access_token"]


def camunda(method, path):
    url = f"{adress}/v2{path}"
    token = get_token()
    response = requests.request(
        method, 
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    topo = camunda("GET", "/topology")
    print(topo)
