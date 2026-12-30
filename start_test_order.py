import uuid
from datetime import datetime, timedelta, timezone

from camunda import camunda

request_id = f"req-{uuid.uuid4()}"
deadline = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()

odpoved = camunda(
    "POST",
    "/messages/publication",
    json={
        "name": "kildynik.web-order.submitted",
        "correlationKey": "",
        "variables": {
            "requestId": request_id,
            "customerName": "Jana Testová",
            "customerEmail": "jana.testova@example.com",
            "sourceLang": "cs",
            "targetLang": "en",
            "specialisation": "GENERAL",
            "noMt": False,
            "rush": False,
            "deadline": deadline,
            "sourceText": "Dobrý den, prosím o překlad této krátké zprávy do angličtiny.",
        },
    },
)
print("requestId:", request_id)
print(odpoved)