
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "employees.db")


# Tool 1: Get employee leave balance
def get_leave_balance(emp_id):

    conn = sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True
    )

    cursor = conn.cursor()

    query = """
        SELECT leave_days
        FROM leave_balance
        WHERE emp_id = ?
    """

    cursor.execute(query, (emp_id,))

    result = cursor.fetchone()

    conn.close()

    if result:
        return f"Employee {emp_id} has {result[0]} leave days remaining."

    return "Employee not found."


# Tool 2: Count employees by department
def count_employees(department):

    conn = sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True
    )

    cursor = conn.cursor()

    query = """
        SELECT COUNT(*)
        FROM employees
        WHERE department = ?
    """

    cursor.execute(query, (department,))

    result = cursor.fetchone()

    conn.close()

    return f"Number of employees in {department}: {result[0]}"


if __name__ == "__main__":

    print("Testing SQL Tools")

    print(get_leave_balance(101))

    print(count_employees("IT"))
