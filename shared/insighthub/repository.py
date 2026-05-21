from uuid import UUID

from insighthub.db import transaction
from insighthub.models import UploadDocumentRequest


async def create_document(payload: UploadDocumentRequest) -> dict:
    async with transaction() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO document(title, content, tags)
            VALUES($1, $2, $3)
            RETURNING id, title, content, tags, indexed, created_at
            """,
            payload.title,
            payload.content,
            payload.tags,
        )
        return dict(row)


async def get_document(document_id: UUID) -> dict | None:
    async with transaction() as conn:
        row = await conn.fetchrow(
            "SELECT id, title, content, tags, indexed, created_at FROM document WHERE id=$1",
            document_id,
        )
        return dict(row) if row else None


async def mark_indexed(document_id: UUID) -> None:
    async with transaction() as conn:
        await conn.execute("UPDATE document SET indexed=true, updated_at=now() WHERE id=$1", document_id)


async def record_search(query: str, result_count: int, latency_ms: float, user_id: str | None = None) -> None:
    async with transaction() as conn:
        await conn.execute(
            "INSERT INTO search_analytics(query, result_count, latency_ms) VALUES($1, $2, $3)",
            query,
            result_count,
            latency_ms,
        )
        if user_id:
            await conn.execute(
                "INSERT INTO user_activity(user_id, query, action) VALUES($1, $2, 'search')",
                user_id,
                query,
            )


async def record_activity(user_id: str, document_id: UUID, action: str, query: str | None = None) -> None:
    async with transaction() as conn:
        await conn.execute(
            "INSERT INTO user_activity(user_id, document_id, query, action) VALUES($1, $2, $3, $4)",
            user_id,
            document_id,
            query,
            action,
        )


async def trending_documents(limit: int = 10) -> list[dict]:
    async with transaction() as conn:
        rows = await conn.fetch(
            """
            SELECT d.id, d.title, d.tags, count(a.id) AS score
            FROM document d
            LEFT JOIN user_activity a ON a.document_id=d.id AND a.timestamp > now() - interval '7 days'
            GROUP BY d.id
            ORDER BY score DESC, d.created_at DESC
            LIMIT $1
            """,
            limit,
        )
        return [dict(row) for row in rows]


async def recommendations_for_user(user_id: str, limit: int = 10) -> list[dict]:
    async with transaction() as conn:
        rows = await conn.fetch(
            """
            WITH user_tags AS (
              SELECT unnest(d.tags) AS tag
              FROM user_activity a
              JOIN document d ON d.id=a.document_id
              WHERE a.user_id=$1 AND a.action IN ('click', 'favorite')
            )
            SELECT d.id, d.title, d.tags, count(ut.tag) AS score
            FROM document d
            JOIN user_tags ut ON ut.tag = ANY(d.tags)
            WHERE NOT EXISTS (
              SELECT 1 FROM user_activity seen WHERE seen.user_id=$1 AND seen.document_id=d.id
            )
            GROUP BY d.id
            ORDER BY score DESC, d.created_at DESC
            LIMIT $2
            """,
            user_id,
            limit,
        )
        return [dict(row) for row in rows]

