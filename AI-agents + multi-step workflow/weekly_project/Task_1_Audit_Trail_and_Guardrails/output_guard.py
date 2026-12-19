
import re


def validate_output(output, allowed_business_emails=None):
    if allowed_business_emails is None:
        allowed_business_emails = []

    # Check for phone numbers
    phone_pattern = r"(?<!\w)(?:\+?\d[\d\s().-]{8,}\d)(?!\w)"

    if re.search(phone_pattern, output):
        return False, "Blocked: Phone number detected"

    # Check for unauthorized email addresses
    emails = re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        output
    )

    for email in emails:
        if email not in allowed_business_emails:
            return False, "Blocked: Unauthorized email detected"

    # Check for sensitive personal information labels
    sensitive_patterns = [
        r"home address",
        r"personal address",
        r"date of birth",
        r"social security number",
        r"passport number"
    ]

    for pattern in sensitive_patterns:
        if re.search(pattern, output, re.IGNORECASE):
            return False, "Blocked: Sensitive personal information detected"

    # Check for unsupported claims
    unsupported_claims = [
        "guaranteed to increase revenue",
        "will definitely buy",
        "100% certain",
        "guaranteed success",
        "will certainly purchase"
    ]

    for claim in unsupported_claims:
        if claim in output.lower():
            return False, "Blocked: Unsupported claim detected"

    return True, "Output passed guardrails"
