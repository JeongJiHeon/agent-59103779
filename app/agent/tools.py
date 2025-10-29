"""LangChain tools for Google Calendar operations"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from app.services.google_calendar import GoogleCalendarService
from app.schemas import CalendarEventCreate, EventAttendee
from app.logger import get_logger

logger = get_logger(__name__)


# Tool input schemas
class CreateEventInput(BaseModel):
    """Input for create event tool"""
    summary: str = Field(description="일정 제목")
    start_time: str = Field(description="시작 시간 (ISO 8601 형식: YYYY-MM-DDTHH:MM:SS)")
    end_time: str = Field(description="종료 시간 (ISO 8601 형식: YYYY-MM-DDTHH:MM:SS)")
    description: Optional[str] = Field(default=None, description="일정 설명")
    location: Optional[str] = Field(default=None, description="장소")
    attendees: Optional[List[str]] = Field(default=None, description="참석자 이메일 목록")


class ListEventsInput(BaseModel):
    """Input for list events tool"""
    max_results: int = Field(default=10, description="최대 결과 개수")
    days_ahead: int = Field(default=7, description="앞으로 몇 일간의 일정을 조회할지")


class SearchEventsInput(BaseModel):
    """Input for search events tool"""
    query: str = Field(description="검색할 키워드")
    max_results: int = Field(default=10, description="최대 결과 개수")


class UpdateEventInput(BaseModel):
    """Input for update event tool"""
    event_id: str = Field(description="수정할 일정의 Google Calendar ID")
    summary: Optional[str] = Field(default=None, description="새 제목")
    start_time: Optional[str] = Field(default=None, description="새 시작 시간")
    end_time: Optional[str] = Field(default=None, description="새 종료 시간")
    description: Optional[str] = Field(default=None, description="새 설명")
    location: Optional[str] = Field(default=None, description="새 장소")


class DeleteEventInput(BaseModel):
    """Input for delete event tool"""
    event_id: str = Field(description="삭제할 일정의 Google Calendar ID")


class GetEventInput(BaseModel):
    """Input for get event tool"""
    event_id: str = Field(description="조회할 일정의 Google Calendar ID")


# Tools
class CreateEventTool(BaseTool):
    """Tool for creating calendar events"""
    name: str = "create_calendar_event"
    description: str = """새로운 캘린더 일정을 생성합니다.
    사용자가 일정을 추가하고 싶을 때 이 도구를 사용하세요.
    필수 정보: 제목, 시작 시간, 종료 시간
    선택 정보: 설명, 장소, 참석자"""
    args_schema: type[BaseModel] = CreateEventInput
    calendar_service: GoogleCalendarService = None
    
    def __init__(self, calendar_service: GoogleCalendarService):
        super().__init__()
        self.calendar_service = calendar_service
    
    async def _arun(
        self,
        summary: str,
        start_time: str,
        end_time: str,
        description: Optional[str] = None,
        location: Optional[str] = None,
        attendees: Optional[List[str]] = None,
    ) -> str:
        """Create a calendar event asynchronously"""
        try:
            # Parse times
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            
            # Build event data
            attendee_list = None
            if attendees:
                attendee_list = [
                    EventAttendee(email=email) for email in attendees
                ]
            
            event_data = CalendarEventCreate(
                summary=summary,
                description=description,
                location=location,
                start_time=start_dt,
                end_time=end_dt,
                attendees=attendee_list,
            )
            
            # Create event
            event = await self.calendar_service.create_event(event_data)
            
            result = f"✅ 일정이 생성되었습니다!\n"
            result += f"제목: {event['summary']}\n"
            result += f"시작: {event['start'].get('dateTime', event['start'].get('date'))}\n"
            result += f"종료: {event['end'].get('dateTime', event['end'].get('date'))}\n"
            if event.get('location'):
                result += f"장소: {event['location']}\n"
            result += f"이벤트 ID: {event['id']}"
            
            return result
            
        except Exception as e:
            logger.error(f"Error creating event: {e}")
            return f"❌ 일정 생성 중 오류가 발생했습니다: {str(e)}"
    
    def _run(self, *args, **kwargs) -> str:
        """Sync version not implemented"""
        raise NotImplementedError("This tool only supports async execution")


class ListEventsTool(BaseTool):
    """Tool for listing calendar events"""
    name: str = "list_calendar_events"
    description: str = """캘린더 일정 목록을 조회합니다.
    사용자가 일정을 확인하고 싶을 때 이 도구를 사용하세요.
    앞으로 며칠간의 일정을 조회할 수 있습니다."""
    args_schema: type[BaseModel] = ListEventsInput
    calendar_service: GoogleCalendarService = None
    
    def __init__(self, calendar_service: GoogleCalendarService):
        super().__init__()
        self.calendar_service = calendar_service
    
    async def _arun(
        self,
        max_results: int = 10,
        days_ahead: int = 7,
    ) -> str:
        """List calendar events asynchronously"""
        try:
            time_min = datetime.utcnow()
            time_max = time_min + timedelta(days=days_ahead)
            
            events = await self.calendar_service.list_events(
                max_results=max_results,
                time_min=time_min,
                time_max=time_max,
            )
            
            if not events:
                return f"📅 앞으로 {days_ahead}일 동안 예정된 일정이 없습니다."
            
            result = f"📅 앞으로 {days_ahead}일간의 일정 ({len(events)}개):\n\n"
            
            for i, event in enumerate(events, 1):
                start = event['start'].get('dateTime', event['start'].get('date'))
                result += f"{i}. {event['summary']}\n"
                result += f"   시간: {start}\n"
                if event.get('location'):
                    result += f"   장소: {event['location']}\n"
                result += f"   ID: {event['id']}\n\n"
            
            return result
            
        except Exception as e:
            logger.error(f"Error listing events: {e}")
            return f"❌ 일정 조회 중 오류가 발생했습니다: {str(e)}"
    
    def _run(self, *args, **kwargs) -> str:
        """Sync version not implemented"""
        raise NotImplementedError("This tool only supports async execution")


class SearchEventsTool(BaseTool):
    """Tool for searching calendar events"""
    name: str = "search_calendar_events"
    description: str = """키워드로 캘린더 일정을 검색합니다.
    특정 일정을 찾고 싶을 때 이 도구를 사용하세요."""
    args_schema: type[BaseModel] = SearchEventsInput
    calendar_service: GoogleCalendarService = None
    
    def __init__(self, calendar_service: GoogleCalendarService):
        super().__init__()
        self.calendar_service = calendar_service
    
    async def _arun(
        self,
        query: str,
        max_results: int = 10,
    ) -> str:
        """Search calendar events asynchronously"""
        try:
            events = await self.calendar_service.search_events(
                query=query,
                max_results=max_results,
            )
            
            if not events:
                return f"🔍 '{query}'에 대한 검색 결과가 없습니다."
            
            result = f"🔍 '{query}' 검색 결과 ({len(events)}개):\n\n"
            
            for i, event in enumerate(events, 1):
                start = event['start'].get('dateTime', event['start'].get('date'))
                result += f"{i}. {event['summary']}\n"
                result += f"   시간: {start}\n"
                if event.get('location'):
                    result += f"   장소: {event['location']}\n"
                result += f"   ID: {event['id']}\n\n"
            
            return result
            
        except Exception as e:
            logger.error(f"Error searching events: {e}")
            return f"❌ 일정 검색 중 오류가 발생했습니다: {str(e)}"
    
    def _run(self, *args, **kwargs) -> str:
        """Sync version not implemented"""
        raise NotImplementedError("This tool only supports async execution")


class UpdateEventTool(BaseTool):
    """Tool for updating calendar events"""
    name: str = "update_calendar_event"
    description: str = """기존 캘린더 일정을 수정합니다.
    일정의 정보를 변경하고 싶을 때 이 도구를 사용하세요.
    먼저 일정의 ID를 알아야 합니다 (list 또는 search 도구 사용)."""
    args_schema: type[BaseModel] = UpdateEventInput
    calendar_service: GoogleCalendarService = None
    
    def __init__(self, calendar_service: GoogleCalendarService):
        super().__init__()
        self.calendar_service = calendar_service
    
    async def _arun(
        self,
        event_id: str,
        summary: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        description: Optional[str] = None,
        location: Optional[str] = None,
    ) -> str:
        """Update a calendar event asynchronously"""
        try:
            # Build update data
            update_data = {}
            
            if summary:
                update_data['summary'] = summary
            if description:
                update_data['description'] = description
            if location:
                update_data['location'] = location
            if start_time:
                update_data['start_time'] = datetime.fromisoformat(
                    start_time.replace('Z', '+00:00')
                )
            if end_time:
                update_data['end_time'] = datetime.fromisoformat(
                    end_time.replace('Z', '+00:00')
                )
            
            # Update event
            event = await self.calendar_service.update_event(event_id, update_data)
            
            result = f"✏️ 일정이 수정되었습니다!\n"
            result += f"제목: {event['summary']}\n"
            result += f"시작: {event['start'].get('dateTime', event['start'].get('date'))}\n"
            result += f"종료: {event['end'].get('dateTime', event['end'].get('date'))}\n"
            
            return result
            
        except Exception as e:
            logger.error(f"Error updating event: {e}")
            return f"❌ 일정 수정 중 오류가 발생했습니다: {str(e)}"
    
    def _run(self, *args, **kwargs) -> str:
        """Sync version not implemented"""
        raise NotImplementedError("This tool only supports async execution")


class DeleteEventTool(BaseTool):
    """Tool for deleting calendar events"""
    name: str = "delete_calendar_event"
    description: str = """캘린더 일정을 삭제합니다.
    일정을 제거하고 싶을 때 이 도구를 사용하세요.
    먼저 일정의 ID를 알아야 합니다 (list 또는 search 도구 사용)."""
    args_schema: type[BaseModel] = DeleteEventInput
    calendar_service: GoogleCalendarService = None
    
    def __init__(self, calendar_service: GoogleCalendarService):
        super().__init__()
        self.calendar_service = calendar_service
    
    async def _arun(self, event_id: str) -> str:
        """Delete a calendar event asynchronously"""
        try:
            success = await self.calendar_service.delete_event(event_id)
            
            if success:
                return f"🗑️ 일정이 삭제되었습니다. (ID: {event_id})"
            else:
                return f"❌ 일정 삭제에 실패했습니다."
            
        except Exception as e:
            logger.error(f"Error deleting event: {e}")
            return f"❌ 일정 삭제 중 오류가 발생했습니다: {str(e)}"
    
    def _run(self, *args, **kwargs) -> str:
        """Sync version not implemented"""
        raise NotImplementedError("This tool only supports async execution")


class GetEventTool(BaseTool):
    """Tool for getting event details"""
    name: str = "get_calendar_event"
    description: str = """특정 캘린더 일정의 상세 정보를 조회합니다.
    일정의 자세한 정보를 확인하고 싶을 때 이 도구를 사용하세요."""
    args_schema: type[BaseModel] = GetEventInput
    calendar_service: GoogleCalendarService = None
    
    def __init__(self, calendar_service: GoogleCalendarService):
        super().__init__()
        self.calendar_service = calendar_service
    
    async def _arun(self, event_id: str) -> str:
        """Get event details asynchronously"""
        try:
            event = await self.calendar_service.get_event(event_id)
            
            result = f"📋 일정 상세 정보:\n\n"
            result += f"제목: {event['summary']}\n"
            result += f"시작: {event['start'].get('dateTime', event['start'].get('date'))}\n"
            result += f"종료: {event['end'].get('dateTime', event['end'].get('date'))}\n"
            
            if event.get('description'):
                result += f"설명: {event['description']}\n"
            if event.get('location'):
                result += f"장소: {event['location']}\n"
            if event.get('attendees'):
                result += f"참석자: {', '.join([a['email'] for a in event['attendees']])}\n"
            
            result += f"ID: {event['id']}\n"
            result += f"링크: {event.get('htmlLink', 'N/A')}"
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting event: {e}")
            return f"❌ 일정 조회 중 오류가 발생했습니다: {str(e)}"
    
    def _run(self, *args, **kwargs) -> str:
        """Sync version not implemented"""
        raise NotImplementedError("This tool only supports async execution")


def create_calendar_tools(calendar_service: GoogleCalendarService) -> List[BaseTool]:
    """Create all calendar tools"""
    return [
        CreateEventTool(calendar_service),
        ListEventsTool(calendar_service),
        SearchEventsTool(calendar_service),
        UpdateEventTool(calendar_service),
        DeleteEventTool(calendar_service),
        GetEventTool(calendar_service),
    ]
