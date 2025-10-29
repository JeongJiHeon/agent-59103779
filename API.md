# API 문서 📖

구글 캘린더 AI 에이전트 REST API 상세 문서입니다.

## 기본 정보

- **Base URL**: `http://localhost:8000` (로컬) / `https://api.yourdomain.com` (프로덕션)
- **API 버전**: v1.0.0
- **인증 방식**: JWT Bearer Token
- **Content-Type**: `application/json`

## 인증 (Authentication)

### 회원가입

사용자를 등록합니다.

```
POST /auth/register
```

**Request Body**

```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "full_name": "User Name"
}
```

**Response** (201 Created)

```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "User Name",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### 로그인

액세스 토큰을 발급받습니다.

```
POST /auth/login
```

**Request Body** (Form Data)

```
username=username
password=password123
```

**Response** (200 OK)

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 현재 사용자 정보

인증된 사용자의 정보를 조회합니다.

```
GET /auth/me
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (200 OK)

```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "User Name",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Google Calendar 인증

Google Calendar 인증 URL을 받습니다.

```
GET /auth/google/authorize
```

**Response** (200 OK)

```json
{
  "authorization_url": "https://accounts.google.com/o/oauth2/auth?...",
  "state": "random_state_string"
}
```

### Google OAuth 콜백

Google OAuth 인증 후 콜백 처리 (자동 처리됨)

```
GET /auth/google/callback?code={code}&state={state}
```

## 채팅 (Chat)

### 메시지 전송

AI 에이전트와 대화합니다.

```
POST /chat/message
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Request Body**

```json
{
  "message": "내일 오후 2시에 팀 미팅 일정 추가해줘",
  "session_id": "optional-session-id",
  "stream": false
}
```

**Response** (200 OK)

```json
{
  "message": "✅ 일정이 생성되었습니다!\n제목: 팀 미팅\n시작: 2024-01-02T14:00:00Z\n종료: 2024-01-02T15:00:00Z\n이벤트 ID: abc123",
  "session_id": "session-uuid",
  "metadata": {
    "conversation_id": 1
  }
}
```

### 스트리밍 메시지

AI 에이전트의 응답을 스트리밍으로 받습니다.

```
POST /chat/stream
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Request Body**

```json
{
  "message": "이번주 일정 알려줘",
  "session_id": "optional-session-id"
}
```

**Response** (200 OK, text/plain stream)

```
📅 이번주 일정 (3개):

1. 팀 미팅
   시간: 2024-01-02T14:00:00Z
   ...
```

### 대화 목록 조회

사용자의 모든 대화를 조회합니다.

```
GET /chat/conversations
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (200 OK)

```json
[
  {
    "id": 1,
    "session_id": "session-uuid",
    "title": null,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T01:00:00Z"
  }
]
```

### 대화 메시지 조회

특정 대화의 모든 메시지를 조회합니다.

```
GET /chat/conversations/{session_id}/messages
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (200 OK)

```json
[
  {
    "id": 1,
    "conversation_id": 1,
    "role": "user",
    "content": "내일 일정 알려줘",
    "metadata": null,
    "created_at": "2024-01-01T00:00:00Z"
  },
  {
    "id": 2,
    "conversation_id": 1,
    "role": "assistant",
    "content": "내일 예정된 일정은...",
    "metadata": null,
    "created_at": "2024-01-01T00:00:01Z"
  }
]
```

### 대화 삭제

대화와 모든 메시지를 삭제합니다.

```
DELETE /chat/conversations/{session_id}
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (200 OK)

```json
{
  "message": "Conversation deleted successfully"
}
```

### 대화 메모리 초기화

대화 메모리를 초기화합니다 (데이터베이스는 유지).

```
POST /chat/conversations/{session_id}/clear
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (200 OK)

```json
{
  "message": "Conversation memory cleared"
}
```

## 캘린더 (Calendar)

### 일정 목록 조회

캘린더 일정을 조회합니다.

```
GET /calendar/events?max_results=10&days_ahead=7
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Query Parameters**

- `max_results` (optional): 최대 결과 개수 (기본값: 10)
- `days_ahead` (optional): 앞으로 며칠간의 일정 (기본값: 7)

**Response** (200 OK)

```json
{
  "events": [
    {
      "id": "event123",
      "summary": "팀 미팅",
      "description": "주간 팀 미팅",
      "location": "회의실 A",
      "start": {
        "dateTime": "2024-01-02T14:00:00Z",
        "timeZone": "UTC"
      },
      "end": {
        "dateTime": "2024-01-02T15:00:00Z",
        "timeZone": "UTC"
      }
    }
  ],
  "count": 1
}
```

### 일정 상세 조회

특정 일정의 상세 정보를 조회합니다.

