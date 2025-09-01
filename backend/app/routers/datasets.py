from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlmodel import Session, select
from pathlib import Path
from uuid import UUID

from ..db import get_engine
from ..models import Dataset, DatasetCreate, DatasetRead
from ..config import get_settings
from ..security import require_api_key
from ..services.ingest import ingest_dataset

router = APIRouter(prefix="/datasets", tags=["datasets"], dependencies=[Depends(require_api_key)])

@router.post("", response_model=DatasetRead)
def create_dataset(
    name: str = Form(...),
    description: str | None = Form(default=None),
    file: UploadFile = File(...),
):
    settings = get_settings()
    engine = get_engine()
    dataset = Dataset(name=name, description=description or "", file_name=file.filename or "upload", status="processing")
    with Session(engine) as session:
        session.add(dataset)
        session.commit()
        session.refresh(dataset)

        # Save uploaded file
        saved_name = f"{dataset.id}_{dataset.file_name}"
        saved_path = Path(settings.UPLOAD_DIR) / saved_name
        saved_path.write_bytes(file.file.read())

        # Ingest
        try:
            ingest_dataset(str(dataset.id), dataset.file_name, saved_path)
            dataset.status = "ready"
        except Exception as e:
            dataset.status = "failed"
            session.add(dataset)
            session.commit()
            raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")

        session.add(dataset)
        session.commit()
        session.refresh(dataset)
        return DatasetRead.from_orm(dataset)

@router.get("", response_model=list[DatasetRead])
def list_datasets():
    engine = get_engine()
    with Session(engine) as session:
        ds = session.exec(select(Dataset).order_by(Dataset.created_at.desc())).all()
        return [DatasetRead.from_orm(d) for d in ds]