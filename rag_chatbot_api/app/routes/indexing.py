from fastapi import APIRouter, HTTPException, UploadFile, File, status

from app.core import clear_collection
from app.services.indexing_phase import extract_text_from_pdf, chunk_content, embed_chunks, store_chunks

router = APIRouter()

@router.post("/indexing")
async def index_document(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF file is required"
        )
    
    # Clear existing vectors before indexing a new document
    clear_collection()

    # Read file bytes and extract cleaned page-level text
    file_bytes = await file.read()
    pages_data = extract_text_from_pdf(file_bytes)

    if not pages_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not extract text from PDF"
        )

    # Create overlapping, word-limited chunks using sentence boundaries
    chunks_data = chunk_content(pages_data)

    if not chunks_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No chunks were created"
        )

    # Generate embeddings for chunk text (page metadata excluded like page number)
    embeddings = embed_chunks([c["text"] for c in chunks_data])

    # Store chunks with embeddings and page metadata in vector DB
    store_chunks(chunks_data, embeddings)  # type: ignore

    return {
        "message": "Indexing done",
        "pages": len(pages_data),
        "chunks_created": len(chunks_data)
    }