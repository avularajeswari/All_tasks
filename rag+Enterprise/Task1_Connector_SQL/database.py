
import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from sql.templates import SQL_TEMPLATES
from security import validate_sql_request


# =====================================
# 1. READ DATABASE PASSWORD
# =====================================

DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise RuntimeError(
        "DB_PASSWORD is missing. "
        "Set the password in PowerShell before running this file."
    )

print("Password loaded:", DB_PASSWORD is not None)
print("Password length:", len(DB_PASSWORD))


# =====================================
# 2. DATABASE CONNECTION
# =====================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username="connector_reader",
    password=DB_PASSWORD,
    host="127.0.0.1",
    port=5432,
    database="connector_demo"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# =====================================
# 3. TEST DATABASE CONNECTION
# =====================================

def test_connection():

    with engine.connect() as connection:

        current_user = connection.execute(
            text("SELECT current_user")
        ).scalar()

        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar()

        print("\n========== DATABASE CONNECTION ==========")
        print("Database connected successfully!")
        print("Connected user:", current_user)
        print("Database:", database_name)

        if current_user != "connector_reader":
            raise RuntimeError(
                "Security Error: Not connected with read-only user!"
            )


# =====================================
# 4. EXECUTE SAFE SQL TEMPLATES
# =====================================

def execute_template(template_name, params):

    # Only allow predefined templates
    if template_name not in SQL_TEMPLATES:
        raise ValueError("Invalid SQL template name!")

    # Validate parameter types
    validate_sql_request(template_name, params)

    # Get predefined SQL
    query = SQL_TEMPLATES[template_name]["sql"]

    # Execute parameterized SQL
    with engine.connect() as connection:

        result = connection.execute(
            text(query),
            params
        )

        return result.fetchall()


# =====================================
# 5. MAIN PROGRAM
# =====================================

if __name__ == "__main__":

    try:

        # Test connection
        test_connection()

        # Customer Orders
        print("\n========== CUSTOMER ORDERS ==========")

        orders = execute_template(
            "orders_by_customer",
            {"customer_id": 101}
        )

        for order in orders:
            print(order)

        # Employee Leave Balance
        print("\n========== EMPLOYEE LEAVE BALANCE ==========")

        leave = execute_template(
            "leave_balance",
            {"employee_id": 1}
        )

        for row in leave:
            print(row)

        # Open Support Tickets
        print("\n========== OPEN SUPPORT TICKETS ==========")

        tickets = execute_template(
            "open_tickets",
            {"status": "open"}
        )

        for ticket in tickets:
            print(ticket)

    except ValueError as error:

        print("\nValidation Error:", error)

    except Exception as error:

        print("\nDatabase Error:", error)

    finally:

        engine.dispose()

        print("\nDatabase connection closed.")
