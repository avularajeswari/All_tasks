
from pathlib import Path

# Load prompt from file
def load_prompt(name, version, ticket):

    file_path = Path("prompts") / f"{name}_{version}.txt"

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            prompt = file.read()

        # Fill ticket variable
        prompt = prompt.format(ticket=ticket)

        return prompt

    except FileNotFoundError:
        print("Prompt file not found:", file_path)
        return None


# Test tickets
tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address",
    "Invoice not received",
    "Cannot upload files"
]


# Load version 1 and version 2
for version in ["v1", "v2"]:

    print(f"\n========== CLASSIFIER {version.upper()} ==========")

    for ticket in tickets:

        prompt = load_prompt("classifier", version, ticket)

        if prompt:
            print("\nTicket:", ticket)
            print("\nLoaded Prompt:\n")
            print(prompt)
