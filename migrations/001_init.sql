CREATE TABLE IF NOT EXISTS analysis_requests (
    id BIGSERIAL PRIMARY KEY,
    input_text TEXT NOT NULL,
    result_json JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_analysis_requests_created_at
    ON analysis_requests (created_at DESC);
