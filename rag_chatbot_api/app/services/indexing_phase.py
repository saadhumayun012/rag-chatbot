import io
import re
from fastembed import TextEmbedding
from pypdf import PdfReader
from qdrant_client.models import PointStruct

from app.core import settings, client

embedding_model = TextEmbedding(
    model_name=settings.embedding_model
)

# --------------
# extract text and page number from pdf using pypdf
def extract_text_from_pdf(file_bytes: bytes) -> list[dict]:
    pdf = PdfReader(io.BytesIO(file_bytes))
    pages_data = []

    for page_num, page in enumerate(pdf.pages, start=1):
        text = page.extract_text() or ""
        text = " ".join(text.split())  # clean
        if text:
            pages_data.append({
                "text": text,
                "page": page_num
            })

    return pages_data

# --------------
def chunk_content(pages_data: list[dict]) -> list[dict]:
    all_chunks = []

    for page in pages_data:
        sentences = re.split(r'(?<=[.!?])\s+', page["text"])
        current_chunk = []
        current_size = 0

        for sentence in sentences:
            sentence_len = len(sentence.split())

            if current_size + sentence_len > settings.chunk_size:
                if current_chunk:
                    all_chunks.append({
                        "text": " ".join(current_chunk),
                        "page": page["page"]
                    })
                all_words = " ".join(current_chunk).split()
                overlap_text = " ".join(all_words[-settings.chunk_overlap:])
                current_chunk = [overlap_text, sentence] if overlap_text else [sentence]
                current_size = len(" ".join(current_chunk).split())
            else:
                current_chunk.append(sentence)
                current_size += sentence_len

        if current_chunk:
            all_chunks.append({
                "text": " ".join(current_chunk),
                "page": page["page"]
            })

    return all_chunks

# --------------
def embed_chunks(chunks: list[str]) -> list[list[float]]:
    return [v.tolist() for v in embedding_model.embed(chunks)] # fastembed returns numpy arrays, converting to plain Python lists for Qdrant

# --------------
def store_chunks(chunks_data: list[dict], embeddings: list[list[float]]) -> None:
    points = [
        PointStruct(
            id=i,
            vector=embedding,
            payload={
                "text": chunk["text"],
                "page": chunk["page"],
            }
        )
        for i, (chunk, embedding) in enumerate(zip(chunks_data, embeddings))
    ]

    client.upsert(
        collection_name=settings.qdrant_collection_name,
        points=points
    )