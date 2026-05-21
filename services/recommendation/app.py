from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from insighthub.events import USER_CLICKS, producer
from insighthub.models import ActivityRequest
from insighthub.repository import recommendations_for_user, record_activity, trending_documents

app = FastAPI(title="InsightHub Recommendation Service", version="0.1.0")
_producer = None


@app.on_event("startup")
async def startup() -> None:
    global _producer
    _producer = await producer()


@app.on_event("shutdown")
async def shutdown() -> None:
    if _producer:
        await _producer.stop()


@app.post("/activity", status_code=202)
async def activity(payload: ActivityRequest):
    await record_activity(payload.userId, payload.documentId, payload.action, payload.query)
    await _producer.send_and_wait(
        USER_CLICKS,
        {"userId": payload.userId, "documentId": str(payload.documentId), "action": payload.action, "query": payload.query},
        key=payload.userId,
    )
    return {"accepted": True}


@app.get("/recommendations/{user_id}")
async def recommendations(user_id: str, limit: int = 10):
    personal = await recommendations_for_user(user_id, limit)
    if personal:
        return [{"id": str(row["id"]), "title": row["title"], "tags": row["tags"], "score": row["score"]} for row in personal]
    rows = await trending_documents(limit)
    return [{"id": str(row["id"]), "title": row["title"], "tags": row["tags"], "score": row["score"]} for row in rows]


@app.get("/trending")
async def trending(limit: int = 10):
    rows = await trending_documents(limit)
    return [{"id": str(row["id"]), "title": row["title"], "tags": row["tags"], "score": row["score"]} for row in rows]


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

