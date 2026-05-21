# InsightHub

Real-time search and recommendation engine using OpenSearch, Kafka, Redis, and PostgreSQL.

This is the portfolio project for: **"I build modern scalable search and recommendation infrastructure."**

## What Was Built

InsightHub lets users upload documents, index them asynchronously, search with keyword/fuzzy/filter/sort support, cache hot queries, record user activity, and generate recommendations from behavior.

Implemented pieces:

- Ingestion service for document upload.
- Indexer service that consumes Kafka and writes to OpenSearch.
- Search service with full-text search, filtering, pagination, fuzzy search, autocomplete, Redis caching, and analytics.
- Recommendation service for clicks/favorites and personalized/trending recommendations.
- PostgreSQL schema for documents, user activity, and search analytics.
- OpenSearch document index mapping with autocomplete support.
- Kafka topics for ingestion, indexing, searches, clicks, and recommendation events.
- Redis cache for hot search queries.
- Prometheus metrics.
- Grafana + Prometheus Docker services.
- k6 load-test script.
- Docker Compose stack that runs the full system.

## Architecture

```text
Client
  |
  | upload document
  v
Ingestion Service
  |-- writes document metadata --> PostgreSQL
  |-- publishes document-uploaded --> Kafka

Indexer
  |-- consumes document-uploaded
  |-- reads canonical document from PostgreSQL
  |-- writes searchable document --> OpenSearch
  |-- marks document indexed

Search Service
  |-- checks Redis hot-query cache
  |-- searches OpenSearch
  |-- writes analytics to PostgreSQL
  |-- publishes search-events

Recommendation Service
  |-- records clicks/favorites
  |-- returns personalized recommendations
  |-- falls back to trending documents

Prometheus -> scrapes metrics
Grafana -> dashboard-ready monitoring
```

## Tech Stack

- Python 3.11
- FastAPI
- PostgreSQL 16
- Redis 7
- Apache Kafka 3.7.0
- OpenSearch 2.14.0
- aiokafka
- asyncpg
- httpx
- Prometheus
- Grafana
- Docker Desktop / Docker Compose
- k6

## Folder Structure

```text
InsightHub/
  services/
    ingestion/
    indexer/
    search/
    recommendation/
  shared/insighthub/
    config.py
    db.py
    events.py
    metrics.py
    models.py
    opensearch.py
    repository.py
  db/schema.sql
  opensearch/documents-index.json
  prometheus/prometheus.yml
  grafana/provisioning/datasources/prometheus.yml
  k6/search.js
  docker-compose.yml
  Dockerfile
  Makefile
```

## Services

- `ingestion`: accepts document uploads, stores metadata, publishes `document-uploaded`.
- `indexer`: consumes `document-uploaded`, indexes into OpenSearch, marks documents indexed.
- `search`: exposes search/autocomplete, uses Redis cache, records analytics.
- `recommendation`: records user clicks/favorites and returns personalized/trending documents.
- `postgres`: canonical metadata and analytics store.
- `redis`: hot-query cache.
- `kafka`: event pipeline.
- `opensearch`: full-text search index.
- `prometheus`: metrics collection.
- `grafana`: dashboard UI.

## API

Upload document:

```bash
curl -sS -X POST http://localhost:8100/documents \
  -H 'content-type: application/json' \
  -d '{"title":"Kafka retries for distributed systems","content":"Kafka consumer groups, Redis cache, OpenSearch ranking, and retry queues for scalable distributed systems.","tags":["kafka","redis","distributed-systems"]}'
```

Example response:

```json
{"id":"362a78b2-ffca-40be-8472-eafba5b823e0","indexed":false}
```

Search:

```bash
curl -sS 'http://localhost:8101/search?q=kafka%20distributed%20systems&tags=kafka&page=1&size=10&fuzzy=true'
```

Autocomplete:

```bash
curl -sS 'http://localhost:8101/autocomplete?q=kaf'
```

Record user activity:

```bash
curl -sS -X POST http://localhost:8102/activity \
  -H 'content-type: application/json' \
  -d '{"userId":"u1","documentId":"362a78b2-ffca-40be-8472-eafba5b823e0","action":"click","query":"kafka"}'
```

Get recommendations:

```bash
curl -sS http://localhost:8102/recommendations/u1
```

Health:

```bash
curl -sS http://localhost:8100/health
curl -sS http://localhost:8101/health
curl -sS http://localhost:8102/health
curl -sS http://localhost:9200
```

## Search Features

Implemented:

- Full-text keyword search.
- BM25 ranking through OpenSearch.
- Title boosting with `title^3`.
- Tag boosting with `tags^1.5`.
- Fuzzy matching with `AUTO`.
- Tag filtering.
- Pagination.
- Recent/relevance sorting.
- Autocomplete using edge n-gram mapping.
- Redis cache for hot queries.

Redis cache key includes:

```text
query + tags + page + size + fuzzy + sort
```

Cache TTL:

```text
60 seconds
```

## Recommendation Features

Implemented:

- Track user `click` and `favorite` events.
- Extract tags from documents a user interacted with.
- Recommend unseen documents with overlapping tags.
- Fall back to trending documents for cold-start users.
- Trending is based on recent click/favorite activity.

Future extensions:

- Embeddings for semantic similarity.
- OpenSearch k-NN vector search.
- Hybrid ranking that blends BM25, recency, popularity, and personalization.
- Collaborative filtering from user-document interaction matrices.

