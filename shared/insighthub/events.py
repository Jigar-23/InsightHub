import json
import asyncio
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from insighthub.config import get_settings

DOCUMENT_UPLOADED = "document-uploaded"
DOCUMENT_INDEXED = "document-indexed"
SEARCH_EVENTS = "search-events"
USER_CLICKS = "user-clicks"
RECOMMENDATION_EVENTS = "recommendation-events"


async def producer() -> AIOKafkaProducer:
    client = AIOKafkaProducer(
        bootstrap_servers=get_settings().kafka_bootstrap_servers,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        key_serializer=lambda value: str(value).encode("utf-8") if value is not None else None,
    )
    return await _start_with_retry(client)


async def consumer(*topics: str, group_id: str) -> AIOKafkaConsumer:
    client = AIOKafkaConsumer(
        *topics,
        bootstrap_servers=get_settings().kafka_bootstrap_servers,
        group_id=group_id,
        enable_auto_commit=False,
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    )
    return await _start_with_retry(client)


async def _start_with_retry(client, attempts: int = 30, delay: float = 2.0):
    for attempt in range(1, attempts + 1):
        try:
            await client.start()
            return client
        except Exception:
            if attempt == attempts:
                raise
            await asyncio.sleep(delay)
    return client
