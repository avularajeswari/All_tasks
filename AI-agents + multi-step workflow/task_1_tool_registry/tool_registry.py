
import ast
import operator


# =====================================
# 1. Define Tool Functions
# =====================================

def search_company(name):
    """Mock company search tool."""

    companies = {
        "Zoho": {
            "employees": 18000,
            "industry": "Technology"
        },
        "Google": {
            "employees": 180000,
            "industry": "Technology"
        }
    }

    company = companies.get(name)

    if company:
        return {
            "company": name,
            **company
        }

    return {
        "company": name,
        "status": "Company not found"
    }


def get_weather(city):
    """Mock weather tool."""

    return {
        "city": city,
        "temperature": "28°C",
        "condition": "Sunny"
    }


# =====================================
# 2. Safe Calculator
# =====================================

def calculate(expression):

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def evaluate(node):

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

            raise ValueError("Only numbers are allowed")

        elif isinstance(node, ast.BinOp):

            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Operator not allowed")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type is ast.Pow and abs(right) > 100:
                raise ValueError("Exponent too large")

            return allowed_operators[op_type](left, right)

        elif isinstance(node, ast.UnaryOp):

            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Operator not allowed")

            return allowed_operators[op_type](
                evaluate(node.operand)
            )

        raise ValueError("Invalid mathematical expression")

    try:
        tree = ast.parse(expression, mode="eval")
        return evaluate(tree.body)

    except Exception as e:
        return f"Calculation error: {e}"


# =====================================
# 3. Mock Email Tool
# =====================================

def send_email(to, body):

    return {
        "to": to,
        "body": body,
        "status": "Email sent successfully (mock)"
    }


# =====================================
# 4. Tool Registry
# =====================================

tool_registry = {

    "search_company": {
        "fn": search_company,
        "schema": {
            "name": "search_company",
            "description": "Search company information",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"}
                },
                "required": ["name"]
            }
        },
        "requires_approval": False
    },

    "get_weather": {
        "fn": get_weather,
        "schema": {
            "name": "get_weather",
            "description": "Get weather information",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        },
        "requires_approval": False
    },

    "calculate": {
        "fn": calculate,
        "schema": {
            "name": "calculate",
            "description": "Perform mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            }
        },
        "requires_approval": False
    },

    "send_email": {
        "fn": send_email,
        "schema": {
            "name": "send_email",
            "description": "Send an email",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "body"]
            }
        },
        "requires_approval": True
    }
}


# =====================================
# 5. Get Tool Schemas
# =====================================

def get_tool_schemas():

    return [
        tool["schema"]
        for tool in tool_registry.values()
    ]


# =====================================
# 6. Execute Tool
# =====================================

def execute_tool(name, args, approved=False):

    if name not in tool_registry:
        return f"Error: unknown tool '{name}'"

    if not isinstance(args, dict):
        return "Error: arguments must be a dictionary"

    tool = tool_registry[name]

    required_args = tool["schema"]["parameters"]["required"]

    missing_args = [
        arg for arg in required_args
        if arg not in args
    ]

    if missing_args:
        return f"Error: missing required arguments: {missing_args}"

    allowed_args = tool["schema"]["parameters"]["properties"]

    extra_args = [
        arg for arg in args
        if arg not in allowed_args
    ]

    if extra_args:
        return f"Error: unexpected arguments: {extra_args}"

    if tool["requires_approval"] and not approved:
        return "Approval required before executing this tool"

    try:
        return tool["fn"](**args)

    except Exception as e:
        return f"Error executing tool: {e}"


# =====================================
# 7. Test Task 1
# =====================================

if __name__ == "__main__":

    print("Registered tools:")

    for name, tool in tool_registry.items():

        approval = (
            " (approval required)"
            if tool["requires_approval"]
            else ""
        )

        print(f"- {name}{approval}")

    print("\nTool Schemas:")
    print(get_tool_schemas())

    print("\nCompany Search:")
    print(execute_tool("search_company", {"name": "Google"}))

    print("\nWeather:")
    print(execute_tool("get_weather", {"city": "Hyderabad"}))

    print("\nCalculator:")
    print(execute_tool("calculate", {"expression": "10 + 20 * 5"}))

    print("\nEmail:")
    print(execute_tool(
        "send_email",
        {"to": "test@example.com", "body": "Hello"},
    ))

    print("\nUnknown Tool:")
    print(execute_tool("delete_all", {}))

    print("\nMissing Arguments:")
    print(execute_tool("get_weather", {}))
