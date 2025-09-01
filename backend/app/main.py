from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from .config import get_settings
from .db import init_db
from .routers import datasets, chat

app = FastAPI(title="RAG Chatbot Maker", version="0.1.0")
settings = get_settings()

# CORS
origins = [o.strip() for o in settings.CORS_ORIGINS if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    # Ensure data directories exist
    Path(settings.DATA_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.CHROMA_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    # Init DB
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(datasets.router, prefix="")
app.include_router(chat.router, prefix="")