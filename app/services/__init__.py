"""매뉴얼 처리와 검색·답변을 담당하는 서비스 계층."""


class PipelineNotImplementedError(Exception):
    """요청을 처리할 파이프라인이 아직 구현되지 않았음을 알린다."""


class LLMConfigurationError(ValueError):
    """AI 제공자·모델·인증 설정이 누락되었음을 알린다."""


class LLMServiceError(RuntimeError):
    """AI 서비스 호출이나 생성 결과의 계약 위반을 알린다."""


class LLMInputError(ValueError):
    """제공자에서 지원하지 않는 모델이나 전용 옵션 선택을 알린다."""


class SearchServiceError(RuntimeError):
    """검색 저장소나 로컬 검색 모델의 처리 실패를 알린다."""


class ConversationServiceError(RuntimeError):
    """대화 세션이나 성공한 질문·답변을 저장하지 못했음을 알린다."""


class ConversationNotFoundError(ValueError):
    """요청한 대화 세션이 없거나 보관 기간이 지났음을 알린다."""


class RAGInputTooLargeError(ValueError):
    """질문의 필수 입력이 설정한 토큰 한도를 초과했음을 알린다."""


class ManualInputError(ValueError):
    """Markdown 원문의 형식이나 분할할 수 없는 본문을 알린다."""


class ManualConflictError(ValueError):
    """동일한 원문과 메타데이터가 이미 등록되었음을 알린다."""


class ManualStorageError(RuntimeError):
    """매뉴얼 파일·DB·검색 색인을 저장하거나 정리하지 못했음을 알린다."""
