
import os
import pymupdf
import pytesseract

from pdf2image import convert_from_path
from difflib import SequenceMatcher


# ---------------------------------
# 1. TESSERACT AND POPPLER PATHS
# ---------------------------------

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

POPPLER_PATH = (
    r"C:\Users\ADMIN\Desktop\Gen AI Applications"
    r"\week5\Scanned PDF and OCR\poppler-26.09.0\Library\bin"
)


# ---------------------------------
# 2. EXTRACT TEXT FROM PDF
# ---------------------------------

def extract_text(pdf_path):

    doc = pymupdf.open(pdf_path)

    final_text = []

    for page_number, page in enumerate(doc):

        # Try normal PDF text extraction
        text = page.get_text("text")

        # If text is less than 20 characters, use OCR
        if len(text.strip()) < 20:

            print("Using OCR for page:", page_number + 1)

            images = convert_from_path(
                pdf_path,
                first_page=page_number + 1,
                last_page=page_number + 1,
                poppler_path=POPPLER_PATH
            )

            # Extract text using Tesseract OCR
            text = pytesseract.image_to_string(
                images[0],
                lang="eng"
            )

        else:

            print(
                "Using normal extraction for page:",
                page_number + 1
            )

        final_text.append(text)

    doc.close()

    return "\n".join(final_text)


# ---------------------------------
# 3. MAIN PROGRAM
# ---------------------------------

if __name__ == "__main__":

    pdf_path = "input/scanned.pdf"

    # Check input PDF
    if not os.path.exists(pdf_path):

        print("Error: scanned.pdf not found!")
        print("Please place scanned.pdf inside input folder.")

        exit()

    # Extract PDF text
    extracted_text = extract_text(pdf_path)

    # Create output folder
    os.makedirs("output", exist_ok=True)

    # Save extracted text
    with open(
        "output/extracted_text.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(extracted_text)

    print("\n------ EXTRACTED TEXT ------")
    print(extracted_text)

    # ---------------------------------
    # 4. OCR AND ORIGINAL TEXT COMPARISON
    # ---------------------------------

    # IMPORTANT:
    # Replace this with the exact original
    # text printed in your scanned PDF.

    reference_text = (
        "This is a sample scanned PDF document. "
        "This document is created for OCR testing."
    )

    # Convert first PDF page into image
    images = convert_from_path(
        pdf_path,
        first_page=1,
        last_page=1,
        poppler_path=POPPLER_PATH
    )

    # Perform OCR
    ocr_text = pytesseract.image_to_string(
        images[0],
        lang="eng"
    )

    # Compare original and OCR words
    original_words = reference_text.lower().split()
    ocr_words = ocr_text.lower().split()

    if original_words:

        accuracy = (
            SequenceMatcher(
                None,
                original_words,
                ocr_words
            ).ratio() * 100
        )

    else:

        accuracy = 0

    # Save comparison result
    with open(
        "output/comparison.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("ORIGINAL TEXT:\n")
        file.write(reference_text)

        file.write("\n\nOCR EXTRACTED TEXT:\n")
        file.write(ocr_text)

        file.write(
            f"\n\nWORD SIMILARITY: {accuracy:.2f}%"
        )

    print("\n------ COMPARISON RESULT ------")

    print("Word similarity:", round(accuracy, 2), "%")

    print("\nOutput files saved successfully!")

