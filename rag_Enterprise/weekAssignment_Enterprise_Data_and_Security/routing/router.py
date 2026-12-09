
import re

from rag.retriever import retrieve_documents
from tools.sql_tools import get_leave_balance, count_employees


def route_question(question):

    question_lower = question.lower()

    policy_keywords = [
        "policy",
        "leave policy",
        "salary revision",
        "annual leave",
        "rules",
        "guidelines"
    ]

    data_keywords = [
        "leave balance",
        "remaining leaves",
        "employee count",
        "number of employees",
        "department",
        "how many employees"
    ]

    has_policy = any(
        keyword in question_lower
        for keyword in policy_keywords
    )

    has_data = any(
        keyword in question_lower
        for keyword in data_keywords
    )

    if has_policy and has_data:
        return "BOTH"

    elif has_policy:
        return "RAG"

    elif has_data:
        return "SQL"

    return "UNKNOWN"


# Execute SQL operation
def execute_sql(question):

    question_lower = question.lower()

    # Extract employee ID
    emp_match = re.search(
        r"employee\s+(\d+)",
        question_lower
    )

    if "leave balance" in question_lower or "remaining leaves" in question_lower:

        if not emp_match:
            return "Please provide an employee ID."

        emp_id = int(emp_match.group(1))

        return get_leave_balance(emp_id)

    # Extract department
    dept_match = re.search(
        r"in\s+([a-zA-Z]+)(?:\s+department)?",
        question,
        re.IGNORECASE
    )

    if "employee count" in question_lower or "how many employees" in question_lower or "number of employees" in question_lower:

        if not dept_match:
            return "Please provide a department name."

        department = dept_match.group(1)

        return count_employees(department)

    return "SQL operation not identified."


# Execute RAG operation
def execute_rag(question, role):

    results = retrieve_documents(question, role)

    if not results:
        return "I don't know."

    response = ""

    for result in results:

        response += (
            "\nAnswer: " + result["content"] +
            "\nSource: " + result["source"] + "\n"
        )

    return response


# Main question handler
def handle_question(question, role):

    route = route_question(question)

    print("\nSelected Route:", route)

    if route == "RAG":

        return execute_rag(question, role)

    elif route == "SQL":

        return execute_sql(question)

    elif route == "BOTH":

        rag_answer = execute_rag(question, role)
        sql_answer = execute_sql(question)

        return (
            "\nRAG RESULT:\n" + rag_answer +
            "\nSQL RESULT:\n" + sql_answer
        )

    return "I don't know."


if __name__ == "__main__":

    test_questions = [
        "What is the employee leave policy?",
        "What is the leave balance of employee 101?",
        "What is the leave policy and leave balance of employee 101?",
        "What is the salary revision policy?",
        "How many employees are in IT department?",
        "What are the rules for annual leave?"
    ]

    for question in test_questions:
        print("\n========================")
        print("Question:", question)

        answer = handle_question(question, "employee")

        print(answer)