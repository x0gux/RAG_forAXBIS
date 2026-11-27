-- 기존 문서 정보는 보존하고 새 등록에는 파일 외의 메타데이터를 요구하지 않는다.
ALTER TABLE manual_documents
    ALTER COLUMN manufacturer DROP NOT NULL,
    ALTER COLUMN manufacturer DROP DEFAULT,
    ALTER COLUMN equipment_model DROP NOT NULL,
    ALTER COLUMN equipment_model DROP DEFAULT,
    ALTER COLUMN language DROP NOT NULL,
    ALTER COLUMN language DROP DEFAULT;
