from camunda import camunda

odpoved = camunda(
    "POST",
    "/jobs/activation",
    json={
        "type": "kildynik-babel-create-order",
        "worker": "kildynik-python",
        "timeout": 10000,
        "maxJobsToActivate": 1,
        "requestTimeout": 5000,
    },
)

for job in odpoved["jobs"]:
    print("jobKey:   ", job["jobKey"])
    print("retries:  ", job["retries"])
    print("variables:", job["variables"])

if not odpoved["jobs"]:
    print("No jobs available.")