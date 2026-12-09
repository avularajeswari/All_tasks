
SQL_TEMPLATES = {

    "orders_by_customer": {
        "sql": """
            SELECT order_id, customer_id, order_date, total
            FROM orders
            WHERE customer_id = :customer_id
            ORDER BY order_date DESC
        """,
        "params": {
            "customer_id": int
        }
    },

    "leave_balance": {
        "sql": """
            SELECT employee_id, leave_balance
            FROM employees
            WHERE employee_id = :employee_id
        """,
        "params": {
            "employee_id": int
        }
    },

    "open_tickets": {
        "sql": """
            SELECT ticket_id, title, status
            FROM tickets
            WHERE status = :status
        """,
        "params": {
            "status": str
        }
    }
}


def validate_parameters(template_name, params):

    # Check whether the SQL template exists
    if template_name not in SQL_TEMPLATES:
        raise ValueError("Invalid SQL template")

    template = SQL_TEMPLATES[template_name]

    expected_params = template["params"]

    # Reject missing or unexpected parameters
    if set(params.keys()) != set(expected_params.keys()):
        raise ValueError("Invalid parameter names")

    # Check parameter types
    for key, expected_type in expected_params.items():

        if type(params[key]) is not expected_type:
            raise ValueError(
                f"Invalid type for parameter: {key}"
            )

        # Validate string parameters
        if expected_type is str:

            value = params[key]

            if not value.strip() or len(value) > 50:
                raise ValueError(
                    f"Invalid value for parameter: {key}"
                )

    # Allow only predefined ticket statuses
    if template_name == "open_tickets":

        allowed_statuses = ["open", "closed", "pending"]

        if params["status"] not in allowed_statuses:
            raise ValueError("Invalid ticket status")

    return True
