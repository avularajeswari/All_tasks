
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(
    BASE_DIR,
    "data",
    "employees.db"
)


def test_read_only_database():

    conn = sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True
    )

    cursor = conn.cursor()

    try:
        cursor.execute("DROP TABLE leave_balance")

        print("FAILED: DROP TABLE executed!")

    except sqlite3.OperationalError as e:

        print("PASSED: DROP TABLE blocked!")
        print("Reason:", e)

    finally:
        conn.close()


def test_leave_table_exists():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        AND name='leave_balance'
    """)

    result = cursor.fetchone()

    conn.close()

    if result:
        print("PASSED: leave_balance table still exists!")
    else:
        print("FAILED: leave_balance table missing!")


if __name__ == "__main__":

    test_read_only_database()

    test_leave_table_exists()
