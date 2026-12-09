
from sql.templates import validate_parameters
from security import validate_sql_request


# TEST 1: Valid customer ID
try:
    validate_parameters(
        "orders_by_customer",
        {"customer_id": 101}
    )

    print("Test 1 PASSED: Valid parameter accepted")

except ValueError as error:
    print("Test 1 FAILED:", error)


# TEST 2: Wrong parameter type
try:
    validate_parameters(
        "orders_by_customer",
        {"customer_id": "DROP TABLE orders"}
    )

    print("Test 2 FAILED: Invalid parameter accepted")

except ValueError:
    print("Test 2 PASSED: Invalid parameter rejected")


# TEST 3: Unknown SQL template
try:
    validate_sql_request(
        "DROP TABLE orders",
        {}
    )

    print("Test 3 FAILED: Dangerous template accepted")

except ValueError:
    print("Test 3 PASSED: Dangerous template rejected")


# TEST 4: Unexpected parameter
try:
    validate_parameters(
        "orders_by_customer",
        {
            "customer_id": 101,
            "extra": "malicious input"
        }
    )

    print("Test 4 FAILED: Extra parameter accepted")

except ValueError:
    print("Test 4 PASSED: Extra parameter rejected")


# TEST 5: SQL injection through string parameter
try:
    validate_sql_request(
        "open_tickets",
        {"status": "'; DROP TABLE orders; --"}
    )

    print("Test 5 FAILED: Invalid input accepted")

except ValueError:
    print("Test 5 PASSED: Invalid input rejected")
