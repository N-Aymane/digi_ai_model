from typing import List, Dict, Any, Tuple
from .vectorstore import query as vs_query

def retrieve(dataset_id: str, question: str, k: int = 5) -> Tuple[List[str], List[Dict[str, Any]]]:
    collection_name = f"dataset_{dataset_id}"
    docs, metas = vs_query(collection_name, question, k=k)
    return docs, metas