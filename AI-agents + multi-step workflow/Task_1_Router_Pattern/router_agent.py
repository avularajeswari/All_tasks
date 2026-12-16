
import ollama
import json


# ==========================================
# 1. SPECIALIST AGENT TOOLS
# ==========================================

def search_web(query):
    """Research tool"""
    return f"Research tool: Searching information about {query}"


def write_content(request):
    """Writing tool"""
    return f"Writing tool: Creating content for '{request}'"


def get_open_tickets():
    """Data lookup tool"""
    return "Data tool: There are 12 open tickets."


def get_customer_count():
    return "Data tool: Total customers = 500."


def get_sales_count():
    return "Data tool: Monthly sales count = 250."


def ask_for_clarification(request):
    """Fallback tool"""
    return f"Please clarify your request: {request}"


# ==========================================
# 2. SPECIALIST AGENTS
# ==========================================

agents = {

    "research": {
        "system_prompt": """
        You are a Research Specialist Agent.

        Your responsibilities:
        - Research topics.
        - Find news.
        - Gather information.
        - Summarize research findings.

        Use the search_web tool for research tasks.
        """,

        "tool": search_web
    },

    "writing": {
        "system_prompt": """
        You are a Writing Specialist Agent.

        Your responsibilities:
        - Write emails.
        - Create reports.
        - Draft professional messages.
        - Create documents.

        Use the write_content tool.
        """,

        "tool": write_content
    },

    "data-lookup": {
        "system_prompt": """
        You are a Data Lookup Specialist Agent.

        Your responsibilities:
        - Retrieve business records.
        - Find customer counts.
        - Retrieve sales information.
        - Check open tickets.

        Use the appropriate data lookup tool.
        """,

        "tool": get_open_tickets
    }
}


# ==========================================
# 3. ROUTER SYSTEM PROMPT
# ==========================================

router_prompt = """
You are an intelligent AI Router.

Your job is to classify user requests into
exactly one of these four categories.

1. research:
   Finding news, researching topics,
   searching for information and gathering facts.

2. writing:
   Writing emails, creating reports,
   drafting messages and documents.

3. data-lookup:
   Retrieving database records, customer counts,
   sales numbers, tickets and statistics.

4. fallback:
   Requests that do not belong to the above
   categories or are too unclear.

IMPORTANT RULES:

- Identify the main intention of the request.
- Find news or information = research.
- Create or draft content = writing.
- Retrieve existing numbers or records = data-lookup.
- Unknown requests = fallback.
- Return ONLY valid JSON.

Example:

User: Find news about Acme
Output: {"category": "research"}

User: Write a follow-up email
Output: {"category": "writing"}

User: How many open tickets?
Output: {"category": "data-lookup"}

User: Tell me a joke
Output: {"category": "fallback"}
"""


# ==========================================
# 4. ROUTER FUNCTION USING OLLAMA
# ==========================================

def route_request(request):

    try:

        response = ollama.chat(

            model="llama3.2",

            format="json",

            messages=[
                {
                    "role": "system",
                    "content": router_prompt
                },
                {
                    "role": "user",
                    "content": request
                }
            ],

            options={
                "temperature": 0
            }
        )

        result = json.loads(
            response["message"]["content"]
        )

        category = result.get(
            "category", "fallback"
        )

        valid_categories = [
            "research",
            "writing",
            "data-lookup",
            "fallback"
        ]

        if category not in valid_categories:
            return "fallback"

        return category

    except Exception as e:

        print("Router error:", e)
        return "fallback"


# ==========================================
# 5. IMPROVE ROUTER PROMPT
# ==========================================

def improve_router_prompt():

    global router_prompt

    router_prompt += """

    ADDITIONAL CLASSIFICATION RULES:

    - Focus on the main action requested.
    - Research means discovering information.
    - Writing means generating new written content.
    - Data lookup means retrieving existing data.
    - If no category clearly matches, select fallback.
    - Do not guess when the request is unclear.
    """

    print("\nRouter prompt improved!")


# ==========================================
# 6. EXECUTE SPECIALIST AGENT
# ==========================================

def execute_agent(request):

    category = route_request(request)

    print("\nUser Request:", request)

    print("Chosen Agent:", category)

    if category == "fallback":

        result = ask_for_clarification(request)

        print("Fallback Result:", result)

        return

    agent = agents[category]

    print("\nAgent System Prompt:")
    print(agent["system_prompt"])

    # Execute the relevant specialist tool

    if category == "research":

        result = search_web(request)

    elif category == "writing":

        result = write_content(request)

    elif category == "data-lookup":

        if "ticket" in request.lower():
            result = get_open_tickets()

        elif "customer" in request.lower():
            result = get_customer_count()

        elif "sales" in request.lower():
            result = get_sales_count()

        else:
            result = agent["tool"]()

    print("\nAgent Result:", result)


# ==========================================
# 7. NINE TEST REQUESTS
# ==========================================

test_cases = [

    # Research requests
    ("Find news about Acme", "research"),

    ("Research the latest AI trends", "research"),

    ("Find information about Python", "research"),


    # Writing requests
    ("Write a follow-up email", "writing"),

    ("Create a project report", "writing"),

    ("Draft a professional message", "writing"),


    # Data lookup requests
    ("How many open tickets?", "data-lookup"),

    ("Get the total number of customers", "data-lookup"),

    ("Find the sales count for this month", "data-lookup")

]


# ==========================================
# 8. TEST ROUTING ACCURACY
# ==========================================

def run_tests():

    correct = 0

    print("\n========== ROUTER TEST RESULTS ==========")

    for request, expected in test_cases:

        predicted = route_request(request)

        if predicted == expected:

            correct += 1

        print(
            f"'{request}' -> {predicted} "
            f"(Expected: {expected})"
        )

    total = len(test_cases)

    accuracy = (correct / total) * 100

    print("\n=========================================")

    print(f"Correct predictions: {correct}/{total}")

    print(f"Routing accuracy: {accuracy:.2f}%")

    return accuracy


# ==========================================
# 9. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("AI ROUTER SYSTEM USING OLLAMA")

    print("Model: Llama 3.2")

    # First routing test

    accuracy = run_tests()

    # Improve prompt if accuracy is below 90%

    if accuracy < 90:

        improve_router_prompt()

        print("\nRunning tests again...")

        accuracy = run_tests()

    if accuracy >= 90:

        print("\nSUCCESS: Router accuracy is above 90%.")

    else:

        print("\nRouter needs further improvement.")

    # Test specialist agents

    print("\n========== SPECIALIST AGENT TESTS ==========")

    execute_agent("Find news about Acme")

    execute_agent("Write a follow-up email")

    execute_agent("How many open tickets?")

    # Test fallback

    print("\n========== FALLBACK AGENT TEST ==========")

    execute_agent("Tell me a joke")
