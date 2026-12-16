
from tools.mock_web_search import search_company


# Tool registry
TOOL_REGISTRY = {
    "search_company": {
        "function": search_company,
        "description": "Search company news, products and pain points",
        "risk_level": "READ"
    }
}


def get_tool(name):

    tool = TOOL_REGISTRY.get(name)

    if tool is None:
        raise ValueError(f"Tool not found: {name}")

    return tool


# Test tool registration
if __name__ == "__main__":

    tool = get_tool("search_company")

    print("Registered Tool:")
    print("Name: search_company")
    print("Risk Level:", tool["risk_level"])

    result = tool["function"]("Acme")

    print("\nSearch Result:")
    print(result)
