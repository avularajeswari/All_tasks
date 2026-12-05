import json
from pydantic import BaseModel
# Step 1: Define invoice schema
class Invoice(BaseModel):
    invoice_number: str
    vendor: str
    date: str
    amount: float
    gst_percent: float
# Step 2: Create 5 invoice texts
invoices = [
    "Invoice INV-204 from Sri Traders dated 12 March 2026 for Rs. 45,000 including 18% GST",
    "Invoice INV-205 from ABC Enterprises dated 15 March 2026 for Rs. 25,000 including 12% GST",
    "Invoice INV-206 from Krishna Stores dated 18 March 2026 for Rs. 60,000 including 5% GST",
    "Invoice INV-207 from Ravi Technologies dated 20 March 2026 for Rs. 75,000 including 18% GST",
    "Invoice INV-208 from Lakshmi Agencies dated 22 March 2026 for Rs. 32,000 including 12% GST"
]
# Step 3: Extract invoice information
# This is a simple Python demonstration, not an LLM call.
import re
from datetime import datetime

def extract_invoice(text):

    invoice_number = re.search(r'INV-\d+', text).group()

    vendor = re.search(
        r'from (.*?) dated', text
    ).group(1)

    date_text = re.search(
        r'dated (.*?) for', text
    ).group(1)

    date = datetime.strptime(
        date_text, "%d %B %Y"
    ).strftime("%Y-%m-%d")

    amount = float(
        re.search(r'Rs\. ([\d,]+)', text)
        .group(1).replace(",", "")
    )

    gst_percent = float(
        re.search(r'(\d+)% GST', text).group(1)
    )

    return {
        "invoice_number": invoice_number,
        "vendor": vendor,
        "date": date,
        "amount": amount,
        "gst_percent": gst_percent
    }


# Step 4: Process all invoices
for invoice_text in invoices:

    print("\nOriginal Invoice:")
    print(invoice_text)

    result = extract_invoice(invoice_text)

    # Step 5: Convert dictionary into JSON
    json_result = json.dumps(result, indent=4)

    # Step 6: Parse JSON using json.loads()
    parsed_result = json.loads(json_result)
    # Step 7: Validate using Pydantic
    validated_result = Invoice(**parsed_result)
    print("\nExtracted JSON:")
    print(validated_result.model_dump_json(indent=4))
