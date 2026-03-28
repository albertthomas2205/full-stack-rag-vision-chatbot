# Full-Stack RAG Vision Chatbot

A full-stack chatbot with user accounts, conversation history, retrieval-augmented generation (RAG), and image Q/A. The backend is FastAPI + PostgreSQL (pgvector), and the frontend is Next.js.

**Project Structure**
- `backend/` FastAPI service, database models, RAG ingestion, and Groq client
- `frontend/ai-chatbot-frontend/` Next.js UI
- `frontend/legacy/` Archived prototype files and assets
- `.env.example` Environment variable template

**Features**
- User registration, login, conversations, and message history
- Streaming chat responses (SSE)
- RAG ingestion from PDF, URL, FAQ, and DB records
- Image Q/A via Groq VLM endpoints
- PostgreSQL + pgvector semantic search

**Prerequisites**
- Python 3.10+
- Node 18+
- PostgreSQL 14+ with `pgvector` extension available
- Groq API key

**Environment**
Use `.env.example` as a template to create `.env`, then fill in your values. Keep `.env` out of version control.

Required variables:
```
DATABASE_URL=postgresql://user:password@localhost:5432/ai_chatbotdb
GROQ_API_KEY=YOUR_GROQ_API_KEY
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_VLM_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
```

**Backend**
From the repo root:
```
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
On startup the service creates tables and the pgvector index. Your database user must have permission to run `CREATE EXTENSION`.

**Frontend**
```
cd frontend/ai-chatbot-frontend
npm install
npm run dev
```
The UI expects the API at `http://localhost:8000`. If you change the backend port or host, update the base URL in `frontend/ai-chatbot-frontend/lib/axios.ts` or set `NEXT_PUBLIC_API_URL` for the helper in `frontend/ai-chatbot-frontend/lib/api.ts`.

**API Overview**
Core endpoints:
- `POST /register`
- `POST /login`
- `POST /chat`
- `POST /chat/stream`
- `GET /conversations/{user_id}`
- `GET /messages/{conversation_id}`

RAG ingestion and management:
- `POST /ingest/pdf`
- `POST /ingest/url`
- `POST /ingest/faq`
- `POST /ingest/db-records`
- `POST /rag/search`
- `GET /rag/sources`
- `DELETE /rag/sources/{source}`

Vision endpoints:
- `POST /chat/image`
- `POST /chat/image/stream`
- `POST /chat/image-url`

**Notes**
- The backend uses local embeddings via `sentence-transformers` and stores vectors in PostgreSQL with pgvector.
- Streaming endpoints use Server-Sent Events (SSE).
