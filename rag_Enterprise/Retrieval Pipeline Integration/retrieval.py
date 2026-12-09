
from rank_bm25 import BM25Okapi
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings


class RetrievalPipeline:

    def __init__(self, config, model_name):

        self.config = config
        self.model_name = model_name

        self.documents = []
        self.bm25 = None
        self.vector_store = None

    def build_index(self, documents):

        self.documents = documents

        # Build BM25 index
        if self.config["use_bm25"]:

            tokenized_docs = [
                doc.page_content.lower().split()
                for doc in documents
            ]

            self.bm25 = BM25Okapi(tokenized_docs)

        # Build Vector index
        if self.config["use_vector"]:

            embeddings = OllamaEmbeddings(
                model=self.model_name
            )

            self.vector_store = FAISS.from_documents(
                documents,
                embeddings
            )

    def search(self, query):

        results = []

        top_k = self.config["top_k"]

        # BM25 Search
        if self.config["use_bm25"]:

            scores = self.bm25.get_scores(
                query.lower().split()
            )

            ranked_indices = sorted(
                range(len(scores)),
                key=lambda i: scores[i],
                reverse=True
            )

            results.extend([
                self.documents[i]
                for i in ranked_indices[:top_k]
                if scores[i] > 0
            ])

        # Vector Search
        if self.config["use_vector"]:

            vector_results = (
                self.vector_store.similarity_search(
                    query,
                    k=top_k
                )
            )

            results.extend(vector_results)

        # Remove duplicate documents
        unique_docs = {}

        for doc in results:
            unique_docs[doc.page_content] = doc

        return list(unique_docs.values())
