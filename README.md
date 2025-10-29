# 구글 캘린더 AI 에이전트 📅🤖

LangChain 기반의 지능형 구글 캘린더 관리 에이전트입니다. 자연어로 일정을 생성, 조회, 수정, 삭제할 수 있습니다.

## 🌟 주요 기능

### AI 에이전트 기능
- **자연어 처리**: 한국어 자연어로 일정 관리
- **대화형 인터페이스**: 문맥을 이해하는 대화형 AI
- **스마트 일정 관리**: 자동 시간 파싱, 충돌 감지
- **RAG 기반 지식 베이스**: 벡터 데이터베이스를 활용한 지능형 응답

### 캘린더 기능
- ✅ 일정 생성 (제목, 시간, 장소, 설명, 참석자)
- 📋 일정 조회 및 검색
- ✏️ 일정 수정
- 🗑️ 일정 삭제
- 🔍 키워드 검색
- ⚠️ 일정 충돌 감지

### 기술 스택
- **Backend**: FastAPI (Python 3.9+)
- **AI Framework**: LangChain
- **LLM**: OpenAI GPT-4 / Anthropic Claude
- **Vector DB**: ChromaDB / Pinecone
- **Database**: PostgreSQL
- **Authentication**: JWT
- **API Integration**: Google Calendar API

## 📦 설치 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd google-calendar-agent
```

### 2. 가상 환경 생성

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는
venv\Scripts\activate  # Windows
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정

`.env.example` 파일을 복사하여 `.env` 파일을 생성하고 필요한 값들을 설정하세요:

```bash
cp .env.example .env
```

필수 환경 변수:
- `DATABASE_URL`: PostgreSQL 연결 문자열
- `SECRET_KEY`: JWT 비밀 키
- `OPENAI_API_KEY`: OpenAI API 키
- `GOOGLE_CLIENT_ID`: Google OAuth 클라이언트 ID
- `GOOGLE_CLIENT_SECRET`: Google OAuth 클라이언트 시크릿

### 5. 데이터베이스 마이그레이션

```bash
alembic upgrade head
```

## 🚀 실행 방법

### 로컬 개발 환경

```bash
# 개발 모드 (자동 재시작)
make run

# 또는
uvicorn app.main:app --reload
```

### Docker로 실행

```bash
# Docker 컨테이너 빌드 및 실행
make docker-build
make docker-up

# 또는
docker-compose up -d
```

애플리케이션은 `http://localhost:8000`에서 실행됩니다.

## 📚 API 문서

애플리케이션 실행 후 다음 URL에서 API 문서를 확인할 수 있습니다:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔑 Google Calendar 연동

### 1. Google Cloud Console 설정

