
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
