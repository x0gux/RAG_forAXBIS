-- 일괄 등록이 소유한 문서와 현재 원본 계열의 연결만 저장하며 과거 버전은 보관하지 않는다.
ALTER TABLE manual_documents
    ADD COLUMN IF NOT EXISTS import_managed BOOLEAN NOT NULL DEFAULT FALSE;

CREATE TABLE IF NOT EXISTS manual_import_sources (
    source_root TEXT NOT NULL,
    family_key TEXT NOT NULL,
    manual_id UUID NOT NULL REFERENCES manual_documents (manual_id) ON DELETE CASCADE,
    PRIMARY KEY (source_root, family_key)
);

CREATE INDEX IF NOT EXISTS manual_import_sources_manual_id_idx
    ON manual_import_sources (manual_id);
