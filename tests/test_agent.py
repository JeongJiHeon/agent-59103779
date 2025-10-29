"""Tests for AI agent functionality"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.agent.agent import CalendarAgent
from app.agent.memory import MemoryManager
from app.agent.vector_store import VectorStoreManager


@pytest.mark.asyncio
async def test_agent_initialization(mock_google_credentials):
    """Test agent initialization"""
    agent = CalendarAgent(
        user_id=1,
        session_id="test_session",
        google_credentials=mock_google_credentials,
        user_info={"username": "test"},
    )
    
    assert agent.user_id == 1
    assert agent.session_id == "test_session"
    assert agent.calendar_service is not None
    assert agent.memory_manager is not None
    assert agent.tools is not None


@pytest.mark.asyncio
async def test_memory_manager():
    """Test memory manager"""
    # Use in-memory SQLite for testing
    memory = MemoryManager(
        session_id="test_session",
        memory_type="buffer",
        connection_string="sqlite:///:memory:",
    )
    
    # Add messages
    memory.add_message("user", "Hello")
    memory.add_message("assistant", "Hi there!")
    
    # Get messages
    messages = memory.get_messages()
    assert len(messages) == 2
    
    # Clear memory
    memory.clear()
    messages = memory.get_messages()
    assert len(messages) == 0


@pytest.mark.asyncio
async def test_vector_store():
    """Test vector store manager"""
    with patch('app.agent.vector_store.OpenAIEmbeddings'):
        vector_store = VectorStoreManager(
            collection_name="test_collection",
            persist_directory="./test_data",
        )
        
        # Add texts
        texts = ["Test document 1", "Test document 2"]
        vector_store.add_texts(texts)
        
        # Search (mocked)
        with patch.object(vector_store.vector_store, 'similarity_search', return_value=[]):
            results = vector_store.similarity_search("test query")
            assert isinstance(results, list)


def test_text_splitting():
    """Test text splitting utility"""
    from app.agent.vector_store import VectorStoreManager
    
    text = "This is a long text. " * 100
    chunks = VectorStoreManager.split_text(text, chunk_size=100, chunk_overlap=20)
    
    assert len(chunks) > 1
    assert all(len(chunk) <= 120 for chunk in chunks)  # Allow some overlap
