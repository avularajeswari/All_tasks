
import os
import fitz  # PyMuPDF
import easyocr
import pandas as pd

from docx import Document
from pdf2image import convert_from_path


# Initialize EasyOCR reader
# English language
reader = easyocr.Reader(['en'], gpu=False)


def load_pdf(path):
    """Load digital and scanned PDF documents."""

    documents = []

    pdf = fitz.open(path)

    for page_number, page in enumerate(pdf, start=1):

        # First try extracting digital text
        text = page.get_text().strip()

        # If no digital text, use OCR
        if not text:

            print(f"Using OCR for page {page_number}")

            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            image_path = f"temp_page_{page_number}.png"

            pix.save(image_path)

            try:
                results = reader.readtext(image_path, detail=0)
                text = "\n".join(results)
            finally:
                if os.path.exists(image_path):
                    os.remove(image_path)

        documents.append({
            "text": text,
            "source": os.path.basename(path),
            "page_or_section": f"Page {page_number}"
        })

    pdf.close()

    return documents


def load_docx(path):
    """Load Word documents."""

    doc = Document(path)

    text = "\n".join(
        paragraph.text
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    )

    return [{
        "text": text,
        "source": os.path.basename(path),
        "page_or_section": "Word Document"
    }]


def load_excel(path):
    """Load all sheets from an Excel workbook."""

    documents = []

    sheets = pd.read_excel(path, sheet_name=None)

    for sheet_name, dataframe in sheets.items():

        text = dataframe.to_string(index=False)

        documents.append({
            "text": text,
            "source": os.path.basename(path),
            "page_or_section": f"Sheet: {sheet_name}"
        })

    return documents


def load_document(path):
    """Load PDF, DOCX and Excel documents."""

    extension = os.path.splitext(path)[1].lower()

    if extension == ".pdf":
        return load_pdf(path)

    elif extension == ".docx":
        return load_docx(path)

    elif extension in [".xlsx", ".xls"]:
        return load_excel(path)

    else:
        raise ValueError(f"Unsupported file type: {extension}")
