import os
import time
import requests
import fitz
import pandas as pd
import pymupdf
from docx import Document
from bs4 import BeautifulSoup

def load_document(path):

    documents = []

    extension = os.path.splitext(path)[1].lower()
    source = os.path.basename(path)

    # 1. PDF FILE
    if extension == ".pdf":

        pdf = fitz.open(path)

        for page_no, page in enumerate(pdf, start=1):

            text = page.get_text("text").strip()

            if text:
                documents.append({
                    "text": text,
                    "source": source,
                    "page_or_section": f"Page {page_no}"
                })

        pdf.close()

    # 2. WORD FILE
    elif extension == ".docx":

        doc = Document(path)

        for i, paragraph in enumerate(doc.paragraphs, start=1):

            text = paragraph.text.strip()

            if text:
                documents.append({
                    "text": text,
                    "source": source,
                    "page_or_section": f"Paragraph {i}"
                })

        # Read Word tables
        for table_no, table in enumerate(doc.tables, start=1):

            for r in range(len(table.rows)):

                row_text = []

                for c in range(len(table.columns)):
                    row_text.append(table.cell(r, c).text.strip())

                text = " | ".join(row_text)

                if text.strip():
                    documents.append({
                        "text": text,
                        "source": source,
                        "page_or_section": f"Table {table_no}, Row {r+1}"
                    })

    # 3. EXCEL FILE
    elif extension == ".xlsx":

        sheets = pd.read_excel(path, sheet_name=None)

        for sheet_name, df in sheets.items():

            for index, row in df.iterrows():

                text = ", ".join(
                    f"{column}: {value}"
                    for column, value in row.items()
                    if pd.notna(value)
                )

                if text.strip():
                    documents.append({
                        "text": text,
                        "source": source,
                        "page_or_section":
                            f"Sheet {sheet_name}, Row {index+2}"
                    })

    # 4. HTML FILE
    elif extension == ".html":

        with open(path, "r", encoding="utf-8") as file:
            html_content = file.read()

        soup = BeautifulSoup(html_content, "html.parser")

        # Remove navigation, scripts and footer
        for tag in soup(["nav", "script", "footer"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)

        if text:
            documents.append({
                "text": text,
                "source": source,
                "page_or_section": "HTML Content"
            })

    # 5. UNSUPPORTED FILE
    else:
        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    return documents


# TEST ALL FOUR FILES

files = [
    "company.pdf",
    "company.docx",
    "company.xlsx",
    "company.html"
]

results = []

for file_path in files:

    start = time.perf_counter()

    try:
        data = load_document(file_path)

        end = time.perf_counter()

        elapsed = end - start

        results.append({
            "File type": file_path.split(".")[-1].upper(),
            "Items extracted": len(data),
            "Time": f"{elapsed:.4f} seconds"
        })

        print("\nFile:", file_path)
        print("Items extracted:", len(data))

        if data:
            print("Sample:", data[0])

    except Exception as e:
        print("Error:", file_path, e)


# FINAL SUBMISSION TABLE

result_df = pd.DataFrame(results)

print("\nFINAL RESULTS TABLE")
print(result_df.to_string(index=False))
