"""Vector store for RAG (Retrieval Augmented Generation)"""

from typing import List, Optional
from pathlib import Path
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


class VectorStoreManager:
    """Manager for vector store operations"""
    
    def __init__(
        self,
        collection_name: str = "calendar_knowledge",
        persist_directory: Optional[str] = None,
    ):
        """
        Initialize vector store manager
        
        Args:
            collection_name: Name of the collection
            persist_directory: Directory to persist the vector store
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory or settings.CHROMA_PERSIST_DIRECTORY
        
        # Create persist directory if it doesn't exist
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
        )
        
        # Initialize vector store
        self.vector_store = self._initialize_vector_store()
        
        logger.info(f"Initialized vector store: {collection_name}")
    
    def _initialize_vector_store(self):
        """Initialize or load vector store"""
        try:
            # Try to load existing vector store
            vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory,
            )
            logger.info("Loaded existing vector store")
            return vector_store
            
        except Exception as e:
            logger.warning(f"Could not load existing vector store: {e}")
            # Create new vector store
            vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory,
            )
            logger.info("Created new vector store")
            return vector_store
    
    def add_documents(self, documents: List[Document]):
        """Add documents to vector store"""
        try:
            self.vector_store.add_documents(documents)
            logger.info(f"Added {len(documents)} documents to vector store")
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise
    
    def add_texts(
        self,
        texts: List[str],
        metadatas: Optional[List[dict]] = None,
    ):
        """Add texts to vector store"""
        try:
            self.vector_store.add_texts(texts, metadatas=metadatas)
            logger.info(f"Added {len(texts)} texts to vector store")
        except Exception as e:
            logger.error(f"Error adding texts: {e}")
            raise
    
    def similarity_search(
        self,
        query: str,
        k: int = 4,
    ) -> List[Document]:
        """Search for similar documents"""
        try:
            results = self.vector_store.similarity_search(query, k=k)
            logger.info(f"Found {len(results)} similar documents for query: {query}")
            return results
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
    
    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
    ) -> List[tuple[Document, float]]:
        """Search for similar documents with scores"""
        try:
            results = self.vector_store.similarity_search_with_score(query, k=k)
            logger.info(f"Found {len(results)} similar documents with scores")
            return results
        except Exception as e:
            logger.error(f"Error searching with scores: {e}")
            return []
    
    def delete_collection(self):
        """Delete the collection"""
        try:
            self.vector_store.delete_collection()
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise
    
    @staticmethod
    def split_text(
        text: str,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ) -> List[str]:
        """Split text into chunks"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
        chunks = text_splitter.split_text(text)
        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks


class CalendarKnowledgeBase:
    """Knowledge base for calendar-related information"""
    
    def __init__(self, vector_store_manager: VectorStoreManager):
        """Initialize knowledge base"""
        self.vector_store = vector_store_manager
        self._initialize_knowledge()
    
    def _initialize_knowledge(self):
        """Initialize with default calendar knowledge"""
        # Default knowledge about calendar management
        knowledge_items = [
            {
                "text": "일정을 생성할 때는 제목, 시작 시간, 종료 시간이 필수입니다. "
                       "장소, 설명, 참석자는 선택사항입니다.",
                "metadata": {"type": "guideline", "topic": "event_creation"}
            },
            {
                "text": "일정 시간 표현: '내일 오후 2시', '다음주 월요일 10시', "
                       "'이번주 금요일 하루종일' 등의 자연어 표현을 이해합니다.",
                "metadata": {"type": "guideline", "topic": "time_parsing"}
            },
            {
                "text": "일정 충돌 확인: 새 일정을 생성하기 전에 기존 일정과 "
                       "시간이 겹치는지 확인하는 것이 좋습니다.",
                "metadata": {"type": "best_practice", "topic": "conflict_detection"}
            },
            {
                "text": "반복 일정: 매일, 매주, 매월 반복되는 일정을 설정할 수 있습니다. "
                       "예: '매주 월요일 10시 회의'",
                "metadata": {"type": "feature", "topic": "recurring_events"}
            },
            {
                "text": "알림 설정: 일정 시작 전 알림을 받을 수 있습니다. "
                       "기본값은 30분 전이며, 사용자 정의도 가능합니다.",
                "metadata": {"type": "feature", "topic": "reminders"}
            },
            {
                "text": "참석자 추가: 회의나 이벤트에 다른 사람을 초대할 수 있습니다. "
                       "이메일 주소를 입력하면 초대장이 발송됩니다.",
                "metadata": {"type": "feature", "topic": "attendees"}
            },
        ]
        
        # Check if knowledge already exists
        try:
            existing = self.vector_store.similarity_search("일정 생성", k=1)
            if existing:
                logger.info("Knowledge base already initialized")
                return
        except:
            pass
        
        # Add knowledge to vector store
        texts = [item["text"] for item in knowledge_items]
        metadatas = [item["metadata"] for item in knowledge_items]
        
        self.vector_store.add_texts(texts, metadatas=metadatas)
        logger.info("Initialized calendar knowledge base")
    
    def search_knowledge(self, query: str, k: int = 3) -> List[Document]:
        """Search knowledge base"""
        return self.vector_store.similarity_search(query, k=k)
    
    def add_knowledge(self, text: str, metadata: Optional[dict] = None):
        """Add new knowledge"""
        self.vector_store.add_texts([text], metadatas=[metadata] if metadata else None)
        logger.info(f"Added new knowledge: {text[:50]}...")
