-- 대화별 행 잠금과 만료 처리를 위한 서버 세션을 저장한다.
CREATE TABLE IF NOT EXISTS conversation_sessions (
    session_id UUID PRIMARY KEY,
    history JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS conversation_sessions_updated_at_idx
    ON conversation_sessions (updated_at);
