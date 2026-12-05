
def classify_ticket(ticket):

    ticket = ticket.lower()

    if any(word in ticket for word in ["charged", "payment", "invoice", "bill", "refund"]):
        return "Billing"

    elif any(word in ticket for word in ["crashes", "crash", "upload", "files", "bug", "error"]):
        return "Technical"

    elif any(word in ticket for word in ["email", "password", "account", "address"]):
        return "Account"

    else:
        return "Unknown"


tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address",
    "Invoice not received",
    "Cannot upload files"
]

for ticket in tickets:
    print(ticket, "->", classify_ticket(ticket))
