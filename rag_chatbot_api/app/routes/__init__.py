from fastapi import APIRouter
from .chat import router as chat_router
from .indexing import router as indexing_router

router = APIRouter()

@router.get("/")
async def root():
    return {"message": "move to /docs for API documentation"}

router.include_router(chat_router)
router.include_router(indexing_router)