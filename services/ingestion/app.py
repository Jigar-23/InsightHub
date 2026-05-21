from uuid import UUID

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from insighthub.events import DOCUMENT_UPLOADED, producer
from insighthub.metrics import DOCUMENT_UPLOADS
from insighthub.models import DocumentView, UploadDocumentRequest
from insighthub.repository import create_document, get_document

app = FastAPI(title="InsightHub Ingestion Service", version="0.1.0")
_producer = None


@app.on_event("startup")
async def startup() -> None:
    global _producer
    _producer = await producer()


@app.on_event("shutdown")
async def shutdown() -> None:
    if _producer:
        await _producer.stop()


@app.post("/documents", status_code=201)
async def upload(payload: UploadDocumentRequest):
    doc = await create_document(payload)
    DOCUMENT_UPLOADS.inc()
    await _producer.send_and_wait(DOCUMENT_UPLOADED, {"documentId": str(doc["id"])}, key=str(doc["id"]))
    return {"id": str(doc["id"]), "indexed": doc["indexed"]}


@app.get("/documents/{document_id}", response_model=DocumentView)
async def document(document_id: UUID):
    doc = await get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="document not found")
    return DocumentView(id=doc["id"], title=doc["title"], content=doc["content"], tags=doc["tags"], indexed=doc["indexed"])


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

