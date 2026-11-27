-- 원본 Markdown의 문서 정보와 JSONL 청크를 함께 저장한다.
CREATE TABLE IF NOT EXISTS manual_documents (
    manual_id UUID PRIMARY KEY,
    title TEXT NOT NULL,
    manufacturer TEXT NOT NULL,
    equipment_model TEXT NOT NULL,
    language TEXT NOT NULL,
    source_filename TEXT NOT NULL,
    document_hash CHAR(64) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS manual_chunks (
    chunk_id UUID PRIMARY KEY,
    manual_id UUID NOT NULL REFERENCES manual_documents (manual_id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL CHECK (chunk_index >= 0),
    payload JSONB NOT NULL,
    UNIQUE (manual_id, chunk_index)
);
