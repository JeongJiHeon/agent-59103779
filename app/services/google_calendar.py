"""Google Calendar API integration"""

import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import settings
from app.logger import get_logger
from app.schemas import CalendarEventCreate, EventAttendee

logger = get_logger(__name__)


class GoogleCalendarService:
    """Service for interacting with Google Calendar API"""
    
    def __init__(self, credentials_json: Optional[str] = None):
        """
        Initialize Google Calendar service
        
        Args:
            credentials_json: JSON string of Google OAuth credentials
        """
        self.credentials = None
        if credentials_json:
            self.credentials = Credentials.from_authorized_user_info(
                json.loads(credentials_json)
            )
        
        self.service = None
        if self.credentials:
            self._build_service()
    
    def _build_service(self):
        """Build Google Calendar API service"""
        try:
            if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                self.credentials.refresh(Request())
            
            self.service = build('calendar', 'v3', credentials=self.credentials)
            logger.info("Google Calendar service built successfully")
        except Exception as e:
            logger.error(f"Error building Google Calendar service: {e}")
            raise
    
    def get_credentials_json(self) -> str:
        """Get credentials as JSON string"""
        if not self.credentials:
            return ""
        return self.credentials.to_json()
    
    @staticmethod
    def create_oauth_flow() -> Flow:
        """Create OAuth flow for authentication"""
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
                }
            },
            scopes=settings.GOOGLE_SCOPES.split(","),
            redirect_uri=settings.GOOGLE_REDIRECT_URI,
        )
        return flow
    
    async def list_events(
        self,
        max_results: int = 10,
        time_min: Optional[datetime] = None,
        time_max: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        List calendar events
        
        Args:
            max_results: Maximum number of events to return
            time_min: Minimum start time for events
            time_max: Maximum start time for events
            
        Returns:
            List of calendar events
        """
        if not self.service:
            raise ValueError("Calendar service not initialized")
        
        try:
            params = {
                'calendarId': 'primary',
                'maxResults': max_results,
                'singleEvents': True,
                'orderBy': 'startTime',
            }
            
            if time_min:
                params['timeMin'] = time_min.isoformat() + 'Z'
            if time_max:
                params['timeMax'] = time_max.isoformat() + 'Z'
            
            events_result = self.service.events().list(**params).execute()
            events = events_result.get('items', [])
            
            logger.info(f"Retrieved {len(events)} events from calendar")
            return events
            
        except HttpError as e:
            logger.error(f"Error listing calendar events: {e}")
            raise
    
    async def get_event(self, event_id: str) -> Dict[str, Any]:
        """
        Get a specific calendar event
        
        Args:
            event_id: Google Calendar event ID
            
        Returns:
            Event details
        """
        if not self.service:
            raise ValueError("Calendar service not initialized")
        
        try:
            event = self.service.events().get(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            logger.info(f"Retrieved event: {event_id}")
            return event
            
        except HttpError as e:
            logger.error(f"Error getting calendar event: {e}")
            raise
    
    async def create_event(self, event_data: CalendarEventCreate) -> Dict[str, Any]:
        """
        Create a new calendar event
        
        Args:
            event_data: Event data to create
            
        Returns:
            Created event details
        """
        if not self.service:
            raise ValueError("Calendar service not initialized")
        
        try:
            # Build event body
            event_body = {
                'summary': event_data.summary,
                'description': event_data.description or '',
                'start': {
                    'dateTime': event_data.start_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': event_data.end_time.isoformat(),
                    'timeZone': 'UTC',
                },
            }
            
            if event_data.location:
                event_body['location'] = event_data.location
            
            if event_data.attendees:
                event_body['attendees'] = [
                    {
                        'email': attendee.email,
                        'displayName': attendee.display_name,
                        'optional': attendee.optional,
                    }
                    for attendee in event_data.attendees
                ]
            
            if event_data.reminders:
                event_body['reminders'] = event_data.reminders
            else:
                event_body['reminders'] = {
                    'useDefault': True
                }
            
            # Create event
            event = self.service.events().insert(
                calendarId='primary',
                body=event_body
            ).execute()
            
            logger.info(f"Created event: {event.get('id')}")
            return event
            
        except HttpError as e:
            logger.error(f"Error creating calendar event: {e}")
            raise
    
    async def update_event(
        self,
        event_id: str,
        event_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update an existing calendar event
        
        Args:
            event_id: Google Calendar event ID
            event_data: Updated event data
            
        Returns:
            Updated event details
        """
        if not self.service:
            raise ValueError("Calendar service not initialized")
        
        try:
            # Get existing event
            event = await self.get_event(event_id)
            
            # Update fields
            for key, value in event_data.items():
                if value is not None:
                    if key in ['start_time', 'end_time']:
                        time_key = 'start' if key == 'start_time' else 'end'
                        event[time_key] = {
                            'dateTime': value.isoformat(),
                            'timeZone': 'UTC',
                        }
                    elif key == 'attendees':
                        event['attendees'] = [
                            {
                                'email': att.email,
                                'displayName': att.display_name,
                                'optional': att.optional,
                            }
                            for att in value
                        ]
                    else:
                        event[key] = value
            
            # Update event
            updated_event = self.service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=event
            ).execute()
            
            logger.info(f"Updated event: {event_id}")
            return updated_event
            
        except HttpError as e:
            logger.error(f"Error updating calendar event: {e}")
            raise
    
    async def delete_event(self, event_id: str) -> bool:
        """
        Delete a calendar event
        
        Args:
            event_id: Google Calendar event ID
            
        Returns:
            True if successful
        """
        if not self.service:
            raise ValueError("Calendar service not initialized")
        
        try:
            self.service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            logger.info(f"Deleted event: {event_id}")
            return True
            
        except HttpError as e:
            logger.error(f"Error deleting calendar event: {e}")
            raise
    
    async def search_events(
        self,
        query: str,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search calendar events
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of matching events
        """
        if not self.service:
            raise ValueError("Calendar service not initialized")
        
        try:
            events_result = self.service.events().list(
                calendarId='primary',
                q=query,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            logger.info(f"Found {len(events)} events matching query: {query}")
            return events
            
        except HttpError as e:
            logger.error(f"Error searching calendar events: {e}")
            raise
