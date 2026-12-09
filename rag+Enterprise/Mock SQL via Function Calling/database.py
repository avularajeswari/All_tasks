
import sqlite3

# Connect to database
conn = sqlite3.connect("hr_database.db")
cursor = conn.cursor()

# --------------------------------
# 1. CREATE EMPLOYEES TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    emp_id INTEGER PRIMARY KEY,
    name TEXT,
    department TEXT
)
""")

# Insert employee records
cursor.executemany("""
INSERT OR IGNORE INTO employees (emp_id, name, department)
VALUES (?, ?, ?)
""", [
    (101, "Ravi", "IT"),
    (102, "Priya", "HR"),
    (103, "Kumar", "Finance")
])


# --------------------------------
# 2. CREATE LEAVES TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS leaves (
    leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id INTEGER,
    total_leaves INTEGER,
    used_leaves INTEGER,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
)
""")

# Insert leave records
cursor.executemany("""
INSERT INTO leaves (emp_id, total_leaves, used_leaves)
SELECT ?, ?, ?
WHERE NOT EXISTS (
    SELECT 1 FROM leaves WHERE emp_id = ?
)
""", [
    (101, 20, 5, 101),
    (102, 20, 8, 102),
    (103, 20, 10, 103)
])


# --------------------------------
# 3. CREATE PAYSLIPS TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS payslips (
    payslip_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id INTEGER,
    month TEXT,
    salary REAL,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
)
""")

# Insert payslip records
cursor.executemany("""
INSERT INTO payslips (emp_id, month, salary)
SELECT ?, ?, ?
WHERE NOT EXISTS (
    SELECT 1 FROM payslips
    WHERE emp_id = ? AND month = ?
)
""", [
    (101, "November", 50000, 101, "November"),
    (102, "November", 45000, 102, "November"),
    (103, "November", 60000, 103, "November")
])


# Save database changes
conn.commit()


# --------------------------------
# 4. DISPLAY ALL TABLES
# --------------------------------

print("\nEMPLOYEES TABLE")
cursor.execute("SELECT * FROM employees")
for row in cursor.fetchall():
    print(row)

print("\nLEAVES TABLE")
cursor.execute("SELECT * FROM leaves")
for row in cursor.fetchall():
    print(row)

print("\nPAYSLIPS TABLE")
cursor.execute("SELECT * FROM payslips")
for row in cursor.fetchall():
    print(row)


# Close connection
conn.close()

print("\nDatabase created and sample data inserted successfully!")
