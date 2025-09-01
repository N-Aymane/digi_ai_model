from typing import Optional, List
from datetime import datetime, timezone
from uuid import UUID, uuid4
from sqlmodel import SQLModel, Field

# DB model
class Dataset(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    name: str
    file_name: str
    status: str = "processing"  # processing | ready | failed
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# API schemas
class DatasetCreate(SQLModel):
    name: str
    description: Optional[str] = None

class DatasetRead(SQLModel):
    id: UUID
    name: str
    file_name: str
    status: str
    description: Optional[str] = None
    created_at: datetime

class ChatRequest(SQLModel):
    dataset_id: UUID
    question: str
    k: int = 5

class Source(SQLModel):
    source: str
    chunk_id: str

class ChatResponse(SQLModel):
    answer: str
    sources: List[Source] = []