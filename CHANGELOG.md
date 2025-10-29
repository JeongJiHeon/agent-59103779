# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-01-01

### Added
- 초기 프로젝트 릴리스
- LangChain 기반 AI 에이전트 구현
- Google Calendar API 통합
- FastAPI REST API 서버
- JWT 기반 인증 시스템
- PostgreSQL 데이터베이스 연동
- ChromaDB 벡터 데이터베이스 통합
- RAG (Retrieval Augmented Generation) 구현
- 대화 메모리 관리 (Buffer, Summary, Window)
- 자연어 시간 파싱
- 일정 충돌 감지
- 스트리밍 응답 지원
- Docker 및 Docker Compose 설정
- 포괄적인 테스트 스위트
- API 문서화 (Swagger/ReDoc)
- 배포 가이드
- 한국어 프롬프트 및 응답

### Features
- **AI Agent Tools**:
  - 일정 생성 (create_calendar_event)
  - 일정 조회 (list_calendar_events)
  - 일정 검색 (search_calendar_events)
  - 일정 수정 (update_calendar_event)
  - 일정 삭제 (delete_calendar_event)
  - 일정 상세 조회 (get_calendar_event)

- **API Endpoints**:
  - `/auth/*` - 인증 관련
  - `/chat/*` - AI 에이전트 대화
  - `/calendar/*` - 직접 캘린더 조작
  - `/health` - 헬스 체크

- **Database Models**:
  - User - 사용자 정보
  - Conversation - 대화 세션
  - Message - 메시지 기록
  - CalendarEvent - 캘린더 이벤트 캐시

### Technical Stack
- Python 3.9+
- FastAPI 0.109.0
- LangChain 0.1.4
- OpenAI GPT-4
- ChromaDB 0.4.22
- PostgreSQL 15
- Docker & Docker Compose
- Alembic (Database Migrations)
- Pytest (Testing)

### Documentation
- README.md - 프로젝트 개요 및 시작 가이드
- API.md - 상세 API 문서
- DEPLOYMENT.md - 배포 가이드
- CHANGELOG.md - 변경 이력

## [Unreleased]

### Planned
- 웹 UI 프론트엔드
- 모바일 앱 지원
- 다중 캘린더 지원
- 음성 인터페이스
- 일정 분석 및 인사이트
- 이메일/슬랙 알림
- 다국어 지원 확대
- 성능 최적화
- 캐싱 레이어 추가
- Rate Limiting 구현
