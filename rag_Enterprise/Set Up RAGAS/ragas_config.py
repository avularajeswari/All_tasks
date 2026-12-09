
from langchain_ollama import ChatOllama, OllamaEmbeddings
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

judge_model = ChatOllama(
    model="llama3.1:8b",
    temperature=0,
    base_url="http://localhost:11434",
    timeout=600,
    num_predict=512
)

embedding_model = OllamaEmbeddings(
    model="nomic-embed-text:latest",
    base_url="http://localhost:11434"
)

judge_llm = LangchainLLMWrapper(judge_model)
judge_embeddings = LangchainEmbeddingsWrapper(embedding_model)

print("RAGAS Judge LLM configured successfully!")
print("RAGAS Embeddings configured successfully!")
