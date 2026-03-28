from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text,JSON

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
from pgvector.sqlalchemy import Vector

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    email = Column(String, unique=True)
    password = Column(String)

    conversations = relationship("Conversation", back_populates="user")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    role = Column(String)  # user / assistant / system
    content = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    conversation = relationship("Conversation", back_populates="messages")


# ─────────────────────────────────────────────
# RAG — Vector Document Store
# ─────────────────────────────────────────────

class Document(Base):
    __tablename__ = "documents"

    id          = Column(Integer, primary_key=True, index=True)
    content     = Column(Text, nullable=False)              # raw text chunk
    embedding   = Column(Vector(384))                       # all-MiniLM-L6-v2 dims
    source      = Column(String, nullable=True)             # file path / URL / "faq"
    source_type = Column(String, nullable=True)             # pdf | url | faq | db
    metadata_   = Column("metadata", JSON, default={})
    created_at  = Column(DateTime(timezone=True), server_default=func.now())