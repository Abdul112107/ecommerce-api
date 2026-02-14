def validate_product(data):
    if not data.get("name"):
        return "Product name is required"

    if not isinstance(data.get("price"), (int, float)):
        return "Price must be a number"

    if not isinstance(data.get("stock"), int):
        return "Stock must be an integer"

    return None


def validate_category(data):
    if not data.get("name"):
        return "Category name is required"
    return None


def validate_order(data):
    if not data.get("idempotency_key"):
        return "Idempotency key required"
    return None
