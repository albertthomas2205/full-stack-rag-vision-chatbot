from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# =========================
# AUTH
# =========================

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str


# =========================
# USER
# =========================

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True


# =========================
# CHAT
# =========================

class ChatRequest(BaseModel):
    user_id: int
    message: str
    conversation_id: Optional[int] = None
    use_rag: Optional[bool] = True          # ← NEW
    rag_source_type: Optional[str] = None   # ← NEW

class ChatResponse(BaseModel):
    conversation_id: int
    response: str


# =========================
# CONVERSATION / MESSAGE
# =========================

class ConversationResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    first_message: Optional[str] = None

    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True


# =========================
# RAG INGEST
# =========================

class URLIngestRequest(BaseModel):
    url: str

class FAQItem(BaseModel):
    question: str
    answer: str

class FAQIngestRequest(BaseModel):
    faqs: List[FAQItem]

class DBRecordsIngestRequest(BaseModel):
    records: List[dict]
    fields: List[str]
    table_name: Optional[str] = "records"

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    source_type: Optional[str] = None