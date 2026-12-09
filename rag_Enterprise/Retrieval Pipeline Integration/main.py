
import os
import yaml
import fitz

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import ChatOllama

from retrieval import RetrievalPipeline
from reranker import rerank_documents


# Load configuration
def load_config():

    with open("config.yaml", "r") as file:
        return yaml.safe_load(file)


# Load PDF files
def load_pdfs(folder):

    documents = []

    for filename in os.listdir(folder):

        if filename.lower().endswith(".pdf"):

            path = os.path.join(folder, filename)

            pdf = fitz.open(path)

            for page_number, page in enumerate(pdf):

                text = page.get_text()

                if text.strip():

                    documents.append(
                        Document(
                            page_content=text,
                            metadata={
                                "source": filename,
                                "page": page_number + 1
                            }
                        )
                    )

            pdf.close()

    return documents


# Split documents into chunks
def split_documents(documents, config):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"]
    )

    chunks = splitter.split_documents(documents)

    print("Total chunks:", len(chunks))

    return chunks


# Generate answer using Ollama
def generate_answer(query, documents, llm):

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    prompt = f"""
    Answer the question using only the context below.

    If the answer is not available in the context,
    say that you cannot find the answer.

    Context:
    {context}

    Question:
    {query}

    Answer:
    """

    response = llm.invoke(prompt)

    return response.content


# Run complete RAG pipeline
def run_pipeline(config, questions):

    retrieval_config = config["retrieval"]
    models = config["models"]

    pdf_docs = load_pdfs(
        config["documents"]["folder"]
    )

    if not pdf_docs:
        raise ValueError("No readable PDF documents found.")

    chunks = split_documents(
        pdf_docs,
        retrieval_config
    )

    pipeline = RetrievalPipeline(
        retrieval_config,
        models["embedding_model"]
    )

    pipeline.build_index(chunks)

    llm = ChatOllama(
        model=models["llm_model"],
        temperature=0
    )

    for question in questions:

        print("\nQuestion:", question)

        retrieved_docs = pipeline.search(question)

        if retrieval_config["use_reranker"]:

            retrieved_docs = rerank_documents(
                question,
                retrieved_docs
            )

        retrieved_docs = retrieved_docs[
            :retrieval_config["top_k"]
        ]

        answer = generate_answer(
            question,
            retrieved_docs,
            llm
        )

        print("Answer:", answer)


if __name__ == "__main__":

    config = load_config()

    questions = [
        "What are the main topics in the document?",
        "What are the important definitions?",
        "What are the key points?",
        "What examples are provided?",
        "What is the main conclusion?"
    ]

    run_pipeline(config, questions)
