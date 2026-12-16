from app.core.memory.vector_store import VectorStore


class Retriever:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def retrieve(self, query: str, limit: int = 5) -> list[str]:
        return self.vector_store.search(query, limit)
