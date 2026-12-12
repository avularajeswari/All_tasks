
import json
import uuid
import re
from datetime import datetime, timezone
from pathlib import Path


# =========================================
# 1. AUDIT LOG CONFIGURATION
# =========================================

LOG_FILE = Path(__file__).parent / "audit.jsonl"


# =========================================
# 2. SENSITIVE DATA MASKING
# =========================================

def mask_sensitive(value):
    """
    Mask API keys and email addresses
    before storing data in the audit log.
    """

    if isinstance(value, dict):
        return {
            key: mask_sensitive(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            mask_sensitive(item)
            for item in value
        ]

    if isinstance(value, str):

        # Mask email addresses
        value = re.sub(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
            '[EMAIL_MASKED]',
            value
        )

        # Mask common API key formats
        value = re.sub(
            r'(?i)\b(sk-[A-Za-z0-9_-]{8,})\b',
            '[API_KEY_MASKED]',
            value
        )

        # Mask values assigned to API key fields
        value = re.sub(
            r'(?i)(api[_-]?key\s*[:=]\s*)[^\s,;]+',
            r'\1[API_KEY_MASKED]',
            value
        )

        return value

    return value


# =========================================
# 3. LOG EVERY AGENT STEP
# =========================================

def log_step(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens
):
    """
    Store one agent step in JSONL format.
    """

    record = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "observation": observation,
        "tokens": tokens
    }

    # Mask sensitive information before saving
    safe_record = mask_sensitive(record)

    # Append one JSON object per line
    with open(LOG_FILE, "a", encoding="utf-8") as file:

        file.write(
            json.dumps(safe_record, ensure_ascii=False) + "\n"
        )

    print(f"Audit log saved: {run_id}, Step {step}")


# =========================================
# 4. RETRIEVE COMPLETE RUN HISTORY
# =========================================

def get_run(run_id):
    """
    Print all steps belonging to a run,
    in chronological step order.
    """

    print("\n" + "=" * 60)
    print(f"AUDIT TRAIL FOR RUN: {run_id}")
    print("=" * 60)

    records = []

    if not LOG_FILE.exists():
        print("No audit log file found.")
        return []

    with open(LOG_FILE, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            if record["run_id"] == run_id:
                records.append(record)

    records.sort(key=lambda item: item["step"])

    if not records:
        print("No records found for this run.")
        return []

    for record in records:

        print("\nStep:", record["step"])
        print("Timestamp:", record["timestamp"])
        print("Thought:", record["thought"])
        print("Action:", record["action"])
        print("Action Input:", record["action_input"])
        print("Observation:", record["observation"])
        print("Tokens:", record["tokens"])
        print("-" * 60)

    print(f"\nTotal steps: {len(records)}")

    return records


# =========================================
# 5. MOCK AGENT TASKS
# =========================================

def run_agent_task(task_name, steps):

    run_id = str(uuid.uuid4())

    print("\nStarting task:", task_name)
    print("Run ID:", run_id)

    for step_number, step_data in enumerate(steps, start=1):

        # Mock token usage for demonstration
        tokens = (
            len(str(step_data["thought"]))
            + len(str(step_data["action_input"]))
            + len(str(step_data["observation"]))
        ) // 4

        log_step(
            run_id=run_id,
            step=step_number,
            thought=step_data["thought"],
            action=step_data["action"],
            action_input=step_data["action_input"],
            observation=step_data["observation"],
            tokens=tokens
        )

    return run_id


# =========================================
# 6. RUN THREE AGENT TASKS
# =========================================

def main():

    # Clear previous test log so this run
    # creates a clean submission example.
    if LOG_FILE.exists():
        LOG_FILE.unlink()

    # TASK 1: Company information
    task_1_steps = [
        {
            "thought": "Need company employee information",
            "action": "search_company",
            "action_input": {"name": "Zoho"},
            "observation": {
                "company": "Zoho",
                "employees": 18000
            }
        },
        {
            "thought": "Company information received",
            "action": "calculate",
            "action_input": {"expression": "18000 * 0.15"},
            "observation": {"result": 2700}
        }
    ]

    # TASK 2: Weather information
    task_2_steps = [
        {
            "thought": "Need weather information",
            "action": "get_weather",
            "action_input": {"city": "Hyderabad"},
            "observation": {
                "city": "Hyderabad",
                "temperature": "28 C",
                "condition": "Sunny"
            }
        }
    ]

    # TASK 3: Email operation with sensitive data
    task_3_steps = [
        {
            "thought": "Prepare a notification email",
            "action": "send_email",
            "action_input": {
                "to": "customer@example.com",
                "subject": "Task completed",
                "api_key": "sk-test123456789abcdef"
            },
            "observation": {
                "status": "Email prepared",
                "recipient": "customer@example.com"
            }
        }
    ]

    # Execute all three mock tasks
    run_1 = run_agent_task(
        "Zoho employee calculation",
        task_1_steps
    )

    run_2 = run_agent_task(
        "Weather information",
        task_2_steps
    )

    run_3 = run_agent_task(
        "Email notification",
        task_3_steps
    )

    # =====================================
    # 7. PRINT AUDIT TRAILS
    # =====================================

    print("\n\n========== ALL AUDIT TRAILS ==========")

    get_run(run_1)
    get_run(run_2)
    get_run(run_3)

    # =====================================
    # 8. VERIFY ALL RECORDS
    # =====================================

    with open(LOG_FILE, "r", encoding="utf-8") as file:
        all_records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    print("\n========== AUDIT VERIFICATION ==========")

    print("Total agent runs:", 3)
    print("Total logged steps:", len(all_records))
    print("JSONL file:", LOG_FILE)

    # Verify sensitive data is masked
    log_content = LOG_FILE.read_text(encoding="utf-8")

    print(
        "Email masking:",
        "[EMAIL_MASKED]" in log_content
    )

    print(
        "API key masking:",
        "[API_KEY_MASKED]" in log_content
    )

    print("\nAudit logging completed successfully!")


# =========================================
# 9. PROGRAM ENTRY POINT
# =========================================

if __name__ == "__main__":
    main()
