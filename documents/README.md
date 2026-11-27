# 문서 관리

최신 문서의 Markdown은 [markdown](markdown/)에, 등록용 청크는 [jsonl](jsonl/)에 모읍니다. 같은 문서의 이전 버전과 본문이 같은 사본은 등록 대상에서 제외합니다. 언어나 내용이 다른 문서는 유지합니다.

- [전체 원본과 처리 내역](markdown/manifest.json): 압축 내부를 포함한 원본 경로, 최신본 선택, 중복·제외·실패 사유.
- [등록 결과](jsonl/import_report.json): 준비한 문서·청크와 PostgreSQL·Qdrant 등록 결과.
- [최종 검증 결과](jsonl/verification.json): DB·벡터 일치, 중복 재등록 검증과 정리 결과.
- [앱 내보내기 연결](application_exports.json): 보안 문서를 읽은 결과와 원본 경로의 연결.

`application_exports`는 Adobe·Office에서 읽은 중간 자료와 OCR 검토 자료입니다. 실제 관리·등록 대상은 `markdown/manifest.json`에서 `selected`인 Markdown입니다. 등록 원본과 검색용 JSONL 사본은 공통 설정의 `manuals_directory`에도 보관합니다.

문서 수정 후 기존 관리 Markdown을 다시 등록할 때는 설정한 가상환경에서 다음 명령을 실행합니다.

```console
python -m scripts.import_documents --register-only
```

원본 폴더부터 다시 변환하려면 `python -m scripts.import_documents`를 사용합니다. 이 명령은 원본과 앱 내보내기 자료를 기준으로 관리 Markdown을 갱신합니다. 설정과 자세한 실행 방법은 [프로젝트 README](../README.md)를 참고합니다.
