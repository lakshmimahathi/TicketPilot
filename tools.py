
# Sample order database
orders = {
    "A123": "Shipped",
    "A124": "Delivered",
    "A125": "Processing",
    "A126": "Cancelled",
    "A127": "Out for delivery",
    "A128": "Processing"
}


# Function to check order status
def lookup_order_status(order_id: str) -> dict:

    if order_id in orders:
        return {
            "order_id": order_id,
            "status": orders[order_id]
        }

    return {
        "order_id": order_id,
        "status": "not found"
    }



def classify_ticket_category(text: str) -> str:
    text = text.lower()

    billing_keywords = [
        "payment", "charged", "charge", "refund", "money", "billing"
    ]

    cancellation_keywords = [
        "cancel", "cancellation"
    ]

    shipping_keywords = [
        "delivery", "delivered", "shipping",
        "package", "address", "tracking"
    ]

    bug_keywords = [
        "crash", "error", "bug", "login", "not working",
        "application", "website"
    ]

    if any(word in text for word in billing_keywords):
        return "billing"

    elif any(word in text for word in cancellation_keywords):
        return "other"

    elif any(word in text for word in shipping_keywords):
        return "shipping"

    elif any(word in text for word in bug_keywords):
        return "bug"

    else:
        return "other"

def check_refund_eligibility(order_id: str) -> dict:
    if order_id not in orders:
        return {
            "order_id": order_id,
            "eligible": False,
            "reason": "Order not found"
        }

    status = orders[order_id]

    if status in ["Delivered", "Cancelled"]:
        return {
            "order_id": order_id,
            "eligible": True,
            "reason": "Order qualifies for a refund review"
        }

    return {
        "order_id": order_id,
        "eligible": False,
        "reason": "Order is not yet delivered or cancelled"
    }
