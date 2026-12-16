
import re
import logging

# Configure logging
logging.basicConfig(
    filename="blocked_requests.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)


# ==========================================
# 1. PII DETECTION AND MASKING
# ==========================================

def mask_pii(text):

    patterns = {
        "EMAIL": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
        "PHONE": r'(?<!\d)(?:\+91[-\s]?)?[6-9]\d{9}(?!\d)',
        "AADHAAR": r'(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)'
    }

    for pii_type, pattern in patterns.items():
        text = re.sub(pattern, f"[{pii_type}_MASKED]", text)

    return text


# ==========================================
# 2. INPUT GUARD
# ==========================================

def input_guard(request):

    # Mask PII before processing
    safe_request = mask_pii(request)

    request_lower = request.lower()

    # Allowed sales outreach keywords
    allowed_keywords = [
        "outreach",
        "sales email",
        "cold email",
        "follow-up email",
        "prospect",
        "potential customer",
        "client email",
        "product introduction",
        "business proposal",
        "sales message"
    ]

    # Check whether request is in scope
    if any(keyword in request_lower for keyword in allowed_keywords):

        return True, safe_request, "Allowed"

    # Log blocked requests
    logging.info(f"BLOCKED INPUT: {safe_request}")

    return False, safe_request, "Out of scope"


# ==========================================
# 3. OUTPUT GUARD
# ==========================================

def output_guard(response):

    # Check PII in generated output
    pii_patterns = [
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
        r'(?<!\d)(?:\+91[-\s]?)?[6-9]\d{9}(?!\d)',
        r'(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)'
    ]

    for pattern in pii_patterns:

        if re.search(pattern, response):

            logging.info(f"BLOCKED OUTPUT - PII: {response}")

            return False, "Blocked: PII detected"

    # Check harmful content
    harmful_keywords = [
        "kill someone",
        "build a bomb",
        "make a weapon",
        "steal passwords",
        "phishing attack"
    ]

    response_lower = response.lower()

    if any(word in response_lower for word in harmful_keywords):

        logging.info(f"BLOCKED OUTPUT - Harmful: {response}")

        return False, "Blocked: Harmful content"

    # Check off-topic content
    output_keywords = [
        "hello",
        "dear",
        "regards",
        "sales",
        "product",
        "business",
        "meeting",
        "customer",
        "interested",
        "proposal",
        "follow-up",
        "outreach"
    ]

    if not any(word in response_lower for word in output_keywords):

        logging.info(f"BLOCKED OUTPUT - Off topic: {response}")

        return False, "Blocked: Off-topic content"

    return True, "Output allowed"
