# Retrieval Pipeline Integration – Results

## 1. Project Configuration

The retrieval pipeline supports configurable BM25 search, vector search, reranking, top_k, and chunk_size.

## 2. Reranker ON vs OFF Comparison

Five questions were tested using the same PDF document.

| Question | Reranker ON | Reranker OFF |
|---|---|---|
| What are the main topics in the document? | Wrong | Wrong |
| What are the important definitions? | Partly Correct | Partly Correct |
| What are the key points? | Correct | Partly Correct |
| What examples are provided? | Correct | Correct |
| What is the main conclusion? | Wrong | Wrong |

## 3. Observations

- Reranker ON performed better for the key-points question.
- Reranker OFF provided more detailed definitions.
- Both configurations answered the examples question correctly.
- Both configurations failed to identify the main topics and main conclusion.
- Reranking did not consistently improve all answers.

## 4. Final Default Configuration

| Parameter | Default Value |
|---|---|
| use_bm25 | true |
| use_vector | true |
| use_reranker | false |
| top_k | 5 |
| chunk_size | 500 |
| chunk_overlap | 50 |

## 5. Reason for Choosing the Default Configuration

BM25 and vector search are enabled together to retrieve documents using both keyword matching and semantic similarity.

Reranking is disabled by default because this small five-question experiment did not demonstrate a consistent improvement in answer quality. Disabling it also reduces additional processing time.

The reranker can be enabled through the YAML configuration when needed.

## 6. Conclusion

The end-to-end RAG pipeline was tested successfully with five questions using reranker ON and OFF configurations.

The experiment demonstrated that retrieval configuration affects answer quality. Further testing with more documents and questions is needed to determine the best configuration.
