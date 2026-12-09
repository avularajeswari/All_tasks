
import pymupdf
import json
import os
import time
from collections import Counter

# 1. Open PDF
pdf_path = "company_policy.pdf"

doc = pymupdf.open(pdf_path)

# Check PDF pages
if len(doc) < 10:
    print("Warning: PDF contains less than 10 pages.")

# 2. Create output folder
os.makedirs("output", exist_ok=True)

all_headings = []
total_time = 0

# 3. Extract information page by page
for page_number, page in enumerate(doc, start=1):

    start_time = time.perf_counter()

    # Extract text
    text = page.get_text("text")

    # 4. Extract layout blocks
    blocks = page.get_text("blocks")

    # Print first 3 blocks of page 1
    if page_number == 1:
        print("\nFirst 3 Blocks of Page 1:")

        for block in blocks[:3]:
            print(block)

    # 5. Get detailed text information
    page_dict = page.get_text("dict")

    font_sizes = []

    for block in page_dict["blocks"]:
        if "lines" in block:
            for line in block["lines"]:
                for span in line["spans"]:
                    if span["text"].strip():
                        font_sizes.append(round(span["size"], 1))

    # Find most common font size
    if font_sizes:
        body_size = Counter(font_sizes).most_common(1)[0][0]
    else:
        body_size = 0

    # 6. Detect headings
    page_headings = []

    for block in page_dict["blocks"]:

        if "lines" not in block:
            continue

        for line in block["lines"]:

            spans = line["spans"]

            heading_text = " ".join(
                span["text"].strip()
                for span in spans
                if span["text"].strip()
            )

            if not heading_text:
                continue

            max_size = max(
                span["size"] for span in spans
            )

            if max_size > body_size + 0.5:

                page_headings.append(heading_text)

                all_headings.append(
                    (heading_text, page_number)
                )

    # 7. Prepare JSON data
    page_data = {
        "source": os.path.basename(pdf_path),
        "page": page_number,
        "text": text,
        "headings": page_headings
    }

    # 8. Save each page as JSON
    output_file = f"output/page_{page_number:03d}.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            page_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    # 9. Calculate extraction time
    end_time = time.perf_counter()

    page_time = end_time - start_time

    total_time += page_time

    print(f"Page {page_number}: {page_time:.4f} seconds")


# 10. Display expected final output
print("\n========== FINAL RESULTS ==========")

print(f"Pages: {len(doc)} | Time: {total_time:.1f} s")

print("\nHeadings:", all_headings)

# 11. Close PDF
doc.close()
