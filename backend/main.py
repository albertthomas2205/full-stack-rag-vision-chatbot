
# from fastapi import FastAPI, Depends, HTTPException
# from sqlalchemy.orm import Session
# from database import Base, engine, get_db
# from schemas import (
#     UserCreate,
#     UserResponse,
#     ChatRequest,
#     ChatResponse,
#     ConversationResponse,
#     MessageResponse
# )
# import crud
# import models
# import ai_service
# from fastapi.middleware.cors import CORSMiddleware
# from schemas import RegisterRequest, LoginRequest

# app = FastAPI()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000","http://192.168.0.216:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# Base.metadata.create_all(bind=engine)

# # =========================
# # USER APIs
# # =========================


# @app.post("/register")
# def register(request: RegisterRequest, db: Session = Depends(get_db)):
#     try:
#         return crud.register_user(
#             db,
#             request.username,
#             request.email,
#             request.password
#         )
#     except Exception as e:
#         print("REGISTER ERROR:", e)
#         raise HTTPException(status_code=500, detail=str(e))
    

# @app.post("/login", response_model=UserResponse)
# def login(request: LoginRequest, db: Session = Depends(get_db)):

#     user = crud.authenticate_user(
#         db,
#         request.email,
#         request.password
#     )

#     if not user:
#         raise HTTPException(status_code=401, detail="Invalid email or password")

#     return user



# @app.get("/users/{user_id}", response_model=UserResponse)
# def get_user(user_id: int, db: Session = Depends(get_db)):
#     user = crud.get_user(db, user_id)
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     return user


# # =========================
# # CHAT API
# # =========================

# @app.post("/chat", response_model=ChatResponse)
# def chat(request: ChatRequest, db: Session = Depends(get_db)):

#     if request.conversation_id:
#         conversation = crud.get_conversation(db, request.conversation_id)
#         if not conversation:
#             raise HTTPException(status_code=404, detail="Conversation not found")
#     else:
#         conversation = crud.create_conversation(db, request.user_id)

#     crud.create_message(db, conversation.id, "user", request.message)

#     messages = crud.get_conversation_messages(db, conversation.id)

#     formatted_messages = [
#         {"role": msg.role, "content": msg.content}
#         for msg in messages
#     ]

#     ai_response = ai_service.generate_ai_response(formatted_messages)

#     crud.create_message(db, conversation.id, "assistant", ai_response)

#     return ChatResponse(
#         conversation_id=conversation.id,
#         response=ai_response
#     )


# # =========================
# # CONVERSATION APIs
# # =========================

# @app.get("/conversations/{user_id}", response_model=list[ConversationResponse])
# def get_user_conversations(user_id: int, db: Session = Depends(get_db)):
#     return crud.get_user_conversations(db, user_id)


# @app.get("/messages/{conversation_id}", response_model=list[MessageResponse])
# def get_messages(conversation_id: int, db: Session = Depends(get_db)):
#     return crud.get_conversation_messages(db, conversation_id)

# import json
# from fastapi.responses import StreamingResponse

# @app.post("/chat/stream")
# def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):

#     # Set up conversation
#     if request.conversation_id:
#         conversation = crud.get_conversation(db, request.conversation_id)
#         if not conversation:
#             raise HTTPException(status_code=404, detail="Conversation not found")
#     else:
#         conversation = crud.create_conversation(db, request.user_id)

#     crud.create_message(db, conversation.id, "user", request.message)

#     messages = crud.get_conversation_messages(db, conversation.id)
#     formatted_messages = [
#         {"role": msg.role, "content": msg.content}
#         for msg in messages
#     ]

#     def event_generator():
#         full_response = ""

#         # First, send the conversation_id so frontend knows it
#         yield f"data: {json.dumps({'conversation_id': conversation.id, 'type': 'init'})}\n\n"

#         for token, done in ai_service.generate_ai_response_stream(formatted_messages):
#             full_response += token
#             yield f"data: {json.dumps({'token': token, 'type': 'token'})}\n\n"

#             if done:
#                 # Save complete response to DB once streaming finishes
#                 crud.create_message(db, conversation.id, "assistant", full_response)
#                 yield f"data: {json.dumps({'type': 'done'})}\n\n"
#                 break

