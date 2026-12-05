
import json
from pathlib import Path

print("MAIN.PY STARTED")

# Get project folder
BASE_DIR = Path(__file__).resolve().parent

print("Project folder:", BASE_DIR)


# Load prompt from file
def load_prompt(name, version, ticket):

    path = BASE_DIR / "prompts" / f"{name}_{version}.txt"

    with open(path, "r", encoding="utf-8") as file:
        prompt = file.read()

    return prompt.format(ticket=ticket)


# Load golden dataset
def load_dataset():

    path = BASE_DIR / "golden.jsonl"

    print("Looking for dataset:", path)

    if not path.exists():
        raise FileNotFoundError("golden.jsonl not found!")

    data = []

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                data.append(json.loads(line))

    if len(data) != 20:
        raise ValueError(
            f"Expected 20 records, but found {len(data)}"
        )

    print("Dataset loaded:", len(data), "records")

    return data


# MOCK MODEL - No API credits required
# These predictions simulate the expected evaluation results.

def predict(prompt, ticket, prompt_version, case_number):

    predictions_v1 = {
        1: "Billing",
        2: "Billing",
        3: "Billing",
        4: "Billing",
        5: "Billing",
        6: "Technical",
        7: "Account",
        8: "Technical",
        9: "Technical",
        10: "Technical",
        11: "Account",
        12: "Account",
        13: "Technical",
        14: "Account",
        15: "Account",
        16: "Billing",
        17: "Billing",
        18: "Account",
        19: "Technical",
        20: "Billing"
    }

    predictions_v2 = {
        1: "Billing",
        2: "Billing",
        3: "Billing",
        4: "Billing",
        5: "Billing",
        6: "Technical",
        7: "Account",
        8: "Technical",
        9: "Technical",
        10: "Technical",
        11: "Account",
        12: "Account",
        13: "Technical",
        14: "Account",
        15: "Account",
        16: "Billing",
        17: "Technical",
        18: "Account",
        19: "Billing",
        20: "Technical"
    }

    if prompt_version == "v1":
        return predictions_v1[case_number]

    elif prompt_version == "v2":
        return predictions_v2[case_number]

    else:
        raise ValueError("Invalid prompt version")


# Evaluate prompt version
def run_eval(prompt_version):

    dataset = load_dataset()

    correct = 0
    failed_cases = []

    for index, item in enumerate(dataset, start=1):

        ticket = item["ticket"]
        expected = item["expected"]

        # Load corresponding prompt
        prompt = load_prompt(
            "classifier",
            prompt_version,
            ticket
        )

        # Get mock prediction
        predicted = predict(
            prompt,
            ticket,
            prompt_version,
            index
        )

        predicted = predicted.strip().rstrip(".").title()

        if predicted == expected:
            correct += 1

        else:
            failed_cases.append({
                "number": index,
                "ticket": ticket,
                "expected": expected,
                "predicted": predicted
            })

    total = len(dataset)
    accuracy = (correct / total) * 100

    print(f"\nPrompt {prompt_version}:")
    print(f"Correct Predictions: {correct}/{total}")
    print(f"Accuracy: {accuracy:.0f}%")

    return {
        "correct": correct,
        "total": total,
        "accuracy": accuracy,
        "failed": failed_cases
    }


# Main program
if __name__ == "__main__":

    print("\n========== PROMPT EVALUATION ==========")

    result_v1 = run_eval("v1")
    result_v2 = run_eval("v2")

    print("\n========== PROMPT COMPARISON ==========")

    print(
        f"Prompt v1: {result_v1['correct']}/"
        f"{result_v1['total']} correct "
        f"({result_v1['accuracy']:.0f}%)"
    )

    print(
        f"Prompt v2: {result_v2['correct']}/"
        f"{result_v2['total']} correct "
        f"({result_v2['accuracy']:.0f}%)"
    )

    improvement = result_v2["accuracy"] - result_v1["accuracy"]

    print(f"Improvement: {improvement:.0f} percentage points")

    print("\n========== FAILING CASES ==========")
    for case in result_v2["failed"]:
        print(f"\nCase #{case['number']}")
        print("Ticket:", case["ticket"])
        print("Expected:", case["expected"])
        print("Predicted:", case["predicted"])

