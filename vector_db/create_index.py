import time
from pinecone import SchemaBuilder
from config import pc, INDEX_NAME

schema = (
    SchemaBuilder().add_string_field(
        name="chunk-text",
        embed={
            "model": "llama-text-embed-v2",
            "dimension": 1024,
            "metric": "cosine"
        }
    ).build()
)

if not pc.indexes.exists(name=INDEX_NAME):
    # index here is the main storage and search container for our knowledge base
    pc.indexes.create(name=INDEX_NAME, schema=schema)

# pooling
while not pc.indexes.describe(name=INDEX_NAME).status.ready:
    time.sleep(2)