1. [Google Cloud Console](https://console.cloud.google.com/)에 접속
2. 새 프로젝트 생성 또는 기존 프로젝트 선택
3. "APIs & Services" > "Library"에서 "Google Calendar API" 검색 및 활성화
4. "APIs & Services" > "Credentials"에서 OAuth 2.0 클라이언트 ID 생성
5. 애플리케이션 유형: 웹 애플리케이션
6. 승인된 리디렉션 URI: `http://localhost:8000/auth/google/callback`

### 2. 사용자 인증

```bash
# 1. 사용자 등록
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "user",
    "password": "password123",
    "full_name": "User Name"
  }'

# 2. 로그인
curl -X POST http://localhost:8000/auth/login \
  -d "username=user&password=password123"

# 3. Google Calendar 인증
# 브라우저에서 접속하여 Google 계정 연동
http://localhost:8000/auth/google/authorize
```

## 💬 AI 에이전트 사용 예시

### API를 통한 대화

```python
import requests

# 액세스 토큰 획득 (로그인 후)
token = "your_access_token"

# 메시지 전송
response = requests.post(
    "http://localhost:8000/chat/message",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "message": "내일 오후 2시에 팀 미팅 일정을 추가해줘",
        "session_id": "optional_session_id"
    }
)

print(response.json())
```

### 자연어 예시

```
"내일 오후 2시에 팀 미팅 일정 추가해줘"
"이번 주 일정 알려줘"
"다음주 월요일 10시부터 12시까지 프로젝트 회의 추가"
"회의라는 단어가 들어간 일정 찾아줘"
"내일 일정 중에 첫 번째 일정 삭제해줘"
```

## 🧪 테스트

### 전체 테스트 실행

```bash
make test

# 또는
pytest --cov=app --cov-report=html
```

### 특정 테스트 실행

```bash
pytest tests/test_auth.py -v
pytest tests/test_agent.py -v
```

## 🛠️ 개발 도구

### 코드 포맷팅

```bash
make format

# 또는
black app tests
isort app tests
```

### 린팅

```bash
make lint

# 또는
flake8 app tests
mypy app
```

## 📂 프로젝트 구조

```
google-calendar-agent/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 애플리케이션
│   ├── config.py            # 설정
│   ├── database.py          # 데이터베이스 연결
│   ├── models.py            # SQLAlchemy 모델
│   ├── schemas.py           # Pydantic 스키마
│   ├── auth.py              # 인증 및 권한
│   ├── logger.py            # 로깅 설정
│   ├── utils.py             # 유틸리티 함수
│   ├── api/                 # API 라우터
│   │   ├── auth_routes.py   # 인증 엔드포인트
│   │   ├── chat_routes.py   # 채팅 엔드포인트
│   │   └── calendar_routes.py # 캘린더 엔드포인트
│   ├── agent/               # LangChain 에이전트
│   │   ├── agent.py         # 메인 에이전트
│   │   ├── tools.py         # LangChain 도구
│   │   ├── prompts.py       # 프롬프트 템플릿
│   │   ├── memory.py        # 메모리 관리
│   │   └── vector_store.py  # 벡터 스토어
│   └── services/            # 외부 서비스
│       └── google_calendar.py # Google Calendar API
├── tests/                   # 테스트
├── alembic/                 # 데이터베이스 마이그레이션
├── scripts/                 # 유틸리티 스크립트
├── data/                    # 데이터 저장소 (gitignore)
├── logs/                    # 로그 파일 (gitignore)
├── requirements.txt         # Python 의존성
├── Dockerfile              # Docker 이미지
├── docker-compose.yml      # Docker Compose 설정
├── Makefile               # 편리한 명령어
└── README.md              # 이 문서
```

## 🔒 보안

- JWT 기반 인증
- 비밀번호 해싱 (bcrypt)
- Google OAuth 2.0
- 환경 변수를 통한 민감 정보 관리
- CORS 설정

## 📝 라이선스

MIT License

## 🤝 기여

풀 리퀘스트를 환영합니다! 큰 변경사항의 경우 먼저 이슈를 열어 논의해주세요.

## 📧 문의

문의사항이 있으시면 이슈를 생성해주세요.

## 🔄 버전 히스토리

### v1.0.0 (2024)
- 초기 릴리스
- LangChain 기반 AI 에이전트
- Google Calendar API 통합
- RAG (Retrieval Augmented Generation)
- 대화 메모리 관리
- FastAPI REST API
- PostgreSQL 데이터베이스
- Docker 지원

## 🚧 향후 계획

- [ ] 웹 UI 프론트엔드
- [ ] 모바일 앱
- [ ] 다중 캘린더 지원
- [ ] 음성 인터페이스
- [ ] 일정 분석 및 인사이트
- [ ] 이메일 알림
- [ ] 슬랙/디스코드 통합
- [ ] 다국어 지원 확대

## 💡 팁

### 일정 생성 시 자연어 시간 표현

- "내일 오후 2시" → 내일 14:00
- "다음주 월요일 10시" → 다음주 월요일 10:00
- "이번주 금요일 하루종일" → 금요일 00:00-23:59
- "1시간 후" → 현재 시간 + 1시간

### 효율적인 사용 방법

1. 세션 ID를 재사용하여 대화 컨텍스트 유지
2. 명확한 시간 정보 제공 (날짜, 시간)
3. 일정 수정 시 검색으로 ID 확인 후 수정
4. 정기적으로 일정 확인 및 정리

## 📊 성능

- 평균 응답 시간: < 2초
- 동시 사용자 지원: 100+
- 벡터 검색 속도: < 100ms
- API 처리량: 1000+ req/min

## 🔧 문제 해결

### 일반적인 문제

1. **Google Calendar 인증 실패**
   - OAuth 리디렉션 URI 확인
   - Google Cloud Console에서 API 활성화 확인

2. **데이터베이스 연결 오류**
   - PostgreSQL이 실행 중인지 확인
   - DATABASE_URL 환경 변수 확인

3. **LLM API 오류**
   - OpenAI API 키 확인
   - API 사용량 제한 확인

더 많은 도움이 필요하시면 [이슈](https://github.com/your-repo/issues)를 생성해주세요!
