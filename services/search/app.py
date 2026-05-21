import json
import time

from fastapi import FastAPI, Query, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
import redis.asyncio as redis

from insighthub.config import get_settings
from insighthub.events import SEARCH_EVENTS, producer
from insighthub.metrics import CACHE_HITS, SEARCH_LATENCY, SEARCH_REQUESTS
from insighthub.models import SearchResponse
from insighthub.opensearch import ensure_documents_index, search_documents
from insighthub.repository import record_search, trending_documents

app = FastAPI(title="InsightHub Search Service", version="0.1.0")
_producer = None
_cache = None


@app.on_event("startup")
async def startup() -> None:
    global _producer, _cache
    _producer = await producer()
    _cache = redis.from_url(get_settings().redis_url, decode_responses=True)
    await ensure_documents_index()


@app.on_event("shutdown")
async def shutdown() -> None:
    if _producer:
        await _producer.stop()
    if _cache:
        await _cache.aclose()


@app.get("/search", response_model=SearchResponse)
async def search(
    q: str = Query(min_length=1),
    userId: str | None = None,
    tags: list[str] = Query(default=[]),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=50),
    fuzzy: bool = True,
    sort: str = Query(default="relevance", pattern="^(relevance|recent)$"),
):
    started = time.monotonic()
    cache_key = f"search:{q}:{','.join(sorted(tags))}:{page}:{size}:{fuzzy}:{sort}"
    cached = await _cache.get(cache_key)
    if cached:
        SEARCH_REQUESTS.labels("hit").inc()
        CACHE_HITS.inc()
        return SearchResponse(**json.loads(cached))

    raw = await search_documents(q, tags, page, size, fuzzy, sort)
    hits = raw["hits"]["hits"]
    results = [
        {
            "id": hit["_source"]["id"],
            "title": hit["_source"]["title"],
            "tags": hit["_source"].get("tags", []),
            "score": hit.get("_score"),
            "snippet": hit["_source"]["content"][:240],
        }
        for hit in hits
    ]
    recs = await trending_documents(limit=5)
    response = {
        "query": q,
        "total": raw["hits"]["total"]["value"],
        "page": page,
        "size": size,
        "results": results,
        "recommendations": [{"id": str(row["id"]), "title": row["title"], "tags": row["tags"], "score": row["score"]} for row in recs],
    }
    latency = time.monotonic() - started
    SEARCH_LATENCY.observe(latency)
    SEARCH_REQUESTS.labels("miss").inc()
    await record_search(q, response["total"], latency * 1000, userId)
    await _producer.send_and_wait(SEARCH_EVENTS, {"query": q, "userId": userId, "resultCount": response["total"]}, key=userId or q)
    await _cache.set(cache_key, json.dumps(response), ex=60)
    return SearchResponse(**response)


@app.get("/autocomplete")
async def autocomplete(q: str = Query(min_length=1)):
    raw = await search_documents(q, [], 1, 5, False, "relevance")
    return [{"id": hit["_source"]["id"], "title": hit["_source"]["title"]} for hit in raw["hits"]["hits"]]


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

