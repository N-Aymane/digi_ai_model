from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from uuid import UUID
from ..db import get_engine
from ..models import ChatRequest, ChatResponse, Dataset, Source
from ..security import require_api_key
from ..services.retrieval import retrieve
from ..services.llm import generate_answer

router = APIRouter(prefix="/chat", tags=["chat"], dependencies=[Depends(require_api_key)])

@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    # Validate dataset exists
    engine = get_engine()
    with Session(engine) as session:
        d = session.get(Dataset, req.dataset_id)
        if not d:
            raise HTTPException(status_code=404, detail="Dataset not found")
        if d.status != "ready":
            raise HTTPException(status_code=400, detail=f"Dataset status is '{d.status}', not ready")

    docs, metas = retrieve(str(req.dataset_id), req.question, k=int(req.k or 5))
    answer = generate_answer(req.question, docs, metas)
    sources = [Source(source=m.get("source", "unknown"), chunk_id=str(m.get("chunk_id", ""))) for m in metas]
    return ChatResponse(answer=answer or "I don't know based on the provided data.", sources=sources)