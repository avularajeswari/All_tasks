
import re

def route_question(question):
    question = question.lower()

    # Keywords related to company policies
    policy_keywords = [
        "policy", "policies", "rules", "allowed",
        "annual leave", "casual leave", "advance",
        "carry forward", "attendance",
        "working hours", "credited", "how many hours"
    ]

    # Keywords related to employee database information
    sql_keywords = [
        "leave balance", "remaining leaves",
        "used leaves", "payslip",
        "salary of", "salary for",
        "count employees", "how many employees"
    ]

    # Detect employee ID, such as employee 101 or emp 101
    has_employee_id = bool(
        re.search(r"\b(?:employee|emp)\s*#?\s*\d+\b", question)
    )

    is_policy = any(word in question for word in policy_keywords)

    is_sql = (
        has_employee_id
        or any(word in question for word in sql_keywords)
    )

    if is_policy and is_sql:
        return "BOTH"
    elif is_policy:
        return "RAG"
    elif is_sql:
        return "SQL"
    else:
        return "UNKNOWN"


if __name__ == "__main__":

    questions = [
        "How many annual leaves are allowed?",
        "When is employee salary credited?",
        "How many hours should employees work?",
        "What is employee 101's leave balance?",
        "What is employee 101's November payslip?",
        "How many employees are in IT?",
        "What is the leave policy and how many leaves does employee 101 have?",
        "What are the salary rules and what is employee 102's salary?"
    ]

    print("\n========== ROUTER TESTING ==========")

    for question in questions:
        route = route_question(question)

        print("\nQuestion:", question)
        print("Route chosen:", route)

    print("\n========== ROUTER TESTING COMPLETED ==========")