## Kafka Topics

```text
document-uploaded
document-indexed
search-events
user-clicks
recommendation-events
```

Partitioning strategy:

- Document events: key by `documentId`.
- User activity: key by `userId`.
- Search events: key by `userId` when available, otherwise query string.

## PostgreSQL Design

Tables:

- `document`: canonical document metadata and content.
- `user_activity`: clicks, favorites, searches.
- `search_analytics`: query latency and result count.

Indexes:

- `idx_document_created_at`
- `idx_document_tags`
- `idx_activity_user`
- `idx_activity_document`
- `idx_search_query`

PostgreSQL remains the source of truth. OpenSearch is a derived search index that can be rebuilt from PostgreSQL.

## OpenSearch Design

Index:

```text
documents
```

Fields:

- `id`: keyword
- `title`: text + keyword + autocomplete subfield
- `content`: text
- `tags`: keyword
- `createdAt`: date

The mapping lives in:

```text
opensearch/documents-index.json
```

## Observability

Metrics include:

- `insighthub_document_uploads_total`
- `insighthub_search_requests_total`
- `insighthub_search_latency_seconds`
- `insighthub_indexing_latency_seconds`
- `insighthub_cache_hits_total`

Metrics endpoints:

```text
http://localhost:8100/metrics
http://localhost:8101/metrics
http://localhost:8102/metrics
```

## Run Locally

Prerequisites installed during setup:

- Homebrew
- Docker Desktop
- k6

Start:

```bash
cd "/Users/jigar/Documents/New project/InsightHub"
docker compose up -d --build
```

Check containers:

```bash
docker compose ps
```

Open:

- Ingestion docs: `http://localhost:8100/docs`
- Search docs: `http://localhost:8101/docs`
- Recommendation docs: `http://localhost:8102/docs`
- OpenSearch: `http://localhost:9200`
- Prometheus: `http://localhost:9190`
- Grafana: `http://localhost:3100`

Stop:

```bash
docker compose down
```

## Verified Demo

This project was run end-to-end after Docker installation.

Uploaded document:

```text
362a78b2-ffca-40be-8472-eafba5b823e0
```

Search command:

```bash
curl -sS 'http://localhost:8101/search?q=kafka%20distributed%20systems&tags=kafka&page=1&size=10&fuzzy=true'
```

Verified response included:

```json
{
  "total": 1,
  "results": [
    {
      "id": "362a78b2-ffca-40be-8472-eafba5b823e0",
      "title": "Kafka retries for distributed systems",
      "tags": ["kafka", "redis", "distributed-systems"]
    }
  ]
}
```

Recommendation activity was also verified:

```json
{"accepted":true}
```

Recommendation response:

```json
[
  {
    "id": "362a78b2-ffca-40be-8472-eafba5b823e0",
    "title": "Kafka retries for distributed systems",
    "tags": ["kafka", "redis", "distributed-systems"],
    "score": 1
  }
]
```

## Load Test

```bash
cd "/Users/jigar/Documents/New project/InsightHub"
k6 run k6/search.js
```

Target:

```text
10k searches/minute
```

Track:

- average search latency
- p95 search latency
- cache hit ratio
- indexing throughput
- OpenSearch CPU/memory
- search throughput

## Fixes Made During Setup

- Installed Homebrew.
- Installed Docker Desktop.
- Installed k6.
- Replaced unavailable `bitnami/kafka:3.7` with `apache/kafka:3.7.0`.
- Updated Kafka KRaft environment variables for the Apache Kafka image.
- Added Kafka producer/consumer startup retry logic.
- Fixed OpenSearch 2.14 startup by using `DISABLE_SECURITY_PLUGIN=true`.
- Added OpenSearch readiness retry logic so search/indexer survive OpenSearch warmup.
- Verified document upload, async indexing, search, and recommendation flow.

## Troubleshooting

If `docker` is not found in a new terminal:

```bash
eval "$(/opt/homebrew/bin/brew shellenv)"
```

If OpenSearch is not ready yet, wait 30-60 seconds and retry:

```bash
curl -sS http://localhost:9200
```

If search returns no results immediately after upload, wait briefly for the indexer:

```bash
docker compose logs -f indexer
```

If ports conflict:

- InsightHub uses `8100`, `8101`, `8102`, `5542`, `6380`, `9192`, `9200`, `9190`, `3100`.
- Stop conflicting services or edit `docker-compose.yml`.

## Scaling Discussion

- Scale search services horizontally behind a load balancer.
- Scale indexers with Kafka consumer groups.
- Add OpenSearch shards and replicas as document count grows.
- Cache hot queries in Redis to protect OpenSearch during traffic spikes.
- Rebuild OpenSearch from PostgreSQL after mapping changes.
- Use DLQs for malformed documents or indexing failures.
- Store embeddings and use vector search for semantic recommendations.
- Add rate limiting for search traffic.

## Interview Talking Points

- Inverted index: maps terms to documents for fast keyword lookup.
- BM25: ranks documents using term frequency, inverse document frequency, and document length normalization.
- Fuzzy search: tolerates typos using edit distance.
- OpenSearch: distributed full-text search, aggregations, filters, and vector search support.
- Kafka: decouples ingestion from indexing and allows replay.
- Redis cache: protects OpenSearch from repeated hot queries.
- Cold start: use trending/content-based recommendations until user behavior exists.
- PostgreSQL as source of truth: search indexes can be rebuilt if OpenSearch is lost.

