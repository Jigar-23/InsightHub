import json
import asyncio
from pathlib import Path
import httpx

from insighthub.config import get_settings

DOCUMENTS_INDEX = "documents"


async def ensure_documents_index() -> None:
    settings = get_settings()
    async with httpx.AsyncClient(timeout=10) as client:
        for attempt in range(1, 31):
            try:
                exists = await client.head(f"{settings.opensearch_url}/{DOCUMENTS_INDEX}")
                if exists.status_code == 404:
                    mapping_path = Path("/app/opensearch/documents-index.json")
                    if not mapping_path.exists():
                        mapping_path = Path(__file__).resolve().parents[2] / "opensearch" / "documents-index.json"
                    mapping = json.loads(mapping_path.read_text()) if mapping_path.exists() else default_mapping()
                    response = await client.put(f"{settings.opensearch_url}/{DOCUMENTS_INDEX}", json=mapping)
                    response.raise_for_status()
                return
            except httpx.HTTPError:
                if attempt == 30:
                    raise
                await asyncio.sleep(2)


async def index_document(document: dict) -> None:
    settings = get_settings()
    payload = {
        "id": str(document["id"]),
        "title": document["title"],
        "content": document["content"],
        "tags": list(document["tags"]),
        "createdAt": document["created_at"].isoformat(),
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.put(f"{settings.opensearch_url}/{DOCUMENTS_INDEX}/_doc/{document['id']}", json=payload)
        response.raise_for_status()


async def search_documents(query: str, tags: list[str], page: int, size: int, fuzzy: bool, sort: str) -> dict:
    settings = get_settings()
    must = [
        {
            "multi_match": {
                "query": query,
                "fields": ["title^3", "title.autocomplete^2", "content", "tags^1.5"],
                "fuzziness": "AUTO" if fuzzy else "0",
            }
        }
    ]
    filters = [{"terms": {"tags": tags}}] if tags else []
    body = {
        "from": (page - 1) * size,
        "size": size,
        "query": {"bool": {"must": must, "filter": filters}},
        "sort": [{"createdAt": {"order": "desc"}}] if sort == "recent" else [{"_score": {"order": "desc"}}],
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(f"{settings.opensearch_url}/{DOCUMENTS_INDEX}/_search", json=body)
        response.raise_for_status()
        return response.json()


def default_mapping() -> dict:
    return {
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "content": {"type": "text"},
                "tags": {"type": "keyword"},
                "createdAt": {"type": "date"},
            }
        }
    }
