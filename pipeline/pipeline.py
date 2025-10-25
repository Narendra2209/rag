# pipeline/pipeline.py
from core.loaders import DocumentLoader
from core.vector_store import FaissVectorStore, VectorStore
from mistralai import Mistral
from config import MISTRAL_API_KEY, LLM_MODEL
from logger import logger

class RAGPipeline:
    """Retrieval-Augmented Generation pipeline."""

    def __init__(self):
        self.loader = DocumentLoader()
        self.vector_store = FaissVectorStore()
        self.client = Mistral(api_key=MISTRAL_API_KEY)

    def create_vector_store(self):
        logger.info("Loading documents...")
        docs = self.loader.load_documents()
        logger.info("Splitting documents...")
        chunks = self.loader.split_documents(docs)
        logger.info("Creating embeddings and vector store...")
        self.vector_store.from_documents(chunks)
        logger.info("Vector store created successfully!")

    def retrieve(self, query: str, k: int = 3):
        db = self.vector_store.load()
        docs = db.similarity_search(query, k=k)
        return "\n\n".join([d.page_content for d in docs])

    def generate_answer(self, query: str):
        context = self.retrieve(query)
        prompt = f"""You are a helpful assistant. Use the context below to answer the user's question accurately.

Context:
{context}

Question: {query}

Answer:"""
        response = self.client.chat.complete(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