```
GET /calendar/events/{event_id}
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (200 OK)

```json
{
  "id": "event123",
  "summary": "팀 미팅",
  "description": "주간 팀 미팅",
  "location": "회의실 A",
  "start": {
    "dateTime": "2024-01-02T14:00:00Z",
    "timeZone": "UTC"
  },
  "end": {
    "dateTime": "2024-01-02T15:00:00Z",
    "timeZone": "UTC"
  },
  "attendees": [
    {
      "email": "user@example.com",
      "displayName": "User Name"
    }
  ]
}
```

### 일정 생성

새 일정을 생성합니다.

```
POST /calendar/events
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Request Body**

```json
{
  "summary": "프로젝트 회의",
  "description": "프로젝트 진행 상황 논의",
  "location": "회의실 B",
  "start_time": "2024-01-03T10:00:00Z",
  "end_time": "2024-01-03T11:00:00Z",
  "attendees": [
    {
      "email": "colleague@example.com",
      "display_name": "Colleague Name",
      "optional": false
    }
  ],
  "reminders": {
    "useDefault": false,
    "overrides": [
      {
        "method": "email",
        "minutes": 30
      }
    ]
  }
}
```

**Response** (201 Created)

```json
{
  "id": "event456",
  "summary": "프로젝트 회의",
  "description": "프로젝트 진행 상황 논의",
  "location": "회의실 B",
  "start": {
    "dateTime": "2024-01-03T10:00:00Z",
    "timeZone": "UTC"
  },
  "end": {
    "dateTime": "2024-01-03T11:00:00Z",
    "timeZone": "UTC"
  }
}
```

### 일정 수정

기존 일정을 수정합니다.

```
PATCH /calendar/events/{event_id}
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Request Body**

```json
{
  "summary": "프로젝트 회의 (변경)",
  "start_time": "2024-01-03T11:00:00Z",
  "end_time": "2024-01-03T12:00:00Z"
}
```

**Response** (200 OK)

```json
{
  "id": "event456",
  "summary": "프로젝트 회의 (변경)",
  "start": {
    "dateTime": "2024-01-03T11:00:00Z",
    "timeZone": "UTC"
  },
  "end": {
    "dateTime": "2024-01-03T12:00:00Z",
    "timeZone": "UTC"
  }
}
```

### 일정 삭제

일정을 삭제합니다.

```
DELETE /calendar/events/{event_id}
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Response** (204 No Content)

### 일정 검색

키워드로 일정을 검색합니다.

```
GET /calendar/events/search?query=회의&max_results=10
```

**Headers**

```
Authorization: Bearer {access_token}
```

**Query Parameters**

- `query` (required): 검색 키워드
- `max_results` (optional): 최대 결과 개수 (기본값: 10)

**Response** (200 OK)

```json
{
  "events": [
    {
      "id": "event123",
      "summary": "팀 회의",
      "start": {
        "dateTime": "2024-01-02T14:00:00Z"
      }
    }
  ],
  "count": 1,
  "query": "회의"
}
```

## 기타

### 헬스 체크

서버 상태를 확인합니다.

```
GET /health
```

**Response** (200 OK)

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## 에러 응답

모든 에러는 다음 형식으로 반환됩니다:

```json
{
  "detail": "Error message"
}
```

### HTTP 상태 코드

- `200 OK`: 성공
- `201 Created`: 생성 성공
- `204 No Content`: 삭제 성공
- `400 Bad Request`: 잘못된 요청
- `401 Unauthorized`: 인증 실패
- `403 Forbidden`: 권한 없음
- `404 Not Found`: 리소스 없음
- `500 Internal Server Error`: 서버 오류

## 사용 예시

### Python

```python
import requests

# 로그인
response = requests.post(
    "http://localhost:8000/auth/login",
    data={"username": "user", "password": "password123"}
)
token = response.json()["access_token"]

# 메시지 전송
response = requests.post(
    "http://localhost:8000/chat/message",
    headers={"Authorization": f"Bearer {token}"},
    json={"message": "내일 오후 2시에 회의 추가해줘"}
)
print(response.json())
```

### cURL

```bash
# 로그인
TOKEN=$(curl -X POST http://localhost:8000/auth/login \
  -d "username=user&password=password123" | jq -r .access_token)

# 메시지 전송
curl -X POST http://localhost:8000/chat/message \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "내일 일정 알려줘"}'
```

### JavaScript (Fetch API)

```javascript
// 로그인
const loginResponse = await fetch('http://localhost:8000/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: 'username=user&password=password123'
});
const { access_token } = await loginResponse.json();

// 메시지 전송
const chatResponse = await fetch('http://localhost:8000/chat/message', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    message: '오늘 일정 알려줘'
  })
});
const result = await chatResponse.json();
console.log(result);
```

## Rate Limiting

현재 구현된 Rate Limiting은 없지만, 프로덕션 환경에서는 다음을 권장합니다:

- 인증된 사용자: 100 requests/minute
- 미인증 사용자: 10 requests/minute

## 버전 관리

API 버전은 URL 경로에 포함되지 않고, 헤더에서 관리합니다:

```
Accept: application/vnd.calendar-agent.v1+json
```

## 지원

API 사용 중 문제가 발생하면 이슈를 생성해주세요.
