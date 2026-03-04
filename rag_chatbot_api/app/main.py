from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routes import router
from app.core import init_collection

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_collection() # runs on startup, ensures collection exists before any request is handled
    yield
    # nothing to cleanup or something else, Qdrant HTTP client closes automatically

app = FastAPI(lifespan=lifespan)

app.router.include_router(router)