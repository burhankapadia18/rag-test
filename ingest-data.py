import json
import uuid
import weaviate
from weaviate.classes.config import Property, DataType, Configure
import os

client = weaviate.connect_to_local(
    host=os.getenv("WEAVIATE_HOST", "weaviate"),
    port=os.getenv("WEAVIATE_HTTP_PORT", 8080),
    grpc_port=os.getenv("WEAVIATE_GRPC_PORT", 50051),
)

collections = client.collections.list_all()

if "MCQ" not in collections:
    client.collections.create(
        name="MCQ",
        properties=[
            Property(name="mongo_id", data_type=DataType.TEXT),
            Property(name="question", data_type=DataType.TEXT),
            Property(name="options", data_type=DataType.TEXT_ARRAY),
            Property(name="correct_option", data_type=DataType.TEXT),
            Property(name="solution", data_type=DataType.TEXT),
        ],
        vector_config=Configure.Vectors.text2vec_transformers(),
    )
    print("Created MCQ collection.")
else:
    print("MCQ collection already exists.")

mcq_collection = client.collections.get("MCQ")

print("Loading MCQ data...")

with open("./data/mcq-data-clean-v2.json") as f:
    transformed_mcqs = json.load(f)

print("Inserting MCQs into Weaviate...")

with mcq_collection.batch.fixed_size(batch_size=200) as batch:
    for mcq in transformed_mcqs:

        weaviate_uuid = str(uuid.uuid4())

        batch.add_object(
            properties={
                "mongo_id": mcq["id"],
                "question": mcq["question"],
                "options": mcq["options"],
                "correct_option": mcq["correct_option"],
                "solution": mcq["solution"],
            },
            uuid=weaviate_uuid
        )

print("MCQ ingestion completed successfully!")

client.close()
