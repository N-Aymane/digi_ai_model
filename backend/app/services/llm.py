from typing import List, Dict, Any
from ..config import get_settings
from openai import OpenAI
import requests

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers strictly and only from the provided context. "
    "If the answer is not in the context, say: \"I don't know based on the provided data.\" "
    "Do not fabricate."
)

def build_user_prompt(question: str, docs: List[str], metas: List[Dict[str, Any]]) -> str:
    parts = []
    for i, (d, m) in enumerate(zip(docs, metas)):
        src = m.get("source", "unknown")
        cid = m.get("chunk_id", str(i))
        parts.append(f"[Source: {src} | Chunk: {cid}]\n{d}")
    context_block = "\n\n---\n\n".join(parts)
    prompt = f"Context:\n{context_block}\n\nQuestion: {question}\n\nAnswer using only the context."
    return prompt

def generate_answer(question: str, docs: List[str], metas: List[Dict[str, Any]]) -> str:
    settings = get_settings()
    user_prompt = build_user_prompt(question, docs, metas)

    if settings.PROVIDER.lower() == "openai":
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set")
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
        )
        return resp.choices[0].message.content or ""
    elif settings.PROVIDER.lower() == "mistral":
        if not settings.MISTRAL_API_KEY:
            raise RuntimeError("MISTRAL_API_KEY is not set")
        url = settings.MISTRAL_BASE_URL.rstrip("/") + "/v1/chat/completions"
        headers = {"Authorization": f"Bearer {settings.MISTRAL_API_KEY}", "Content-Type": "application/json"}
        payload = {
            "model": settings.MISTRAL_CHAT_MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.0,
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return data.get("choices", [{}])[0].get("message", {}).get("content", "") or ""
    else:
        raise ValueError(f"Unsupported PROVIDER: {settings.PROVIDER}")