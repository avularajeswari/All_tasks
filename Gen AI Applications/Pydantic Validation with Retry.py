
from datetime import date
from pydantic import BaseModel, Field, ValidationError
import json


# Step 1: Create Invoice model

class Invoice(BaseModel):
    invoice_number: str
    vendor: str
    date: date
    amount: float = Field(gt=0)
    gst_percent: float = Field(ge=0, le=28)


# Step 2: Create confusing invoice text

invoice_text = """
Invoice INV-204 from Sri Traders
Date: 12 March 2026
Amount: Rs. 45,000
GST: 18%
"""


# Step 3: Simulated responses

responses = [
    {
        "invoice_number": "INV-204",
        "vendor": "Sri Traders",
        "date": "2026-03-12",
        "amount": 0,
        "gst_percent": 18
    },
    {
        "invoice_number": "INV-204",
        "vendor": "Sri Traders",
        "date": "2026-03-12",
        "amount": 45000,
        "gst_percent": 18
    }
]


# Step 4: Extract invoice with retry

def extract_invoice(text):

    for attempt in range(1, 4):

        try:
            # Get response
            result = json.dumps(responses[attempt - 1])

            # Validate JSON
            invoice = Invoice.model_validate_json(result)

            print(f"Attempt {attempt}: success")

            return invoice

        except ValidationError as error:

            print(
                f"Attempt {attempt}: validation error "
                "(amount must be > 0)"
            )

            # Feedback for next attempt
            error_message = str(error)

            if attempt == 3:
                return None


# Step 5: Execute

invoice = extract_invoice(invoice_text)

# Step 6: Print final output

if invoice:
    print(invoice)
else:
    print("Invoice extraction failed after 3 attempts.")
