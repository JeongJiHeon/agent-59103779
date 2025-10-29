"""Calendar routes for direct calendar operations"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User
from app.schemas import CalendarEventCreate, CalendarEventUpdate, CalendarEventResponse
from app.auth import get_current_active_user
from app.services.google_calendar import GoogleCalendarService
from app.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/calendar", tags=["Calendar"])


def get_calendar_service(current_user: User = Depends(get_current_active_user)) -> GoogleCalendarService:
    """Get calendar service for current user"""
    if not current_user.google_credentials:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google Calendar not authorized. Please authorize first.",
        )
    
    return GoogleCalendarService(current_user.google_credentials)


@router.get("/events")
async def list_events(
    max_results: int = Query(default=10, ge=1, le=100),
    days_ahead: int = Query(default=7, ge=1, le=365),
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
):
    """List calendar events"""
    try:
        time_min = datetime.utcnow()
        time_max = time_min + timedelta(days=days_ahead)
        
        events = await calendar_service.list_events(
            max_results=max_results,
            time_min=time_min,
            time_max=time_max,
        )
        
        return {
            "events": events,
            "count": len(events),
        }
        
    except Exception as e:
        logger.error(f"Error listing events: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list events: {str(e)}",
        )


@router.get("/events/{event_id}")
async def get_event(
    event_id: str,
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
):
    """Get a specific calendar event"""
    try:
        event = await calendar_service.get_event(event_id)
        return event
        
    except Exception as e:
        logger.error(f"Error getting event: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event not found: {str(e)}",
        )


@router.post("/events", status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: CalendarEventCreate,
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
):
    """Create a new calendar event"""
    try:
        event = await calendar_service.create_event(event_data)
        return event
        
    except Exception as e:
        logger.error(f"Error creating event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create event: {str(e)}",
        )


@router.patch("/events/{event_id}")
async def update_event(
    event_id: str,
    event_data: CalendarEventUpdate,
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
):
    """Update an existing calendar event"""
    try:
        update_dict = event_data.model_dump(exclude_unset=True)
        event = await calendar_service.update_event(event_id, update_dict)
        return event
        
    except Exception as e:
        logger.error(f"Error updating event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update event: {str(e)}",
        )


@router.delete("/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: str,
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
):
    """Delete a calendar event"""
    try:
        await calendar_service.delete_event(event_id)
        return None
        
    except Exception as e:
        logger.error(f"Error deleting event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete event: {str(e)}",
        )


@router.get("/events/search")
async def search_events(
    query: str = Query(..., min_length=1),
    max_results: int = Query(default=10, ge=1, le=100),
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
):
    """Search calendar events"""
    try:
        events = await calendar_service.search_events(
            query=query,
            max_results=max_results,
        )
        
        return {
            "events": events,
            "count": len(events),
            "query": query,
        }
        
    except Exception as e:
        logger.error(f"Error searching events: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search events: {str(e)}",
        )
