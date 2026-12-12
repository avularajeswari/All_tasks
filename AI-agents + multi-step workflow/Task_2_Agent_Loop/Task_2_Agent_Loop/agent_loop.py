
from Task_1_Tool_Registry.tool_registry import execute_tool

MAX_ITERATIONS = 8


# =====================================
# 1. Mock LLM
# =====================================

def llm(messages):

    task = messages[0]["content"]

    observations = [
        msg for msg in messages
        if msg["role"] == "observation"
    ]

    # Zoho task
    if "Zoho" in task:

        if len(observations) == 0:

            return {
                "type": "action",
                "thought": "I need to find Zoho's employee count.",
                "tool": "search_company",
                "args": {
                    "name": "Zoho"
                }
            }

        if len(observations) == 1:

            result = observations[-1]["content"]

            if not isinstance(result, dict) or "employees" not in result:

                return {
                    "type": "final",
                    "thought": "Company information is unavailable.",
                    "answer": "Could not find Zoho's employee count."
                }

            employees = result["employees"]

            return {
                "type": "action",
                "thought": "I found the employee count. Now I will calculate 15%.",
                "tool": "calculate",
                "args": {
                    "expression": f"{employees}*0.15"
                }
            }

        result = observations[-1]["content"]

        return {
            "type": "final",
            "thought": "The calculation is complete.",
            "answer": f"15% of Zoho's employees is {result}."
        }

    # Unknown company task
    return {
        "type": "action",
        "thought": "I need more information to complete this task.",
        "tool": "search_company",
        "args": {
            "name": "Unknown Company"
        }
    }


# =====================================
# 2. Agent Loop
# =====================================

def run_agent(task):

    messages = [
        {
            "role": "user",
            "content": task
        }
    ]

    iterations = 0

    print("\nUser Task:", task)

    while iterations < MAX_ITERATIONS:

        iterations += 1

        print(f"\nStep {iterations}:")

        # Get LLM response
        response = llm(messages)

        print("Thought:", response["thought"])

        # Check final answer
        if response["type"] == "final":

            print("Final answer:", response["answer"])

            return response["answer"]

        # Validate action response
        if response["type"] != "action":

            print("Observation: Invalid response")
            print("Agent stopped safely.")

            return None

        tool_name = response["tool"]
        args = response["args"]

        action_args = ", ".join(
            repr(value) for value in args.values()
        )

        print(f"Action: {tool_name}({action_args})")

        # Execute tool
        result = execute_tool(tool_name, args)

        print("Observation:", result)

        # Append observation
        messages.append({
            "role": "observation",
            "content": result
        })

        # Check terminal signal
        if isinstance(result, dict) and result.get("terminal") is True:

            print("Terminal signal received.")
            print("Agent stopped safely.")

            return result.get("result")

        # Save assistant response
        messages.append({
            "role": "assistant",
            "content": response
        })

    # Maximum iteration stopping condition
    print("\nMaximum iterations reached.")
    print("Agent stopped safely.")

    return None


# =====================================
# 3. Test Cases
# =====================================

if __name__ == "__main__":

    # Test 1: Complete task
    run_agent(
        "Find the size of company Zoho (mock) "
        "and calculate 15% of its employee count"
    )

    print("\n" + "=" * 60)

    # Test 2: Unfinished task
    run_agent(
        "Find information about an unknown company "
        "and complete the task"
    )
