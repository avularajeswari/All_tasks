
import os

from rank_bm25 import BM25Okapi
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams


class RetrievalPipeline:

    def __init__(self, config, model_name):

        self.config = config
        self.model_name = model_name

        self.documents = []
        self.bm25 = None
        self.vector_store = None

        # Connect to Qdrant
        self.client = QdrantClient(
            url=os.getenv(
                "QDRANT_URL",
                "http://localhost:6333"
            )
        )

        self.collection_name = os.getenv(
            "QDRANT_COLLECTION",
            "rag_documents"
        )

        # Connect to Ollama embeddings
        self.embeddings = OllamaEmbeddings(
            model=self.model_name,
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            )
        )

    def build_index(self, documents):

        self.documents = documents

        if not documents:
            raise ValueError("No documents provided for indexing.")

        # Build BM25 keyword index
        if self.config["use_bm25"]:

            tokenized_docs = [
                doc.page_content.lower().split()
                for doc in documents
            ]

            self.bm25 = BM25Okapi(tokenized_docs)

        # Build Qdrant vector index
        if self.config["use_vector"]:

            # Determine embedding dimension automatically
            sample_vector = self.embeddings.embed_query(
                "test embedding"
            )

            vector_size = len(sample_vector)

            # Create collection only if it does not exist
            if not self.client.collection_exists(
                self.collection_name
            ):

                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=vector_size,
                        distance=Distance.COSINE
                    )
                )

            # Connect to existing Qdrant collection
            self.vector_store = QdrantVectorStore(
                client=self.client,
                collection_name=self.collection_name,
                embedding=self.embeddings
            )

            # Add new document chunks
            self.vector_store.add_documents(documents)

    def search(self, query):

        results = []

        top_k = self.config["top_k"]

        # BM25 keyword search
        if self.config["use_bm25"] and self.bm25:

            scores = self.bm25.get_scores(
                query.lower().split()
            )

            ranked_indices = sorted(
                range(len(scores)),
                key=lambda i: scores[i],
                reverse=True
            )

            bm25_results = [
                self.documents[i]
                for i in ranked_indices[:top_k]
                if scores[i] > 0
            ]

            results.extend(bm25_results)

        # Qdrant vector search
        if self.config["use_vector"] and self.vector_store:

            vector_results = (
                self.vector_store.similarity_search(
                    query,
                    k=top_k
                )
            )

            results.extend(vector_results)

        # Remove duplicate document chunks
        unique_docs = {}

        for doc in results:
            unique_docs[doc.page_content] = doc

        return list(unique_docs.values())
