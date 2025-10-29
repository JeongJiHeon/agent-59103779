"""Chat routes for AI agent interaction"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, Conversation, Message
from app.schemas import ChatRequest, ChatResponse, ConversationResponse, MessageResponse
from app.auth import get_current_active_user
from app.agent.agent import CalendarAgent
from app.utils import generate_session_id
from app.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])

# Store active agents (in production, use Redis or similar)
_active_agents = {}


def get_or_create_agent(
    user: User,
    session_id: str,
) -> CalendarAgent:
    """Get or create an agent for the user session"""
    agent_key = f"{user.id}:{session_id}"
    
    if agent_key not in _active_agents:
        if not user.google_credentials:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Google Calendar not authorized. Please authorize first.",
            )
        
        agent = CalendarAgent(
            user_id=user.id,
            session_id=session_id,
            google_credentials=user.google_credentials,
            user_info={
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
            },
        )
        _active_agents[agent_key] = agent
        logger.info(f"Created new agent for user {user.id}, session {session_id}")
    
    return _active_agents[agent_key]


@router.post("/message", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message to the AI agent"""
    try:
        # Get or create session ID
        session_id = chat_request.session_id or generate_session_id()
        
        # Get or create conversation
        result = await db.execute(
            select(Conversation).where(
                Conversation.session_id == session_id,
                Conversation.user_id == current_user.id,
            )
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            conversation = Conversation(
                user_id=current_user.id,
                session_id=session_id,
            )
            db.add(conversation)
            await db.commit()
            await db.refresh(conversation)
        
        # Get or create agent
        agent = get_or_create_agent(current_user, session_id)
        
        # Process message
        if chat_request.stream:
            # Streaming not supported in this endpoint
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Use /chat/stream for streaming responses",
            )
        
        response_text = await agent.process_message(chat_request.message)
        
        # Save messages to database
        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=chat_request.message,
        )
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_text,
        )
        
        db.add(user_message)
        db.add(assistant_message)
        await db.commit()
        
        return ChatResponse(
            message=response_text,
            session_id=session_id,
            metadata={
                "conversation_id": conversation.id,
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process message: {str(e)}",
        )


@router.post("/stream")
async def stream_message(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Stream a message response from the AI agent"""
    try:
        # Get or create session ID
        session_id = chat_request.session_id or generate_session_id()
        
        # Get or create conversation
        result = await db.execute(
            select(Conversation).where(
                Conversation.session_id == session_id,
                Conversation.user_id == current_user.id,
            )
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            conversation = Conversation(
                user_id=current_user.id,
                session_id=session_id,
            )
            db.add(conversation)
            await db.commit()
            await db.refresh(conversation)
        
        # Get or create agent
        agent = get_or_create_agent(current_user, session_id)
        
        # Stream response
        async def generate():
            full_response = ""
            async for chunk in agent.process_message_stream(chat_request.message):
                full_response += chunk
                yield chunk
            
            # Save messages after streaming
            user_message = Message(
                conversation_id=conversation.id,
                role="user",
                content=chat_request.message,
            )
            assistant_message = Message(
                conversation_id=conversation.id,
                role="assistant",
                content=full_response,
            )
            
            db.add(user_message)
            db.add(assistant_message)
            await db.commit()
        
        return StreamingResponse(generate(), media_type="text/plain")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error streaming message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stream message: {str(e)}",
        )


@router.get("/conversations", response_model=list[ConversationResponse])
async def list_conversations(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List all conversations for the current user"""
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
    )
    conversations = result.scalars().all()
    
    return conversations


@router.get("/conversations/{session_id}/messages", response_model=list[MessageResponse])
async def get_conversation_messages(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all messages in a conversation"""
    # Get conversation
    result = await db.execute(
        select(Conversation).where(
            Conversation.session_id == session_id,
            Conversation.user_id == current_user.id,
        )
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    
    # Get messages
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
    )
    messages = result.scalars().all()
    
    return messages


@router.delete("/conversations/{session_id}")
async def delete_conversation(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a conversation"""
    # Get conversation
    result = await db.execute(
        select(Conversation).where(
            Conversation.session_id == session_id,
            Conversation.user_id == current_user.id,
        )
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    
    # Delete messages
    result = await db.execute(
        select(Message).where(Message.conversation_id == conversation.id)
    )
    messages = result.scalars().all()
    for message in messages:
        await db.delete(message)
    
    # Delete conversation
    await db.delete(conversation)
    await db.commit()
    
    # Clear agent memory
    agent_key = f"{current_user.id}:{session_id}"
    if agent_key in _active_agents:
        _active_agents[agent_key].clear_memory()
        del _active_agents[agent_key]
    
    return {"message": "Conversation deleted successfully"}


@router.post("/conversations/{session_id}/clear")
async def clear_conversation(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
):
    """Clear conversation memory without deleting from database"""
    agent_key = f"{current_user.id}:{session_id}"
    
    if agent_key in _active_agents:
        _active_agents[agent_key].clear_memory()
        return {"message": "Conversation memory cleared"}
    
    return {"message": "No active conversation found"}
