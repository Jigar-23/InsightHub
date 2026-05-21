from prometheus_client import Counter, Histogram

DOCUMENT_UPLOADS = Counter("insighthub_document_uploads_total", "Documents uploaded")
SEARCH_REQUESTS = Counter("insighthub_search_requests_total", "Search requests", ["cache"])
SEARCH_LATENCY = Histogram("insighthub_search_latency_seconds", "Search latency")
INDEXING_LATENCY = Histogram("insighthub_indexing_latency_seconds", "Indexing latency")
CACHE_HITS = Counter("insighthub_cache_hits_total", "Search cache hits")

