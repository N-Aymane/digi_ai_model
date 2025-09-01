from typing import Tuple, List, Dict, Any
from pathlib import Path
import csv
import json

from ..utils.text import chunk_text
from .vectorstore import upsert_chunks

def _read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def _read_csv(path: Path) -> str:
    lines = []
    with path.open("r", encoding="utf-8", errors="ignore", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        for row in reader:
            parts = []
            for h in headers:
                parts.append(f"{h}: {row.get(h, '')}")
            lines.append(", ".join(parts))
    return "\n".join(lines)

def _flatten_json(data: Any, prefix: str = "", acc: List[str] | None = None) -> List[str]:
    if acc is None:
        acc = []
    if isinstance(data, dict):
        for k, v in data.items():
            key = f"{prefix}.{k}" if prefix else k
            _flatten_json(v, key, acc)
    elif isinstance(data, list):
        for i, v in enumerate(data):
            key = f"{prefix}[{i}]"
            _flatten_json(v, key, acc)
    else:
        acc.append(f"{prefix}: {data}")
    return acc

def _read_json(path: Path) -> str:
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        data = json.load(f)
    lines = _flatten_json(data)
    return "\n".join(lines)

def parse_file_to_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        return _read_txt(file_path)
    elif suffix == ".csv":
        return _read_csv(file_path)
    elif suffix == ".json":
        return _read_json(file_path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

def ingest_dataset(dataset_id: str, original_filename: str, saved_path: Path, chunk_size: int = 1200, overlap: int = 200) -> Tuple[int, int]:
    text = parse_file_to_text(saved_path)
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
    metadatas: List[Dict[str, Any]] = [{"source": original_filename, "chunk_id": str(i)} for i in range(len(chunks))]
    collection_name = f"dataset_{dataset_id}"
    upsert_chunks(collection_name, dataset_id, chunks, metadatas)
    return len(chunks), len(text)