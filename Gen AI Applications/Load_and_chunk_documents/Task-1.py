
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path

pdf_path = Path(__file__).parent / "hr_policy.pdf"

pages = PyPDFLoader(str(pdf_path)).load()

print("Pages:", len(pages))

for size in [512, 256, 1024]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(pages)
    print(f"Chunks ({size}/50):", len(chunks))

    if size == 512:
        print("\n========== 3 SAMPLE CHUNKS ==========")
        for i, chunk in enumerate(chunks[:3], 1):
            print(f"\nSample Chunk {i}")
            print("Page Number:", chunk.metadata["page"] + 1)
            print("Content:", chunk.page_content)
