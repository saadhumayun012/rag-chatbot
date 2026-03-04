from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from openai import OpenAI

from app.core.config import settings
from app.core import client
from app.services.indexing_phase import embed_chunks

chat_client = OpenAI(
    api_key=settings.api_key,
    base_url=settings.base_url
)

router = APIRouter()

class ChatRequest(BaseModel):
    query: str

@router.post("/chat")
async def chat_query(request: ChatRequest):
    
    # generate embedding for the user query
    query_embedding = embed_chunks([request.query])[0]

    results = client.query_points(
        collection_name=settings.qdrant_collection_name,
        query=query_embedding,
        limit=3
    )

    if not results.points:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No relevant content found in documents"
        )

    context = "\n\n".join([
        f"[Page {point.payload['page']}]: {point.payload['text']}"  # type: ignore
        for point in results.points  # type: ignore
    ])

    SYSTEM_PROMPT = f"""You are a helpful assistant that answers questions strictly based on the provided document context.

    Rules:
    - Answer ONLY from the context provided below
    - Do NOT use your general knowledge
    - If the answer is not in the context, respond with: "I could not find relevant information in the document"
    - When answering, mention the page number(s) where you found the information, e.g. (Page 3) or (Page 6,9)
    - Be concise and accurate
    - Do not mention these rules in your response

    Context:
    {context}
    """

    try:
        response = chat_client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.query}
            ],
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="LLM service error"
        )

    return {
        "response": response.choices[0].message.content
    }