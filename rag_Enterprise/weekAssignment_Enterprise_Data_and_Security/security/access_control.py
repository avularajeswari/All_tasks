
# Role-Based Access Control (RBAC)

DOCUMENT_PERMISSIONS = {
    "employee_policy.txt": ["employee", "hr"],
    "hr_salary_policy.txt": ["hr"]
}


def can_access_document(role, document_name):

    allowed_roles = DOCUMENT_PERMISSIONS.get(document_name, [])

    return role.lower() in allowed_roles


def filter_chunks(role, chunks):
    """
    Return only chunks the user's role can access.
    """

    allowed_chunks = []

    for chunk in chunks:

        document_name = chunk["source"]

        if can_access_document(role, document_name):
            allowed_chunks.append(chunk)

    return allowed_chunks


if __name__ == "__main__":

    print("Employee access to HR document:",
          can_access_document("employee", "hr_salary_policy.txt"))

    print("HR access to HR document:",
          can_access_document("hr", "hr_salary_policy.txt"))

    print("Employee access to employee policy:",
          can_access_document("employee", "employee_policy.txt"))
