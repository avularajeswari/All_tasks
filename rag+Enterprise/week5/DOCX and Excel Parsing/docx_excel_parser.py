
from docx import Document
import pandas as pd

# --------------------------------
# 1. READ WORD DOCUMENT
# --------------------------------

doc = Document("company.docx")

heading_count = 0

print("WORD DOCUMENT PARAGRAPHS:")

for paragraph in doc.paragraphs:

    text = paragraph.text.strip()
    style = paragraph.style.name

    if text:
        print(f"Text: {text} | Style: {style}")

    if style.startswith("Heading") and text:
        heading_count += 1


# --------------------------------
# 2. READ TABLES AS DICTIONARIES
# --------------------------------

all_tables = []

for table in doc.tables:

    table_data = []

    # Read header row
    headers = []

    for c in range(len(table.columns)):
        header = table.cell(0, c).text.strip()

        if not header:
            header = f"Column_{c + 1}"

        headers.append(header)

    # Read remaining rows
    for r in range(1, len(table.rows)):

        row_dict = {}

        for c in range(len(table.columns)):

            value = table.cell(r, c).text.strip()

            if not value:
                value = "Not available"

            row_dict[headers[c]] = value

        table_data.append(row_dict)

    all_tables.append(table_data)


# --------------------------------
# 3. PRINT TABLE DICTIONARIES
# --------------------------------

print("\nWORD TABLES AS DICTIONARIES:")

for index, table_data in enumerate(all_tables, start=1):
    print(f"Table {index}:")
    for row in table_data:
        print(row)


# --------------------------------
# 4. READ ALL EXCEL SHEETS
# --------------------------------

excel_data = pd.read_excel(
    "company.xlsx",
    sheet_name=None
)

print("\nEXCEL SHEETS:")

for sheet_name, df in excel_data.items():
    print(f"{sheet_name}: {df.shape}")


# --------------------------------
# 5. CONVERT EVERY ROW TO RAG TEXT
# --------------------------------

rag_texts = []

for sheet_name, df in excel_data.items():

    # Handle empty cells
    df = df.fillna("Not available")

    # Handle merged Excel cells only where
    # blank values mean the previous value continues.
    if "Department" in df.columns:
        df["Department"] = df["Department"].replace(
            "Not available", pd.NA
        ).ffill().fillna("Not available")

    for _, row in df.iterrows():

        if sheet_name == "Employees":

            sentence = (
                f"Employee {row['Name']} "
                f"in {row['Department']} "
                f"earns {row['Salary']}"
            )

        else:

            details = ", ".join(
                f"{column}: {value}"
                for column, value in row.items()
            )

            sentence = (
                f"Information from {sheet_name}: {details}"
            )

        rag_texts.append(sentence)


# --------------------------------
# 6. FINAL EXPECTED OUTPUT
# --------------------------------

print("\nFINAL SUMMARY:")

print(
    f"Headings found: {heading_count} | "
    f"Tables: {len(doc.tables)}"
)

print("\nSheets:")

for sheet_name, df in excel_data.items():
    print(f"{sheet_name} {df.shape}")

print(f"\nSample: '{rag_texts[0]}'")

