from uuid import UUID
from pydantic import BaseModel, Field


class UploadDocumentRequest(BaseModel):
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)


class DocumentView(BaseModel):
    id: UUID
    title: str
    content: str
    tags: list[str]
    indexed: bool


class SearchResponse(BaseModel):
    query: str
    total: int
    page: int
    size: int
    results: list[dict]
    recommendations: list[dict] = []


class ActivityRequest(BaseModel):
    userId: str = Field(min_length=1)
    documentId: UUID
    query: str | None = None
    action: str = Field(pattern="^(click|favorite)$")

