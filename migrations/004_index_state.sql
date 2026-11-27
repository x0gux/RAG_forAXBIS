-- 검증을 마친 검색 색인 세대와 문서별 활성 JSONL 경로를 보관한다.
ALTER TABLE manual_documents ADD COLUMN IF NOT EXISTS index_jsonl_path TEXT;

CREATE TABLE IF NOT EXISTS manual_index_state (
    collection_key TEXT PRIMARY KEY,
    signature TEXT NOT NULL,
    active_collection TEXT NOT NULL,
    checked_at TIMESTAMPTZ NOT NULL
);
