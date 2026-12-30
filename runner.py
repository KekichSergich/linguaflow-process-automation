import time

import requests

from camunda import camunda


class BusinessError(Exception):
    """Business rejection -> BPMN error in the process (do not retry)."""

    def __init__(self, code, message, variables=None):
        super().__init__(message)
        self.code = code
        self.variables = variables or {}


def complete(job, variables):
    camunda("POST", f"/jobs/{job['jobKey']}/completion", json={"variables": variables})


def throw_error(job, error):
    camunda(
        "POST",
        f"/jobs/{job['jobKey']}/error",
        json={
            "errorCode": error.code,
            "errorMessage": str(error),
            "variables": error.variables,
        },
    )


def fail(job, error):
    retries_left = job["retries"] - 1
    backoff_ms = min(60000, 2000 * 2 ** (5 - job["retries"]))

    if isinstance(error, requests.HTTPError) and error.response.status_code == 429:
        retry_after = error.response.headers.get("Retry-After")
        if retry_after:
            backoff_ms = int(float(retry_after) * 1000)

    message = f"{type(error).__name__}: {error}"
    if isinstance(error, requests.HTTPError):
        message += f" | {error.response.text[:300]}"

    camunda(
        "POST",
        f"/jobs/{job['jobKey']}/failure",
        json={
            "retries": retries_left,
            "errorMessage": message[:500],
            "retryBackOff": backoff_ms,
        },
    )


def handle_job(job, handler):
    try:
        result = handler(job["variables"])
        complete(job, result)
        print(f"OK    {job['type']}  job {job['jobKey']}")
    except BusinessError as e:
        throw_error(job, e)
        print(f"ERROR {job['type']}  {e.code}: {e}")
    except Exception as e:
        fail(job, e)
        print(f"FAIL  {job['type']}  {e}  (retries left: {job['retries'] - 1})")


def run_worker(job_type, handler):
    print(f"Worker {job_type} is running... (Ctrl+C to stop)")
    while True:
        try:
            response = camunda(
                "POST",
                "/jobs/activation",
                json={
                    "type": job_type,
                    "worker": "kildynik-python",
                    "timeout": 60000,
                    "maxJobsToActivate": 5,
                    "requestTimeout": 20000,
                },
            )
            for job in response["jobs"]:
                handle_job(job, handler)
        except Exception as e:
            print(f"Camunda connection error: {e} - retrying in 5 s")
            time.sleep(5)