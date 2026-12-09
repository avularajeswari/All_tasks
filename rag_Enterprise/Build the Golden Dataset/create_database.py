
import sqlite3
import os

# Create database folder
os.makedirs("sql_data", exist_ok=True)

# Connect to database (creates employees.db automatically)
connection = sqlite3.connect("sql_data/employees.db")

cursor = connection.cursor()

# Create employees table
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY,
    name TEXT,
    department TEXT,
    salary INTEGER,
    city TEXT
)
""")

# Insert sample employee records
employees = [
    (1, "Ravi", "IT", 45000, "Hyderabad"),
    (2, "Priya", "HR", 40000, "Chennai"),
    (3, "Arun", "Finance", 50000, "Bangalore"),
    (4, "Sneha", "IT", 55000, "Hyderabad"),
    (5, "Kiran", "Sales", 35000, "Mumbai"),
    (6, "Divya", "HR", 42000, "Delhi"),
    (7, "Rahul", "Finance", 60000, "Hyderabad"),
    (8, "Anita", "Sales", 38000, "Chennai")
]

cursor.executemany("""
INSERT OR REPLACE INTO employees
(employee_id, name, department, salary, city)
VALUES (?, ?, ?, ?, ?)
""", employees)

connection.commit()

# Display records
cursor.execute("SELECT * FROM employees")

print("Employee Database Created Successfully!")
print("\nEmployee Records:")

for row in cursor.fetchall():
    print(row)

connection.close()
