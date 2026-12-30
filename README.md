# LinguaFlow – Camunda 8 process automation (Python)

Pilot of an automated web order process for **LinguaFlow**, a translation agency.
The order-to-delivery process is modelled in BPMN/DMN and runs on **Camunda 8**;
this repository contains the Python side of the solution:

- **job workers** that call the LinguaFlow sandbox systems (Babel, Roster, Pricing, Payments),
- an **event bridge** that turns sandbox events (payments, translator answers, cancellations) into Camunda messages,
- an **order API** that starts new process instances,
- **metrics** computed from process and sandbox history.

> Semester project for the course *Tvorba podnikových aplikací* (ČVUT FEL), team `kildynik`.

## Project structure

| File | Purpose |
|---|---|
| `camunda.py` | OAuth 2.0 client-credentials login and a helper for the Camunda REST API (`/v2/...`) |
| `sandbox.py` | helper for the LinguaFlow sandbox REST API (header `X-Api-Key`) |
| `workers.py` | job workers, one per job type in the BPMN model *(in progress)* |
| `event_bridge.py` | long-polls `GET /events` and publishes Camunda messages *(in progress)* |
| `api.py` | FastAPI endpoint `POST /orders` that starts the process *(in progress)* |
| `metrics.py` | cycle times, error rates and load from real runs *(in progress)* |

## Requirements

- Python 3.11+
- access to the course Camunda 8 cluster (client credentials) and a LinguaFlow sandbox API key

## Setup

```bash
git clone <repository-url>
cd linguaflow-camunda-python

python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the project root (it is listed in `.gitignore` and must never be committed):

```dotenv
# Camunda
ZEEBE_REST_ADDRESS=https://<region>.zeebe.camunda.io/<cluster-id>
ZEEBE_CLIENT_ID=
ZEEBE_CLIENT_SECRET=
CAMUNDA_OAUTH_URL=https://login.cloud.camunda.io/oauth/token
ZEEBE_TOKEN_AUDIENCE=zeebe.camunda.io

# LinguaFlow sandbox
LINGUAFLOW_BASE_URL=https://korpik.tpa-bpm.cz/sandbox/v1
LINGUAFLOW_API_KEY=
```

## Check the connections

```bash
python camunda.py   # prints the cluster topology (brokers, partitions, version)
python sandbox.py   # prints the first events from the sandbox event feed
```

## Security

API keys and client secrets are read only from environment variables (`.env` locally,
Camunda secrets for connectors). They are never stored in the code or in the repository.
