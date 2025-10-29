"""Tests for calendar operations"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, timedelta
from app.services.google_calendar import GoogleCalendarService
from app.schemas import CalendarEventCreate, EventAttendee


@pytest.mark.asyncio
async def test_calendar_service_initialization(mock_google_credentials):
    """Test calendar service initialization"""
    service = GoogleCalendarService(mock_google_credentials)
    assert service.credentials is not None


@pytest.mark.asyncio
async def test_create_event(mock_google_credentials):
    """Test creating calendar event"""
    service = GoogleCalendarService(mock_google_credentials)
    
    # Mock the service
    service.service = Mock()
    mock_insert = Mock()
    mock_insert.execute.return_value = {
        "id": "event123",
        "summary": "Test Event",
        "start": {"dateTime": "2024-01-01T10:00:00Z"},
        "end": {"dateTime": "2024-01-01T11:00:00Z"},
    }
    service.service.events.return_value.insert.return_value = mock_insert
    
    # Create event
    event_data = CalendarEventCreate(
        summary="Test Event",
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(hours=1),
    )
    
    event = await service.create_event(event_data)
    
    assert event["id"] == "event123"
    assert event["summary"] == "Test Event"


@pytest.mark.asyncio
async def test_list_events(mock_google_credentials):
    """Test listing calendar events"""
    service = GoogleCalendarService(mock_google_credentials)
    
    # Mock the service
    service.service = Mock()
    mock_list = Mock()
    mock_list.execute.return_value = {
        "items": [
            {
                "id": "event1",
                "summary": "Event 1",
                "start": {"dateTime": "2024-01-01T10:00:00Z"},
            },
            {
                "id": "event2",
                "summary": "Event 2",
                "start": {"dateTime": "2024-01-02T10:00:00Z"},
            },
        ]
    }
    service.service.events.return_value.list.return_value = mock_list
    
    # List events
    events = await service.list_events(max_results=10)
    
    assert len(events) == 2
    assert events[0]["id"] == "event1"
    assert events[1]["id"] == "event2"


@pytest.mark.asyncio
async def test_search_events(mock_google_credentials):
    """Test searching calendar events"""
    service = GoogleCalendarService(mock_google_credentials)
    
    # Mock the service
    service.service = Mock()
    mock_list = Mock()
    mock_list.execute.return_value = {
        "items": [
            {
                "id": "event1",
                "summary": "Meeting",
                "start": {"dateTime": "2024-01-01T10:00:00Z"},
            },
        ]
    }
    service.service.events.return_value.list.return_value = mock_list
    
    # Search events
    events = await service.search_events(query="meeting")
    
    assert len(events) == 1
    assert events[0]["summary"] == "Meeting"
