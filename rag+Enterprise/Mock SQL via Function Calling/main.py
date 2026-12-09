
import re

from router import route_question
from rag_system import retrieve_policy
from sql_tools import (
    get_leave_balance,
    get_payslip,
    count_employees
)


def extract_employee_id(question):
    match = re.search(
        r"\b(?:employee|emp)\s*#?\s*(\d+)\b",
        question.lower()
    )

    if match:
        return int(match.group(1))

    return None


def extract_month(question):
    months = [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ]

    for month in months:
        if month.lower() in question.lower():
            return month

    # Our sample database contains November payslips.
    return "November"


def extract_department(question):
    departments = ["IT", "HR", "Finance"]

    for department in departments:
        if department.lower() in question.lower():
            return department

    return None


def get_sql_answer(question):
    question_lower = question.lower()
    emp_id = extract_employee_id(question)

    if "leave balance" in question_lower or "remaining leaves" in question_lower:
        if emp_id is None:
            return "Please provide an employee ID.", "leaves table"

        return get_leave_balance(emp_id), "leaves table"

    elif "payslip" in question_lower or "salary" in question_lower:
        if emp_id is None:
            return "Please provide an employee ID.", "payslips table"

        month = extract_month(question)
        return get_payslip(emp_id, month), "payslips table"

    elif "count employees" in question_lower or "how many employees" in question_lower:
        department = extract_department(question)

        if department is None:
            return "Please provide a department.", "employees table"

        return count_employees(department), "employees table"

    return "No matching SQL function found.", "SQL database"


def answer_question(question):

    route = route_question(question)

    print("\n" + "=" * 50)
    print("QUESTION:", question)
    print("ROUTE CHOSEN:", route)
    print("=" * 50)

    if route == "RAG":

        result = retrieve_policy(question)

        print("\nANSWER:")
        print(result["answer"])

        print("\nSOURCE USED:")
        print("RAG document:", result["source"])

    elif route == "SQL":

        answer, source = get_sql_answer(question)

        print("\nANSWER:")
        print(answer)

        print("\nSOURCE USED:")
        print("SQL database:", source)

    elif route == "BOTH":

        # Get policy information
        rag_result = retrieve_policy(question)

        # Get employee information
        sql_answer, sql_source = get_sql_answer(question)

        print("\nPOLICY ANSWER:")
        print(rag_result["answer"])

        print("\nEMPLOYEE DATA ANSWER:")
        print(sql_answer)

        print("\nSOURCES USED:")
        print("RAG document:", rag_result["source"])
        print("SQL database:", sql_source)

    else:
        print("\nSorry, I could not identify the correct route.")

    print("\n" + "=" * 50)


if __name__ == "__main__":

    print("\n========== HR QUESTION ANSWERING SYSTEM ==========")

    while True:
        question = input("\nAsk your HR question (or type exit): ")

        if question.lower() == "exit":
            print("\nThank you!")
            break

        answer_question(question)
