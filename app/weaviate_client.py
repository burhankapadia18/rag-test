import weaviate
from weaviate.classes.query import Filter
import os


class WeaviateMCQClient:

    def __init__(self):
        self.client = weaviate.connect_to_local(
            host=os.getenv("WEAVIATE_HOST", "weaviate"),
            port=os.getenv("WEAVIATE_HTTP_PORT", 8080),
            grpc_port=os.getenv("WEAVIATE_GRPC_PORT", 50051),
        )
        self.collection = self.client.collections.get("MCQ")

        self.default_properties = [
            "mongo_id",
            "question",
            "options",
            "correct_option",
            "solution"
        ]

    def search(self, query: str, limit: int = 10):
        result = self.collection.query.near_text(
            query=query,
            limit=limit,
            return_properties=self.default_properties
        )
        return [obj.properties for obj in result.objects]

    def close(self):
        self.client.close()
