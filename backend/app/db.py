from sqlmodel import SQLModel, create_engine
from .config import get_settings
from pathlib import Path

def get_engine():
    settings = get_settings()
    db_path = Path(settings.DATA_DIR) / "app.db"
    connect_args = {"check_same_thread": False}
    engine = create_engine(f"sqlite:///{db_path}", echo=False, connect_args=connect_args)
    return engine

def init_db():
    engine = get_engine()
    SQLModel.metadata.create_all(engine)