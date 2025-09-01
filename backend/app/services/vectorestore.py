from typing import List, Dict, Any, Tuple
import chromadb
from chromadb.api.models.Collection import Collection
from ..config import get_settings
import requests
from openai import OpenAI

_settings = get_settings()
_client = chromadb.PersistentClient(path=_settings.CHROMA_DIR)

def _get_collection(name: str) -> Collection:
    return _client.get_or_create_collection(name=name)

def embed_texts(texts: List[str]) -> List[List[float]]:
    settings = _settings
    if settings.PROVIDER.lower() == "openai":
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set")
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.embeddings.create(model=settings.EMBEDDING_MODEL, input=texts)
        return [d.embedding for d in resp.data]
    elif settings.PROVIDER.lower() == "mistral":
        if not settings.MISTRAL_API_KEY:
            raise RuntimeError("MISTRAL_API_KEY is not set")
        url = settings.MISTRAL_BASE_URL.rstrip("/") + "/v1/embeddings"
        headers = {"Authorization": f"Bearer {settings.MISTRAL_API_KEY}", "Content-Type": "application/json"}
        payload = {"model": settings.MISTRAL_EMBED_MODEL, "input": texts}
        resp = requests.post(url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return [d["embedding"] for d in data.get("data", [])]
    else:
        raise ValueError(f"Unsupported PROVIDER: {settings.PROVIDER}")

def upsert_chunks(collection_name: str, dataset_id: str, chunks: List[str], metadatas: List[Dict[str, Any]]):
    col = _get_collection(collection_name)
    ids = [f"{dataset_id}:{i}" for i in range(len(chunks))]
    embeddings = embed_texts(chunks)
    col.add(ids=ids, documents=chunks, metadatas=metadatas, embeddings=embeddings)

def query(collection_name: str, query_text: str, k: int = 5) -> Tuple[List[str], List[Dict[str, Any]]]:
    col = _get_collection(collection_name)
    qvec = embed_texts([query_text])[0]
    res = col.query(query_embeddings=[qvec], n_results=k, include=["documents", "metadatas", "distances"])
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    return docs, metas