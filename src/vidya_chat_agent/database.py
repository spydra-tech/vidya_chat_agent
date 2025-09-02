"""
Database configuration and models for PostgreSQL
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from typing import Optional, List
import os

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+asyncpg://postgres:password@localhost:5432/vidya_chat_agent"
)

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv("DB_ECHO", "false").lower() == "true",
    pool_size=20,
    max_overflow=30
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class for models
Base = declarative_base()

# Database models
class User(Base):
    """User model for authentication and tracking"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    chatrooms = relationship("Chatroom", back_populates="owner")
    messages = relationship("ChatMessage", back_populates="user")

class Chatroom(Base):
    """Chatroom model for educational sessions"""
    __tablename__ = "chatrooms"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    room_id = Column(String(100), unique=True, nullable=False, index=True)
    subject = Column(String(100), nullable=False, index=True)
    title = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    enable_rag = Column(Boolean, default=True)
    is_public = Column(Boolean, default=True)
    max_participants = Column(Integer, default=50)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="chatrooms")
    messages = relationship("ChatMessage", back_populates="chatroom", cascade="all, delete-orphan")
    participants = relationship("ChatroomParticipant", back_populates="chatroom", cascade="all, delete-orphan")
    knowledge_base = relationship("KnowledgeBase", back_populates="chatroom", cascade="all, delete-orphan")

class ChatroomParticipant(Base):
    """Many-to-many relationship between users and chatrooms"""
    __tablename__ = "chatroom_participants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chatroom_id = Column(UUID(as_uuid=True), ForeignKey("chatrooms.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chatroom = relationship("Chatroom", back_populates="participants")
    user = relationship("User")

class ChatMessage(Base):
    """Chat message model"""
    __tablename__ = "chat_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chatroom_id = Column(UUID(as_uuid=True), ForeignKey("chatrooms.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=True)
    message_type = Column(String(50), default="chat")  # chat, lesson_plan, exercise, etc.
    message_metadata = Column(JSON, nullable=True)  # Additional data like processing time, sources, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chatroom = relationship("Chatroom", back_populates="messages")
    user = relationship("User", back_populates="messages")

class KnowledgeBase(Base):
    """Knowledge base entries for RAG enhancement"""
    __tablename__ = "knowledge_base"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chatroom_id = Column(UUID(as_uuid=True), ForeignKey("chatrooms.id"), nullable=False)
    subject = Column(String(100), nullable=False, index=True)
    topic = Column(String(255), nullable=False, index=True)
    content = Column(Text, nullable=False)
    content_type = Column(String(50), default="text")  # text, code, diagram, etc.
    difficulty = Column(String(50), default="beginner")  # beginner, intermediate, advanced
    source = Column(String(255), nullable=True)
    source_url = Column(String(500), nullable=True)
    tags = Column(JSON, nullable=True)  # Array of tags for categorization
    qdrant_point_id = Column(String(255), nullable=True)  # Reference to vector in Qdrant
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    chatroom = relationship("Chatroom", back_populates="knowledge_base")

class LearningSession(Base):
    """Learning session tracking for analytics"""
    __tablename__ = "learning_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    chatroom_id = Column(UUID(as_uuid=True), ForeignKey("chatrooms.id"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    topics_covered = Column(JSON, nullable=True)
    difficulty_progression = Column(JSON, nullable=True)
    completion_rate = Column(Integer, default=0)  # 0-100
    
    # Relationships
    user = relationship("User")
    chatroom = relationship("Chatroom")

# Database utilities
async def get_db() -> AsyncSession:
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def close_db():
    """Close database connections"""
    await engine.dispose()

# Database operations
class DatabaseManager:
    """Database operations manager"""
    
    def __init__(self):
        self.engine = engine
        self.session_factory = AsyncSessionLocal
    
    async def create_tables(self):
        """Create all database tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def drop_tables(self):
        """Drop all database tables (for testing)"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    
    async def get_session(self) -> AsyncSession:
        """Get a new database session"""
        return self.session_factory()
    
    async def close(self):
        """Close database connections"""
        await self.engine.dispose()

# Global database manager instance
db_manager = DatabaseManager()
