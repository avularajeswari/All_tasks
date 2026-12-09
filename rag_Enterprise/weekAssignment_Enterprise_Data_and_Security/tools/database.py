
import sqlite3
import os

# Database location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "employees.db")


def create_database():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            salary REAL
        )
    """)

    # Create leave balance table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leave_balance (
            emp_id INTEGER PRIMARY KEY,
            leave_days INTEGER NOT NULL,
            FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        )
    """)

    # Insert sample employees
    cursor.executemany("""
        INSERT OR IGNORE INTO employees
        (emp_id, name, department, salary)
        VALUES (?, ?, ?, ?)
    """, [
        (101, "Ravi", "IT", 50000),
        (102, "Priya", "HR", 60000),
        (103, "Arun", "IT", 55000),
        (104, "Sneha", "Finance", 65000),
        (105, "Kiran", "HR", 58000)
    ])

    # Insert leave balances
    cursor.executemany("""
        INSERT OR IGNORE INTO leave_balance
        (emp_id, leave_days)
        VALUES (?, ?)
    """, [
        (101, 12),
        (102, 15),
        (103, 10),
        (104, 18),
        (105, 14)
    ])

    conn.commit()
    conn.close()

    print("Database created successfully!")


if __name__ == "__main__":
    create_database()
