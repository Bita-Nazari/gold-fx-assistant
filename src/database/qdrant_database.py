
from qdrant_client import QdrantClient, models


class QdrantStorage:

    VECTOR_SIZE = 1024
    COLLECTION_NAME = "market_knowledge"

    def __init__(self, url="http://localhost:6333"):

        self.client = QdrantClient(url=url)

    def create_collection(self, reset=False):

        exists = self.client.collection_exists(
            collection_name=self.COLLECTION_NAME
        )

        if exists and reset:
            self.client.delete_collection(
                collection_name=self.COLLECTION_NAME
            )
            exists = False

        if not exists:
            self.client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=models.VectorParams(
                    size=self.VECTOR_SIZE,
                    distance=models.Distance.COSINE
                )
            )

        self.client.create_payload_index(
            collection_name=self.COLLECTION_NAME,
            field_name="category",
            field_schema=models.PayloadSchemaType.KEYWORD
        )

    def save_chunks(self, chunks):

        if not chunks:
            return

        points = []

        for chunk in chunks:

            vector = chunk["vector"]

            payload = {
                key: value
                for key, value in chunk.items()
                if key != "vector"
            }

            points.append(
                models.PointStruct(
                    id=chunk["chunk_id"],
                    vector=vector,
                    payload=payload
                )
            )

        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points,
            wait=True
        )

    def delete_collection(self, collection_name):

        if self.client.collection_exists(collection_name):
            self.client.delete_collection(
                collection_name=collection_name
            )
