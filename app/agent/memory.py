"""Memory management for conversational AI"""

from typing import List, Optional
from langchain.memory import (
    ConversationBufferMemory,
    ConversationSummaryMemory,
    ConversationBufferWindowMemory,
)
from langchain.schema import BaseMessage
from langchain_openai import ChatOpenAI
from langchain_community.chat_message_histories import SQLChatMessageHistory

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


class MemoryManager:
    """Manager for conversation memory"""
    
    def __init__(
        self,
        session_id: str,
        memory_type: str = "buffer",
        connection_string: Optional[str] = None,
    ):
        """
        Initialize memory manager
        
        Args:
            session_id: Unique session identifier
            memory_type: Type of memory (buffer, summary, window)
            connection_string: Database connection string for persistence
        """
        self.session_id = session_id
        self.memory_type = memory_type
        self.connection_string = connection_string or settings.DATABASE_URL
        self.memory = self._create_memory()
    
    def _create_memory(self):
        """Create appropriate memory instance"""
        # Create message history for persistence
        message_history = SQLChatMessageHistory(
            session_id=self.session_id,
            connection_string=self.connection_string.replace('+asyncpg', ''),
        )
        
        if self.memory_type == "summary":
            # Summary memory - summarizes old messages
            llm = ChatOpenAI(
                model_name=settings.OPENAI_MODEL,
                temperature=0,
            )
            memory = ConversationSummaryMemory(
                llm=llm,
                chat_memory=message_history,
                return_messages=True,
                memory_key="chat_history",
            )
            logger.info(f"Created summary memory for session {self.session_id}")
            
        elif self.memory_type == "window":
            # Window memory - keeps last K messages
            memory = ConversationBufferWindowMemory(
                k=settings.MEMORY_K,
                chat_memory=message_history,
                return_messages=True,
                memory_key="chat_history",
            )
            logger.info(f"Created window memory for session {self.session_id}")
            
        else:
            # Buffer memory - keeps all messages
            memory = ConversationBufferMemory(
                chat_memory=message_history,
                return_messages=True,
                memory_key="chat_history",
            )
            logger.info(f"Created buffer memory for session {self.session_id}")
        
        return memory
    
    def add_message(self, role: str, content: str):
        """Add a message to memory"""
        if role == "user":
            self.memory.chat_memory.add_user_message(content)
        elif role == "assistant":
            self.memory.chat_memory.add_ai_message(content)
        else:
            logger.warning(f"Unknown role: {role}")
    
    def get_messages(self) -> List[BaseMessage]:
        """Get all messages from memory"""
        return self.memory.chat_memory.messages
    
    def clear(self):
        """Clear memory"""
        self.memory.clear()
        logger.info(f"Cleared memory for session {self.session_id}")
    
    def get_context(self) -> dict:
        """Get memory context for the agent"""
        return self.memory.load_memory_variables({})


class ConversationStateManager:
    """Manager for conversation state"""
    
    def __init__(self, session_id: str):
        """Initialize conversation state manager"""
        self.session_id = session_id
        self.state = {
            "pending_confirmation": None,
            "last_event_id": None,
            "last_action": None,
            "user_preferences": {},
        }
    
    def set_pending_confirmation(self, action: str, data: dict):
        """Set pending confirmation"""
        self.state["pending_confirmation"] = {
            "action": action,
            "data": data,
        }
    
    def get_pending_confirmation(self) -> Optional[dict]:
        """Get pending confirmation"""
        return self.state.get("pending_confirmation")
    
    def clear_pending_confirmation(self):
        """Clear pending confirmation"""
        self.state["pending_confirmation"] = None
    
    def set_last_event_id(self, event_id: str):
        """Set last event ID"""
        self.state["last_event_id"] = event_id
    
    def get_last_event_id(self) -> Optional[str]:
        """Get last event ID"""
        return self.state.get("last_event_id")
    
    def set_last_action(self, action: str):
        """Set last action"""
        self.state["last_action"] = action
    
    def get_last_action(self) -> Optional[str]:
        """Get last action"""
        return self.state.get("last_action")
    
    def update_preferences(self, preferences: dict):
        """Update user preferences"""
        self.state["user_preferences"].update(preferences)
    
    def get_preferences(self) -> dict:
        """Get user preferences"""
        return self.state.get("user_preferences", {})
    
    def clear(self):
        """Clear state"""
        self.state = {
            "pending_confirmation": None,
            "last_event_id": None,
            "last_action": None,
            "user_preferences": {},
        }
