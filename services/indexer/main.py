import asyncio
import time
from uuid import UUID

import structlog

from insighthub.events import DOCUMENT_INDEXED, DOCUMENT_UPLOADED, consumer, producer
from insighthub.logging import configure_logging
from insighthub.metrics import INDEXING_LATENCY
from insighthub.opensearch import ensure_documents_index, index_document
from insighthub.repository import get_document, mark_indexed

log = structlog.get_logger()


async def main() -> None:
    configure_logging()
    await ensure_documents_index()
    kafka = await producer()
    stream = await consumer(DOCUMENT_UPLOADED, group_id="indexers")
    try:
        async for msg in stream:
            started = time.monotonic()
            document_id = UUID(msg.value["documentId"])
            doc = await get_document(document_id)
            if doc:
                await index_document(doc)
                await mark_indexed(document_id)
                await kafka.send_and_wait(DOCUMENT_INDEXED, {"documentId": str(document_id)}, key=str(document_id))
                INDEXING_LATENCY.observe(time.monotonic() - started)
                log.info("document_indexed", documentId=str(document_id))
            await stream.commit()
    finally:
        await stream.stop()
        await kafka.stop()


if __name__ == "__main__":
    asyncio.run(main())