#     return StreamingResponse(
#         event_generator(),
#         media_type="text/event-stream",
#         headers={
#             "Cache-Control": "no-cache",
#             "X-Accel-Buffering": "no",   # important if behind nginx
#         }
#     )


# from fastapi import FastAPI, Depends, HTTPException
# from sqlalchemy.orm import Session
# from database import Base, engine, get_db
# from schemas import (
#     UserCreate,
#     UserResponse,
#     ChatRequest,
#     ChatResponse,
#     ConversationResponse,
#     MessageResponse
# )
# import crud
# import models
# import ai_service
# from fastapi.middleware.cors import CORSMiddleware
# from schemas import RegisterRequest, LoginRequest

# app = FastAPI()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://192.168.0.216:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# Base.metadata.create_all(bind=engine)

# # ✅ Max messages to send to Groq (avoid token limit)
# MAX_HISTORY = 20


# # =========================
# # USER APIs
# # =========================

# @app.post("/register")
# def register(request: RegisterRequest, db: Session = Depends(get_db)):
#     try:
#         return crud.register_user(
#             db,
#             request.username,
#             request.email,
#             request.password
#         )
#     except Exception as e:
#         print("REGISTER ERROR:", e)
#         raise HTTPException(status_code=500, detail=str(e))


# @app.post("/login", response_model=UserResponse)
# def login(request: LoginRequest, db: Session = Depends(get_db)):
#     user = crud.authenticate_user(db, request.email, request.password)
#     if not user:
#         raise HTTPException(status_code=401, detail="Invalid email or password")
#     return user


# @app.get("/users/{user_id}", response_model=UserResponse)
# def get_user(user_id: int, db: Session = Depends(get_db)):
#     user = crud.get_user(db, user_id)
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     return user


# # =========================
# # CHAT API
# # =========================

# @app.post("/chat", response_model=ChatResponse)
# def chat(request: ChatRequest, db: Session = Depends(get_db)):

#     if request.conversation_id:
#         conversation = crud.get_conversation(db, request.conversation_id)
#         if not conversation:
#             raise HTTPException(status_code=404, detail="Conversation not found")
#     else:
#         conversation = crud.create_conversation(db, request.user_id)

#     crud.create_message(db, conversation.id, "user", request.message)

#     messages = crud.get_conversation_messages(db, conversation.id)

#     # ✅ Trim to last MAX_HISTORY messages to avoid token limits
#     formatted_messages = [
#         {"role": msg.role, "content": msg.content}
#         for msg in messages
#     ][-MAX_HISTORY:]

#     ai_response = ai_service.generate_ai_response(formatted_messages)

#     crud.create_message(db, conversation.id, "assistant", ai_response)

#     return ChatResponse(
#         conversation_id=conversation.id,
#         response=ai_response
#     )


# # =========================
# # CONVERSATION APIs
# # =========================

# @app.get("/conversations/{user_id}", response_model=list[ConversationResponse])
# def get_user_conversations(user_id: int, db: Session = Depends(get_db)):
#     return crud.get_user_conversations(db, user_id)


# @app.get("/messages/{conversation_id}", response_model=list[MessageResponse])
# def get_messages(conversation_id: int, db: Session = Depends(get_db)):
#     return crud.get_conversation_messages(db, conversation_id)


# import json
# from fastapi.responses import StreamingResponse


# @app.post("/chat/stream")
# def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):

#     if request.conversation_id:
#         conversation = crud.get_conversation(db, request.conversation_id)
#         if not conversation:
#             raise HTTPException(status_code=404, detail="Conversation not found")
#     else:
#         conversation = crud.create_conversation(db, request.user_id)

#     crud.create_message(db, conversation.id, "user", request.message)

#     messages = crud.get_conversation_messages(db, conversation.id)

#     # ✅ Trim to last MAX_HISTORY messages to avoid token limits
#     formatted_messages = [
#         {"role": msg.role, "content": msg.content}
#         for msg in messages
#     ][-MAX_HISTORY:]

#     def event_generator():
#         full_response = ""

