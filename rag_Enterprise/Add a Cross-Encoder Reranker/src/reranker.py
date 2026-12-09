
from sentence_transformers import CrossEncoder


class CrossEncoderReranker:

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"
    ):
        print("Loading Cross-Encoder model...")

        self.cross_encoder = CrossEncoder(model_name)

        print("Cross-Encoder model loaded!")

    def rerank_all(self, question, chunks):

        if not chunks:
            return []

        pairs = [
            (question, chunk["text"])
            for chunk in chunks
        ]

        scores = self.cross_encoder.predict(pairs)

        scored_chunks = []

        for chunk, score in zip(chunks, scores):

            item = chunk.copy()
            item["rerank_score"] = float(score)

            scored_chunks.append(item)

        scored_chunks.sort(
            key=lambda x: x["rerank_score"],
            reverse=True
        )

        # Return ALL reranked chunks
        return scored_chunks

    def rerank(self, question, chunks, top_k=5):

        # Return only the final top 5
        return self.rerank_all(
            question,
            chunks
        )[:top_k]
