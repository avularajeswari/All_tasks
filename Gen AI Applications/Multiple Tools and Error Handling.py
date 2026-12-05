
import json


# STEP 1: Customer database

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
    }
}


# STEP 2: Order database

orders = {
    1042: {
        "order_id": 1042,
        "status": "Shipped",
        "delivery": "Expected tomorrow"
    },
    1043: {
        "order_id": 1043,
        "status": "Processing",
        "delivery": "Expected in 3 days"
    }
}


# STEP 3: Create customer tool

def get_customer(customer_id):
    customer = customers.get(customer_id)

    if customer is None:
        return {
            "success": False,
            "error": f"Customer {customer_id} not found"
        }

    return {
        "success": True,
        "customer": customer
    }


# STEP 4: Create order status tool

def get_order_status(order_id):
    order = orders.get(order_id)

    if order is None:
        return {
            "success": False,
            "error": f"Order {order_id} not found"
        }

    return {
        "success": True,
        "order": order
    }


# STEP 5: Create discount calculation tool

def calculate_discount(amount, percent):

    if amount < 0 or not 0 <= percent <= 100:
        return {
            "success": False,
            "error": "Invalid amount or discount percentage"
        }

    discount = amount * percent / 100
    final_amount = amount - discount

    return {
        "success": True,
        "original_amount": amount,
        "discount_percent": percent,
        "discount_amount": round(discount, 2),
        "final_amount": round(final_amount, 2)
    }


# STEP 6: Define available tools

tools = {
    "get_customer": get_customer,
    "get_order_status": get_order_status,
    "calculate_discount": calculate_discount
}


# STEP 7: Define tool JSON schemas

tool_schemas = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get order status using order ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "integer"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": "Calculate discount and final price",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "percent": {"type": "number"}
                },
                "required": ["amount", "percent"]
            }
        }
    }
]


# STEP 8: User message

user_message = (
    "What is the status of order 1042 "
    "and what is 15% off on 8000?"
)

print("User:", user_message)


# STEP 9: Simulate multiple model tool calls

model_tool_calls = [
    {
        "name": "get_order_status",
        "arguments": {
            "order_id": 1042
        }
    },
    {
        "name": "calculate_discount",
        "arguments": {
            "amount": 8000,
            "percent": 15
        }
    }
]


# STEP 10: Execute all tool calls

tool_results = []

for call in model_tool_calls:

    tool_name = call["name"]
    arguments = call["arguments"]

    print(
        "\nTool called:",
        tool_name,
        json.dumps(arguments)
    )

    if tool_name in tools:

        result = tools[tool_name](**arguments)

    else:

        result = {
            "success": False,
            "error": f"Unknown tool: {tool_name}"
        }

    print("Tool result:", json.dumps(result))

    tool_results.append({
        "tool": tool_name,
        "result": result
    })


# STEP 11: Simulate an invented tool name

unknown_call = {
    "name": "get_payment_details",
    "arguments": {
        "order_id": 1042
    }
}

print("\nTesting unknown tool:")

tool_name = unknown_call["name"]

if tool_name in tools:
    unknown_result = tools[tool_name](
        **unknown_call["arguments"]
    )
else:
    unknown_result = {
        "success": False,
        "error": f"Unknown tool: {tool_name}"
    }

print("Tool result:", json.dumps(unknown_result))


# STEP 12: Final natural language summary

order_result = tool_results[0]["result"]
discount_result = tool_results[1]["result"]

if order_result["success"] and discount_result["success"]:

    print("\nFinal Answer:")

    print(
        f"Order 1042 is {order_result['order']['status']}. "
        f"{order_result['order']['delivery']}. "
        f"15% off on Rs. {discount_result['original_amount']} "
        f"is Rs. {discount_result['discount_amount']}. "
        f"Final amount is Rs. {discount_result['final_amount']}."
    )

print("\nAll tool calls completed!")