#         yield f"data: {json.dumps({'conversation_id': conversation.id, 'type': 'init'})}\n\n"

#         for token, done in ai_service.generate_ai_response_stream(formatted_messages):
#             full_response += token
#             yield f"data: {json.dumps({'token': token, 'type': 'token'})}\n\n"

#             if done:
#                 crud.create_message(db, conversation.id, "assistant", full_response)
#                 yield f"data: {json.dumps({'type': 'done'})}\n\n"
#                 break

#     return StreamingResponse(
#         event_generator(),
#         media_type="text/event-stream",
#         headers={
#             "Cache-Control": "no-cache",
#             "X-Accel-Buffering": "no",
#         }
#     )


# ```

# ---

# ## 🧠 How Memory Works in Your App
# ```
# User sends message
#       ↓
# Saved to DB (crud.create_message)
#       ↓
# All messages fetched from DB
#       ↓
# System prompt prepended (ai_service)
#       ↓
# Full history sent to Groq ✅
#       ↓
# Groq remembers everything!



import json
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import Base, engine, get_db, create_vector_index
from schemas import (
    UserCreate, UserResponse,
    ChatRequest, ChatResponse,
    ConversationResponse, MessageResponse,
    RegisterRequest, LoginRequest,
    URLIngestRequest, FAQIngestRequest, DBRecordsIngestRequest, SearchRequest,
)
import crud
import models
import ai_service
import rag_service

app = FastAPI(title="Groq RAG Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://192.168.0.216:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_HISTORY = 20


# ─────────────────────────────────────────────
# STARTUP
# ─────────────────────────────────────────────
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)   # creates all tables incl. documents
    create_vector_index()                   # creates HNSW index on embedding col
    rag_service.get_embedder()              # pre-load embedding model


# =========================
# USER APIs  (unchanged)
# =========================

@app.post("/register")
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    try:
        return crud.register_user(db, request.username, request.email, request.password)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/login", response_model=UserResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, request.email, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return user


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# =========================
# CHAT APIs  (RAG-enhanced)
# =========================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    if request.conversation_id:
        conversation = crud.get_conversation(db, request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = crud.create_conversation(db, request.user_id)

    crud.create_message(db, conversation.id, "user", request.message)

    messages = crud.get_conversation_messages(db, conversation.id)
    formatted_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in messages
    ][-MAX_HISTORY:]

    # ✅ Inject RAG context if enabled
    rag_context = ""
    if request.use_rag:
        rag_context = rag_service.build_rag_context(
            db, request.message, source_type=request.rag_source_type
        )

    ai_response = ai_service.generate_ai_response(formatted_messages, rag_context=rag_context)
    crud.create_message(db, conversation.id, "assistant", ai_response)

    return ChatResponse(conversation_id=conversation.id, response=ai_response)


@app.post("/chat/stream")
def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):
    if request.conversation_id:
        conversation = crud.get_conversation(db, request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = crud.create_conversation(db, request.user_id)

    crud.create_message(db, conversation.id, "user", request.message)

    messages = crud.get_conversation_messages(db, conversation.id)
    formatted_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in messages
    ][-MAX_HISTORY:]

    # ✅ Inject RAG context if enabled
    rag_context = ""
    if request.use_rag:
        rag_context = rag_service.build_rag_context(
            db, request.message, source_type=request.rag_source_type
        )

    def event_generator():
        full_response = ""
        yield f"data: {json.dumps({'conversation_id': conversation.id, 'type': 'init'})}\n\n"

        for token, done in ai_service.generate_ai_response_stream(formatted_messages, rag_context=rag_context):
            full_response += token
            yield f"data: {json.dumps({'token': token, 'type': 'token'})}\n\n"

            if done:
                crud.create_message(db, conversation.id, "assistant", full_response)
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                break

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )




# =========================
# CONVERSATION APIs (unchanged)
# =========================

@app.get("/conversations/{user_id}", response_model=list[ConversationResponse])
def get_user_conversations(user_id: int, db: Session = Depends(get_db)):
    return crud.get_user_conversations(db, user_id)


@app.get("/messages/{conversation_id}", response_model=list[MessageResponse])
def get_messages(conversation_id: int, db: Session = Depends(get_db)):
    return crud.get_conversation_messages(db, conversation_id)


