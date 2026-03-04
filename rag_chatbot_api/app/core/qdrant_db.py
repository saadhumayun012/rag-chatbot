from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from .config import settings

client = QdrantClient(url=settings.qdrant_url)

def init_collection() -> None:
    exists = client.collection_exists(settings.qdrant_collection_name)
    
    if not exists:
        client.create_collection(
            collection_name= settings.qdrant_collection_name,
            vectors_config= VectorParams(
                size=384,
                distance=Distance.COSINE
            ) 
        )

def clear_collection() -> None:
    client.delete_collection(settings.qdrant_collection_name)
    init_collection()