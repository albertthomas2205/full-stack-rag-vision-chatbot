"""
rag_service.py
Handles: chunking → embedding → ingest → retrieval
Supports: PDF, URL, FAQ dicts, DB records
"""

import re
import tempfile
import os
from typing import List, Optional

import fitz                          # PyMuPDF — PDF parsing
import requests
from bs4 import BeautifulSoup
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session
from sqlalchemy import text

from models import Document

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
EMBED_MODEL   = "all-MiniLM-L6-v2"   # free, local, 384-dim
CHUNK_SIZE    = 500
CHUNK_OVERLAP = 50
TOP_K         = 5

# Singleton embedder (loaded once at startup)
_embedder: Optional[SentenceTransformer] = None

def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMBED_MODEL)
    return _embedder


# ─────────────────────────────────────────────
# CHUNKING
# ─────────────────────────────────────────────
def chunk_text(text_: str) -> List[str]:
    text_ = re.sub(r"\s+", " ", text_).strip()
    chunks, start = [], 0
    while start < len(text_):
        chunks.append(text_[start : start + CHUNK_SIZE])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return [c for c in chunks if len(c.strip()) > 30]


# ─────────────────────────────────────────────
# LOADERS
# ─────────────────────────────────────────────
def load_pdf_bytes(file_bytes: bytes) -> str:
    """Extract text from PDF bytes (from FastAPI UploadFile)."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    try:
        doc = fitz.open(tmp_path)
        return "\n".join(page.get_text() for page in doc)
    finally:
        os.unlink(tmp_path)


def load_url(url: str) -> str:
    """Scrape visible text from a webpage."""
    resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)


def load_faq(faqs: List[dict]) -> List[str]:
    """Convert FAQ list [{"question":..,"answer":..}] to text chunks."""
    return [f"Q: {f['question']}\nA: {f['answer']}" for f in faqs]


def load_db_records(records: List[dict], fields: List[str]) -> List[str]:
    """Turn DB rows into text using selected fields."""
    return [" | ".join(f"{k}: {row.get(k, '')}" for k in fields) for row in records]


# ─────────────────────────────────────────────
# INGEST
# ─────────────────────────────────────────────
def _ingest_chunks(db: Session, chunks: List[str], source: str, source_type: str, metadata: dict = {}):
    if not chunks:
        return 0

    embedder = get_embedder()
    embeddings = embedder.encode(chunks, show_progress_bar=False).tolist()

    for chunk, emb in zip(chunks, embeddings):
        doc = Document(
            content=chunk,
            embedding=emb,
            source=source,
            source_type=source_type,
            metadata_=metadata
        )
        db.add(doc)

    db.commit()
    return len(chunks)


def ingest_pdf(db: Session, file_bytes: bytes, filename: str) -> int:
    text_ = load_pdf_bytes(file_bytes)
    chunks = chunk_text(text_)
    return _ingest_chunks(db, chunks, source=filename, source_type="pdf")


def ingest_url(db: Session, url: str) -> int:
    text_ = load_url(url)
    chunks = chunk_text(text_)
    return _ingest_chunks(db, chunks, source=url, source_type="url")


def ingest_faq(db: Session, faqs: List[dict]) -> int:
    chunks = load_faq(faqs)
    return _ingest_chunks(db, chunks, source="faq", source_type="faq")


def ingest_db_records(db: Session, records: List[dict], fields: List[str], table_name: str = "records") -> int:
    chunks = load_db_records(records, fields)
    return _ingest_chunks(db, chunks, source=table_name, source_type="db")


# ─────────────────────────────────────────────
# RETRIEVAL
# ─────────────────────────────────────────────
def retrieve_context(db: Session, query: str, top_k: int = TOP_K, source_type: Optional[str] = None) -> List[dict]:
    """Find the most relevant chunks for a query using cosine similarity."""
    embedder = get_embedder()
    query_emb = embedder.encode([query])[0].tolist()

    # Build raw SQL for pgvector cosine search
    filter_clause = "AND source_type = :source_type" if source_type else ""
    sql = text(f"""
        SELECT content, source, source_type,
               1 - (embedding <=> CAST(:emb AS vector)) AS similarity
        FROM documents
        WHERE 1=1 {filter_clause}
        ORDER BY embedding <=> CAST(:emb AS vector)
        LIMIT :top_k
    """)

    params = {"emb": str(query_emb), "top_k": top_k}
    if source_type:
        params["source_type"] = source_type

    rows = db.execute(sql, params).fetchall()
    return [{"content": r.content, "source": r.source, "source_type": r.source_type, "similarity": r.similarity} for r in rows]


def build_rag_context(db: Session, query: str, source_type: Optional[str] = None) -> str:
    """Return a formatted context string to inject into the system prompt."""
    results = retrieve_context(db, query, source_type=source_type)
    if not results:
        return ""

    parts = []
    for i, r in enumerate(results, 1):
        parts.append(f"[{i}] ({r['source_type']} — {r['source'][:60]})\n{r['content']}")

    return "\n\n---\n\n".join(parts)