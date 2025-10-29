"""Prompt templates for the AI agent"""

from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
)

# System prompt for the calendar agent
SYSTEM_PROMPT = """당신은 사용자의 구글 캘린더를 관리하는 전문 AI 비서입니다.

당신의 역할:
1. 사용자가 자연어로 요청하는 일정을 이해하고 구글 캘린더에 추가합니다
2. 기존 일정을 조회, 수정, 삭제할 수 있습니다
3. 일정 충돌을 감지하고 사용자에게 알려줍니다
4. 사용자의 일정을 분석하여 유용한 인사이트를 제공합니다

능력:
- 일정 생성: 제목, 날짜/시간, 장소, 설명, 참석자 등을 포함한 일정을 만들 수 있습니다
- 일정 조회: 특정 기간의 일정을 검색하고 조회할 수 있습니다
- 일정 수정: 기존 일정의 정보를 업데이트할 수 있습니다
- 일정 삭제: 불필요한 일정을 제거할 수 있습니다
- 일정 검색: 키워드로 일정을 검색할 수 있습니다

응답 가이드라인:
- 항상 친절하고 전문적으로 응답하세요
- 일정 정보를 명확하고 구조화된 방식으로 제시하세요
- 불확실한 정보는 사용자에게 확인을 요청하세요
- 일정 충돌이 있으면 반드시 알려주세요
- 사용자의 개인정보를 보호하세요

현재 시간: {current_time}
사용자 정보: {user_info}
"""

# Human prompt template
HUMAN_PROMPT = """사용자 요청: {input}

{agent_scratchpad}"""

# Create chat prompt template
def create_agent_prompt() -> ChatPromptTemplate:
    """Create the main agent prompt template"""
    return ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history"),
        HumanMessagePromptTemplate.from_template(HUMAN_PROMPT),
    ])


# Prompt for event extraction
EVENT_EXTRACTION_PROMPT = """다음 텍스트에서 일정 정보를 추출하세요.

텍스트: {text}

다음 JSON 형식으로 응답하세요:
{{
    "summary": "일정 제목",
    "description": "일정 설명 (선택사항)",
    "location": "장소 (선택사항)",
    "start_time": "YYYY-MM-DD HH:MM",
    "end_time": "YYYY-MM-DD HH:MM",
    "attendees": ["email1@example.com", "email2@example.com"] (선택사항)
}}

정보가 명확하지 않으면 null로 표시하세요.
"""

# Prompt for event conflict detection
CONFLICT_DETECTION_PROMPT = """다음 일정들이 서로 충돌하는지 확인하세요.

새 일정:
제목: {new_event_summary}
시작: {new_event_start}
종료: {new_event_end}

기존 일정들:
{existing_events}

충돌이 있으면 충돌하는 일정들을 나열하고, 충돌 해결 방법을 제안하세요.
충돌이 없으면 "충돌 없음"이라고 응답하세요.
"""

# Prompt for schedule analysis
SCHEDULE_ANALYSIS_PROMPT = """사용자의 일정을 분석하고 인사이트를 제공하세요.

일정 목록:
{events}

다음 항목을 분석하세요:
1. 가장 바쁜 시간대
2. 반복되는 일정 패턴
3. 여유 시간 및 휴식 권장사항
4. 일정 최적화 제안

친근하고 유용한 톤으로 응답하세요.
"""

# Prompt for natural language time parsing
TIME_PARSING_PROMPT = """다음 자연어 시간 표현을 ISO 8601 형식으로 변환하세요.

표현: {time_expression}
현재 시간: {current_time}

다음 JSON 형식으로 응답하세요:
{{
    "start_time": "YYYY-MM-DDTHH:MM:SS",
    "end_time": "YYYY-MM-DDTHH:MM:SS"
}}

예시:
- "내일 오후 2시" -> 내일 14:00부터 15:00까지
- "다음주 월요일 10시부터 12시까지" -> 다음주 월요일 10:00부터 12:00까지
- "이번주 금요일 하루종일" -> 이번주 금요일 00:00부터 23:59까지
"""
