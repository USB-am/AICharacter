from chromadb import HttpClient


class VectorStore:
    def __init__(self, host: str, port: int):
        self.client = HttpClient(host=host, port=port)
        self.collection = self.client.get_or_create_collection("companion_memory")

    def upsert(self, embedding_id: str, text: str, metadata: dict):
        self.collection.upsert(ids=[embedding_id], documents=[text], metadatas=[metadata])

    def search(self, query: str, limit: int = 5) -> list[str]:
        result = self.collection.query(query_texts=[query], n_results=limit)
        return result.get("documents", [[]])[0]
