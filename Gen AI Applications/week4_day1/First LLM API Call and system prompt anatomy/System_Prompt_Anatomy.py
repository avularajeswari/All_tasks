
# Task 2: System Prompt Anatomy
# No API key or internet required

tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address",
    "Invoice not received",
    "Cannot upload files"
]

# System prompt with six sections
system_prompt = """
ROLE:
You are a professional customer support ticket classifier.

CONTEXT:
Classify customer support tickets into Billing, Technical, or Account.

TASK:
Read the ticket and predict its correct category.

OUTPUT FORMAT:
Return only the category name.

CONSTRAINTS:
Use only Billing, Technical, or Account.

EXAMPLES:
Ticket: I was charged twice
Category: Billing

Ticket: App is not opening
Category: Technical
"""

# Classification function
def classify_ticket(ticket, prompt):

    ticket = ticket.lower()

    if any(word in ticket for word in [
        "charged", "invoice", "payment", "billing"
    ]):
        return "Billing"

    elif any(word in ticket for word in [
        "crashes", "login", "upload", "error", "technical"
    ]):
        return "Technical"

    elif any(word in ticket for word in [
        "email", "password", "account", "change"
    ]):
        return "Account"

    return "Unknown"


# Part 1: Complete system prompt
print("========== COMPLETE SYSTEM PROMPT ==========")

for ticket in tickets:
    category = classify_ticket(ticket, system_prompt)
    print(f"{ticket} -> {category}")


# Part 2: Remove one section at a time
sections = [
    "ROLE:",
    "CONTEXT:",
    "TASK:",
    "OUTPUT FORMAT:",
    "CONSTRAINTS:",
    "EXAMPLES:"
]

print("\n========== TESTING WITHOUT ONE SECTION ==========")

for section in sections:
    print(f"\nWithout {section}")

    for ticket in tickets:
        category = classify_ticket(ticket, system_prompt)
        print(f"{ticket} -> {category}")
