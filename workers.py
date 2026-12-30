import requests

from runner import BusinessError, run_worker
from sandbox import sandbox


def create_order(variables):
    # 1. find the customer by e-mail
    customers = sandbox("GET", "/babel/customers", params={"query": variables["customerEmail"]})
    existing = [c for c in customers if c["email"].lower() == variables["customerEmail"].lower()]
    if existing:
        customer_part = {"customerId": existing[0]["id"]}
    else:
        customer_part = {
            "customer": {
                "name": variables["customerName"],
                "email": variables["customerEmail"],
                "segment": "B2C",
            }
        }

    # 2. create the order (idempotent via requestId)
    try:
        order = sandbox(
            "POST",
            "/babel/orders",
            headers={"Idempotency-Key": variables["requestId"]},
            json={
                **customer_part,
                "sourceLang": variables["sourceLang"],
                "targetLang": variables["targetLang"],
                "serviceType": "TRANSLATION",
                "specialisation": variables["specialisation"],
                "deadline": variables["deadline"],
                "rush": variables["rush"],
                "externalReference": variables["requestId"],
            },
        )
    except requests.HTTPError as e:
        if e.response.status_code == 422:
            code = e.response.json().get("error", {}).get("code", "REJECTED")
            raise BusinessError("ORDER_REJECTED", f"Babel rejected the order: {code}", {"rejectReason": code})
        raise

    # 3. upload the source text (only if not uploaded yet)
    if not order["files"]:
        sandbox(
            "POST",
            f"/babel/orders/{order['id']}/files",
            files={"file": ("source.txt", variables["sourceText"].encode("utf-8"), "text/plain")},
        )

    # 4. reload the order to get the computed page count
    order = sandbox("GET", f"/babel/orders/{order['id']}")

    # 5. variables returned to the process
    return {
        "orderId": order["id"],
        "customerId": order["customerId"],
        "pages": order["pages"],
        "wordCount": order["wordCount"],
        "orderStatus": order["status"],
        "offerCount": 0,
        "paymentAttempts": 0,
        "reworkCount": 0,
    }


if __name__ == "__main__":
    run_worker("kildynik-babel-create-order", create_order)