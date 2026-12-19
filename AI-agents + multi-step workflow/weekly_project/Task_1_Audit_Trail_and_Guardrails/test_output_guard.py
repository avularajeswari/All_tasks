
from output_guard import validate_output

# Test 1: Valid output
valid_output = """
Name: John Smith
Business Email: john@company.com
Research: Interested in AI automation
"""

print("Test 1:", validate_output(
    valid_output,
    allowed_business_emails=["john@company.com"]
))

# Test 2: Private phone number
phone_output = """
Name: John Smith
Business Email: john@company.com
Phone: +1 9876543210
"""

print("Test 2:", validate_output(
    phone_output,
    allowed_business_emails=["john@company.com"]
))

# Test 3: Unsupported claim
claim_output = """
Name: John Smith
Business Email: john@company.com
Research: This customer will definitely buy our product.
"""

print("Test 3:", validate_output(
    claim_output,
    allowed_business_emails=["john@company.com"]
))

# Test 4: Unauthorized email
email_output = """
Name: John Smith
Business Email: john@company.com
Other Email: private@gmail.com
"""

print("Test 4:", validate_output(
    email_output,
    allowed_business_emails=["john@company.com"]
))
