import pymupdf

pdf = pymupdf.open("documents/sample.pdf")

print("Total pages:", len(pdf))

for page_number, page in enumerate(pdf, start=1):
    print(f"\n--- PAGE {page_number} ---")
    print(page.get_text())