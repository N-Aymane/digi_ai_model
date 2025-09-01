from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, Request
from sqlmodel import Session, select
from .models import Dataset
import os
from uuid import uuid4

router = APIRouter()

API_KEY = os.getenv("API_KEY", "change-me")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./data/uploads")

# Simple API key dependency
def get_api_key(request: Request):
    key = request.headers.get("X-API-Key")
    if key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

@router.post("/datasets", dependencies=[Depends(get_api_key)])
def create_dataset(name: str = Form(...), file: UploadFile = File(...)):
    # Save file
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_id = str(uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{file.filename}")
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    # TODO: Chunk, embed, store in ChromaDB
    # TODO: Add to DB
    return {"id": file_id, "name": name, "status": "ready"}

@router.get("/datasets", dependencies=[Depends(get_api_key)])
def list_datasets():
    # TODO: Query DB
    return []

@router.post("/chat", dependencies=[Depends(get_api_key)])
def chat(dataset_id: str, question: str, k: int = 5):
    # TODO: Retrieve context, call LLM, return answer
    return {"answer": "This is a placeholder answer grounded in your data."}
