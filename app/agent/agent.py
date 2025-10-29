"""Main AI Agent implementation"""

from datetime import datetime
from typing import Optional, Dict, Any, AsyncGenerator
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage, AIMessage

from app.config import settings
from app.logger import get_logger
from app.services.google_calendar import GoogleCalendarService
from app.agent.tools import create_calendar_tools
from app.agent.prompts import create_agent_prompt
from app.agent.memory import MemoryManager, ConversationStateManager
from app.agent.vector_store import VectorStoreManager, CalendarKnowledgeBase

logger = get_logger(__name__)


class CalendarAgent:
    """AI Agent for Google Calendar management"""
    
    def __init__(
        self,
        user_id: int,
        session_id: str,
        google_credentials: str,
        user_info: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize Calendar Agent
        
        Args:
            user_id: User ID
            session_id: Conversation session ID
            google_credentials: Google OAuth credentials JSON
            user_info: Additional user information
        """
        self.user_id = user_id
        self.session_id = session_id
        self.user_info = user_info or {}
        
        # Initialize services
        self.calendar_service = GoogleCalendarService(google_credentials)
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model_name=settings.OPENAI_MODEL,
            temperature=0.7,
            streaming=True,
        )
        
        # Initialize memory
        self.memory_manager = MemoryManager(
            session_id=session_id,
            memory_type=settings.CONVERSATION_MEMORY_TYPE,
        )
        
        # Initialize state manager
        self.state_manager = ConversationStateManager(session_id)
        
        # Initialize vector store and knowledge base
        self.vector_store_manager = VectorStoreManager()
        self.knowledge_base = CalendarKnowledgeBase(self.vector_store_manager)
        
        # Create tools
        self.tools = create_calendar_tools(self.calendar_service)
        
        # Create agent
        self.agent = self._create_agent()
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True,
        )
        
        logger.info(f"Initialized CalendarAgent for user {user_id}, session {session_id}")
    
    def _create_agent(self):
        """Create the agent"""
        prompt = create_agent_prompt()
        agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt,
        )
        return agent
    
    def _get_current_context(self) -> Dict[str, Any]:
        """Get current context for the agent"""
        # Get relevant knowledge from RAG
        last_messages = self.memory_manager.get_messages()
        if last_messages:
            last_message = str(last_messages[-1].content)
            relevant_knowledge = self.knowledge_base.search_knowledge(last_message, k=2)
            knowledge_text = "\n".join([doc.page_content for doc in relevant_knowledge])
        else:
            knowledge_text = ""
        
        context = {
            "current_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user_info": str(self.user_info),
            "knowledge": knowledge_text,
        }
        
        return context
    
    async def process_message(self, message: str) -> str:
        """
        Process a user message and return agent response
        
        Args:
            message: User message
            
        Returns:
            Agent response
        """
        try:
            logger.info(f"Processing message: {message[:100]}...")
            
            # Get current context
            context = self._get_current_context()
            
            # Get chat history
            memory_context = self.memory_manager.get_context()
            
            # Prepare input
            agent_input = {
                "input": message,
                "current_time": context["current_time"],
                "user_info": context["user_info"],
                "chat_history": memory_context.get("chat_history", []),
                "agent_scratchpad": "",
            }
            
            # Run agent
            result = await self.agent_executor.ainvoke(agent_input)
            response = result["output"]
            
            # Add to memory
            self.memory_manager.add_message("user", message)
            self.memory_manager.add_message("assistant", response)
            
            logger.info(f"Agent response: {response[:100]}...")
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            error_message = f"죄송합니다. 메시지 처리 중 오류가 발생했습니다: {str(e)}"
            return error_message
    
    async def process_message_stream(self, message: str) -> AsyncGenerator[str, None]:
        """
        Process a user message and stream the response
        
        Args:
            message: User message
            
        Yields:
            Response chunks
        """
        try:
            logger.info(f"Processing message (streaming): {message[:100]}...")
            
            # Get current context
            context = self._get_current_context()
            
            # Get chat history
            memory_context = self.memory_manager.get_context()
            
            # Build messages for streaming
            messages = [
                SystemMessage(content=f"""당신은 사용자의 구글 캘린더를 관리하는 전문 AI 비서입니다.
현재 시간: {context["current_time"]}
사용자 정보: {context["user_info"]}""")
            ]
            
            # Add chat history
            for msg in memory_context.get("chat_history", []):
                messages.append(msg)
            
            # Add current message
            messages.append(HumanMessage(content=message))
            
            # Stream response
            full_response = ""
            async for chunk in self.llm.astream(messages):
                if chunk.content:
                    full_response += chunk.content
                    yield chunk.content
            
            # Add to memory
            self.memory_manager.add_message("user", message)
            self.memory_manager.add_message("assistant", full_response)
            
            logger.info(f"Streaming complete: {full_response[:100]}...")
            
        except Exception as e:
            logger.error(f"Error streaming message: {e}")
            yield f"❌ 오류: {str(e)}"
    
    def clear_memory(self):
        """Clear conversation memory"""
        self.memory_manager.clear()
        self.state_manager.clear()
        logger.info(f"Cleared memory for session {self.session_id}")
    
    def get_conversation_history(self) -> list:
        """Get conversation history"""
        messages = self.memory_manager.get_messages()
        return [
            {
                "role": "user" if isinstance(msg, HumanMessage) else "assistant",
                "content": msg.content,
            }
            for msg in messages
        ]
    
    def add_knowledge(self, text: str, metadata: Optional[dict] = None):
        """Add knowledge to the knowledge base"""
        self.knowledge_base.add_knowledge(text, metadata)
    
    def search_knowledge(self, query: str, k: int = 3) -> list:
        """Search knowledge base"""
        results = self.knowledge_base.search_knowledge(query, k=k)
        return [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
            }
            for doc in results
        ]
