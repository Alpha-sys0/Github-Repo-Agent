from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
import uuid


class VectorStore:



    def __init__(self, url="http://localhost:6333", collection="github_repo", dim=3072):
        self.client = QdrantClient(url=url, timeout=30)
        self.collection = collection

        if not self.client.collection_exists(self.collection):
            self.client.create_collection(
                self.collection,
                vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
            )

    def clear(self):


        if self.client.collection_exists(self.collection):
            self.client.delete_collection(self.collection)
        self.client.create_collection(
            self.collection,
            vectors_config=VectorParams(size=3072, distance=Distance.COSINE),
        )

    def upsert(self, chunks: list[str], vectors: list[list[float]], sources: list[str]):
        points = []
        for i in range(len(chunks)):
            point_id = str(uuid.uuid4())
            points.append(
                PointStruct(
                    id=point_id,
                    vector=vectors[i],
                    payload={"text": chunks[i], "source": sources[i]}
                )
            )
        self.client.upsert(self.collection, points=points)

    def search(self, query_vector: list[float], top_k: int = 5):
        results = self.client.query_points(
            collection_name=self.collection,
            query=query_vector,
            with_payload=True,
            limit=top_k
        )

        contexts = []
        sources = []
        for r in results.points:
            payload = r.payload or {}
            text = payload.get("text")
            source = payload.get("source")
            if text:
                contexts.append(text)
                sources.append(source)

        return {"contexts": contexts, "sources": sources}