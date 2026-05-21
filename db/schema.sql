CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS document (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  tags TEXT[] NOT NULL DEFAULT '{}',
  indexed BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS user_activity (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id TEXT NOT NULL,
  document_id UUID REFERENCES document(id) ON DELETE CASCADE,
  query TEXT,
  action TEXT NOT NULL CHECK (action IN ('search', 'click', 'favorite')),
  timestamp TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS search_analytics (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  query TEXT NOT NULL,
  result_count INTEGER NOT NULL,
  latency_ms NUMERIC NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_document_created_at ON document(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_document_tags ON document USING gin(tags);
CREATE INDEX IF NOT EXISTS idx_activity_user ON user_activity(user_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_activity_document ON user_activity(document_id);
CREATE INDEX IF NOT EXISTS idx_search_query ON search_analytics(query);

