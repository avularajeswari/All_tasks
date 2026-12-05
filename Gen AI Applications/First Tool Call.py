
import json


# STEP 1: Create customer dictionary

customers = {
    1: {
        "id": 1,
        "name": "Rahul",
        "plan": "Basic",
        "city": "Hyderabad"
    },

    2: {
        "id": 2,
        "name": "Priya",
        "plan": "Premium",
        "city": "Chennai"
    },

    3: {
        "id": 3,
        "name": "Arun",
        "plan": "Standard",
        "city": "Bangalore"
    }
}


# STEP 2: Create get_customer function

def get_customer(customer_id):

    return customers.get(
        customer_id,
        {"error": "Customer not found"}
    )


# STEP 3: Define tool JSON schema

tool_schema = {
    "type": "function",
    "function": {
        "name": "get_customer",
        "description": "Get customer details using customer ID",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "Customer ID"
                }
            },
            "required": ["customer_id"]
        }
    }
}


# STEP 4: User message

user_message = "Tell me the plan of customer 2"

print("User:", user_message)


# STEP 5: Simulate model tool-call response
# The model chooses the function and arguments.

model_response = {
    "tool_calls": [
        {
            "function": {
                "name": "get_customer",
                "arguments": {
                    "customer_id": 2
                }
            }
        }
    ]
}


# STEP 6: Detect and execute tool call

for tool_call in model_response["tool_calls"]:

    tool_name = tool_call["function"]["name"]

    arguments = tool_call["function"]["arguments"]

    print(
        f"\nTool called: {tool_name}"
        f"({json.dumps(arguments)})"
    )

    if tool_name == "get_customer":

        tool_result = get_customer(
            arguments["customer_id"]
        )

    else:
        tool_result = {"error": "Unknown tool"}


# STEP 7: Send tool result back
# Simulate the final model response using the tool result.

if "error" not in tool_result:

    final_answer = (
        f"Customer {tool_result['id']} "
        f"({tool_result['name']}) is on the "
        f"{tool_result['plan']} plan."
    )

else:
    final_answer = tool_result["error"]


# STEP 8: Print final answer

print("\nFinal:", final_answer)
