
import sqlite3

# Database name
DB_NAME = "hr_database.db"


# =====================================
# FUNCTION 1: GET LEAVE BALANCE
# =====================================

def get_leave_balance(emp_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT total_leaves, used_leaves
        FROM leaves
        WHERE emp_id = ?
    """, (emp_id,))

    result = cursor.fetchone()

    conn.close()

    if result is None:
        return "Employee leave record not found"

    total_leaves, used_leaves = result

    remaining_leaves = total_leaves - used_leaves

    return {
        "employee_id": emp_id,
        "total_leaves": total_leaves,
        "used_leaves": used_leaves,
        "remaining_leaves": remaining_leaves
    }


# =====================================
# FUNCTION 2: GET EMPLOYEE PAYSLIP
# =====================================

def get_payslip(emp_id, month):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT month, salary
        FROM payslips
        WHERE emp_id = ? AND LOWER(month) = LOWER(?)
    """, (emp_id, month))

    result = cursor.fetchone()

    conn.close()

    if result is None:
        return "Payslip not found"

    payslip_month, salary = result

    return {
        "employee_id": emp_id,
        "month": payslip_month,
        "salary": salary
    }


# =====================================
# FUNCTION 3: COUNT EMPLOYEES
# =====================================

def count_employees(department):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM employees
        WHERE LOWER(department) = LOWER(?)
    """, (department,))

    result = cursor.fetchone()

    conn.close()

    return {
        "department": department,
        "employee_count": result[0]
    }


# =====================================
# TEST ALL THREE SQL FUNCTIONS
# =====================================

if __name__ == "__main__":

    print("\n========== SQL TOOL TESTING ==========")

    # Test 1: Leave balance
    print("\n1. GET LEAVE BALANCE")
    print(get_leave_balance(101))

    # Test 2: Employee payslip
    print("\n2. GET PAYSLIP")
    print(get_payslip(101, "November"))

    # Test 3: Employee count
    print("\n3. COUNT EMPLOYEES")
    print(count_employees("IT"))

    print("\n========== TESTING COMPLETED ==========")
