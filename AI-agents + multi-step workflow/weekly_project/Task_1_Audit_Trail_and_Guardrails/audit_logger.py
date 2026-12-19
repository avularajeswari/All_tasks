
import json
from datetime import datetime, timezone

def log_event(run_id, step, thought, action,
              action_input, observation, tokens=0):

    event = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "observation": observation,
        "tokens": tokens
    }

    with open("audit.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    print("Audit event recorded:", step)