# =========================
# RAG INGEST APIs
# =========================

@app.post("/ingest/pdf")
async def ingest_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a PDF and add it to the knowledge base."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted.")
    file_bytes = await file.read()
    count = rag_service.ingest_pdf(db, file_bytes, filename=file.filename)
    return {"status": "ok", "chunks_ingested": count, "source": file.filename}


@app.post("/ingest/url")
def ingest_url(request: URLIngestRequest, db: Session = Depends(get_db)):
    """Scrape a URL and add its content to the knowledge base."""
    try:
        count = rag_service.ingest_url(db, request.url)
    except Exception as e:
        raise HTTPException(400, f"Failed to fetch URL: {e}")
    return {"status": "ok", "chunks_ingested": count, "source": request.url}


@app.post("/ingest/faq")
def ingest_faq(request: FAQIngestRequest, db: Session = Depends(get_db)):
    """Add FAQ question-answer pairs to the knowledge base."""
    faqs = [f.dict() for f in request.faqs]
    count = rag_service.ingest_faq(db, faqs)
    return {"status": "ok", "chunks_ingested": count}


@app.post("/ingest/db-records")
def ingest_db_records(request: DBRecordsIngestRequest, db: Session = Depends(get_db)):
    """Push database records as text into the knowledge base."""
    count = rag_service.ingest_db_records(
        db, request.records, request.fields, request.table_name
    )
    return {"status": "ok", "chunks_ingested": count, "table": request.table_name}


# =========================
# RAG MANAGEMENT APIs
# =========================

@app.post("/rag/search")
def rag_search(request: SearchRequest, db: Session = Depends(get_db)):
    """Debug endpoint: see which chunks would be retrieved for a query."""
    results = rag_service.retrieve_context(
        db, request.query, top_k=request.top_k, source_type=request.source_type
    )
    return {"results": results}


@app.get("/rag/sources")
def list_sources(db: Session = Depends(get_db)):
    """List all ingested sources in the knowledge base."""
    return {"sources": crud.get_all_sources(db)}


@app.delete("/rag/sources/{source}")
def delete_source(source: str, db: Session = Depends(get_db)):
    """Remove all chunks from a specific source."""
    deleted = crud.delete_source(db, source)
    return {"status": "ok", "chunks_deleted": deleted}


# 1. Upload image file + ask a question (non-streaming)
@app.post("/chat/image")
async def chat_with_image(
    question: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    
    print("Received image question:....................................", question)
    """Send an image + question to VLM and get a text response."""
    allowed = ["image/jpeg", "image/png", "image/webp", "image/gif"]
    if file.content_type not in allowed:
        raise HTTPException(400, f"Unsupported image type. Allowed: {allowed}")

    image_bytes = await file.read()
    answer = ai_service.generate_vision_response(
        question=question,
        image_bytes=image_bytes,
        mime_type=file.content_type
    )
    return {"answer": answer}


# 2. Upload image file + ask a question (streaming)
@app.post("/chat/image/stream")
async def chat_with_image_stream(
    question: str,
    file: UploadFile = File(...),
):
    print("Received image question:", question)

    """Stream VLM response token by token for an uploaded image."""
    allowed = ["image/jpeg", "image/png", "image/webp", "image/gif"]
    if file.content_type not in allowed:
        raise HTTPException(400, f"Unsupported image type. Allowed: {allowed}")

    image_bytes = await file.read()

    def event_generator():
        for token, done in ai_service.generate_vision_response_stream(
            question=question,
            image_bytes=image_bytes,
            mime_type=file.content_type
        ):
            yield f"data: {json.dumps({'token': token, 'type': 'token'})}\n\n"
            if done:
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                break

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )


# 3. Public image URL + question (non-streaming)
class ImageURLRequest(BaseModel):
    image_url: str
    question: str

@app.post("/chat/image-url")
def chat_with_image_url(request: ImageURLRequest):
    """Send a public image URL + question to VLM."""
    answer = ai_service.generate_vision_response_from_url(
        question=request.question,
        image_url=request.image_url
    )
    return {"answer": answer}