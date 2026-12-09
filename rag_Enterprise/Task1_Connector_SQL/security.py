from sql.templates import (
    SQL_TEMPLATES,
    validate_parameters
)


def validate_sql_request(template_name, params):

    if template_name not in SQL_TEMPLATES:
        raise ValueError("Unsafe SQL request rejected")

    validate_parameters(template_name, params)

    return True