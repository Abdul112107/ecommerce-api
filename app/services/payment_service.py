import random

def process_payment(order_id, amount):
    # Simulated success
    return {
        "status": "success",
        "transaction_id": f"TXN-{order_id}-{random.randint(1000,9999)}"
    }
