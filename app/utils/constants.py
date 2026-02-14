VALID_TRANSITIONS = {
    "Pending": ["Paid"],
    "Paid": ["Shipped"],
    "Shipped": ["Delivered"],
    "Delivered": []
}
