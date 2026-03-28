
# import os
# import json
# import requests
# from dotenv import load_dotenv

# load_dotenv()

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# GROQ_MODEL   = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
# GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

# BASE_SYSTEM_PROMPT = """You are a helpful, friendly and intelligent AI assistant.
# You have a good memory and remember everything the user has told you in this conversation.
# Always respond clearly and concisely.
# If the user tells you their name, preferences, or any personal details — remember and use them.
# Be conversational and engaging.
# IMPORTANT: Never use markdown formatting in your responses.
# Never use *, **, ***, bullet points, #, ##, or any special characters for formatting.
# Never use hyphens as bullet points.
# Always write in plain sentences and paragraphs only.
# No lists, no bold, no italics, no symbols."""

# RAG_SYSTEM_PROMPT = """{base}

# You also have access to a knowledge base. When answering, use ONLY the context below if it is relevant.
# If the context does not contain the answer, rely on your general knowledge and say so.

# KNOWLEDGE BASE CONTEXT:
# {context}
# """


# def build_system_prompt(rag_context: str = "") -> dict:
#     """Build system message — with or without RAG context."""
#     if rag_context:
#         content = RAG_SYSTEM_PROMPT.format(base=BASE_SYSTEM_PROMPT, context=rag_context)
#     else:
#         content = BASE_SYSTEM_PROMPT
#     return {"role": "system", "content": content}


# def build_messages(messages: list, rag_context: str = "") -> list:
#     """Prepend system prompt (with optional RAG context) to conversation."""
#     system_msg = build_system_prompt(rag_context)

#     # Remove any existing system message to avoid duplication
#     filtered = [m for m in messages if m.get("role") != "system"]
#     return [system_msg] + filtered


# def generate_ai_response(messages: list, rag_context: str = "") -> str:
#     """Non-streaming response from Groq API."""
#     headers = {
#         "Authorization": f"Bearer {GROQ_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     payload = {
#         "model": GROQ_MODEL,
#         "messages": build_messages(messages, rag_context),
#         "stream": False,
#         "temperature": 0.7
#     }
#     response = requests.post(GROQ_URL, headers=headers, json=payload)
#     response.raise_for_status()
#     return response.json()["choices"][0]["message"]["content"]


# def generate_ai_response_stream(messages: list, rag_context: str = ""):
#     """Generator that yields (token, done) tuples from Groq streaming API."""
#     headers = {
#         "Authorization": f"Bearer {GROQ_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     payload = {
#         "model": GROQ_MODEL,
#         "messages": build_messages(messages, rag_context),
#         "stream": True,
#         "temperature": 0.7
#     }

#     response = requests.post(GROQ_URL, headers=headers, json=payload, stream=True)
#     response.raise_for_status()

#     for line in response.iter_lines():
#         if not line:
#             continue
#         line = line.decode("utf-8")

#         if line == "data: [DONE]":
#             yield "", True
#             break

#         if line.startswith("data: "):
#             data = json.loads(line[6:])
#             token = data["choices"][0]["delta"].get("content", "")
#             done  = data["choices"][0]["finish_reason"] is not None
#             yield token, done

# import os
# import json
# import base64
# import requests
# import io
# from dotenv import load_dotenv
# from PIL import Image

# load_dotenv()

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# GROQ_MODEL   = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
# GROQ_VLM     = os.getenv("GROQ_VLM_MODEL", "llama-3.2-11b-vision-preview")
# GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

# BASE_SYSTEM_PROMPT = """You are a helpful, friendly and intelligent AI assistant.
# You have a good memory and remember everything the user has told you in this conversation.
# Always respond clearly and concisely.
# If the user tells you their name, preferences, or any personal details — remember and use them.
# Be conversational and engaging.
# IMPORTANT: Never use markdown formatting in your responses.
# Never use *, **, ***, bullet points, #, ##, or any special characters for formatting.
# Never use hyphens as bullet points.
# Always write in plain sentences and paragraphs only.
# No lists, no bold, no italics, no symbols."""

# RAG_SYSTEM_PROMPT = """{base}

# You also have access to a knowledge base. When answering, use ONLY the context below if it is relevant.
# If the context does not contain the answer, rely on your general knowledge and say so.

# KNOWLEDGE BASE CONTEXT:
# {context}
# """

# def build_system_prompt(rag_context: str = "") -> dict:
#     if rag_context:
#         content = RAG_SYSTEM_PROMPT.format(base=BASE_SYSTEM_PROMPT, context=rag_context)
#     else:
#         content = BASE_SYSTEM_PROMPT
#     return {"role": "system", "content": content}

# def build_messages(messages: list, rag_context: str = "") -> list:
#     system_msg = build_system_prompt(rag_context)
#     filtered = [m for m in messages if m.get("role") != "system"]
#     return [system_msg] + filtered

# def generate_ai_response(messages: list, rag_context: str = "") -> str:
#     headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
#     payload = {"model": GROQ_MODEL, "messages": build_messages(messages, rag_context), "stream": False, "temperature": 0.7}
#     response = requests.post(GROQ_URL, headers=headers, json=payload)
#     if response.status_code != 200:
#         print("GROQ LLM ERROR:", response.status_code, response.text)
#     response.raise_for_status()
#     return response.json()["choices"][0]["message"]["content"]

# def generate_ai_response_stream(messages: list, rag_context: str = ""):
#     headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
#     payload = {"model": GROQ_MODEL, "messages": build_messages(messages, rag_context), "stream": True, "temperature": 0.7}
#     response = requests.post(GROQ_URL, headers=headers, json=payload, stream=True)
#     if response.status_code != 200:
#         print("GROQ LLM STREAM ERROR:", response.status_code, response.text)
#     response.raise_for_status()
#     for line in response.iter_lines():
#         if not line:
#             continue
#         line = line.decode("utf-8")
#         if line == "data: [DONE]":
#             yield "", True
#             break
#         if line.startswith("data: "):
#             try:
#                 data = json.loads(line[6:])
#                 token = data["choices"][0]["delta"].get("content", "")
#                 done = data["choices"][0]["finish_reason"] is not None
#                 yield token, done
#             except (json.JSONDecodeError, KeyError, IndexError):
#                 continue

# def compress_image(image_bytes: bytes) -> bytes:
#     img = Image.open(io.BytesIO(image_bytes))
#     if img.mode in ("RGBA", "P", "LA", "L"):
#         img = img.convert("RGB")
#     max_dim = 1024
#     w, h = img.size
#     if max(w, h) > max_dim:
#         ratio = max_dim / max(w, h)
#         img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
#     output = io.BytesIO()
#     quality = 85
#     img.save(output, format="JPEG", quality=quality)
#     while output.tell() > 500 * 1024 and quality > 20:
#         output = io.BytesIO()
#         quality -= 10
#         img.save(output, format="JPEG", quality=quality)
#     output.seek(0)
#     return output.read()

# def encode_image_to_base64(image_bytes: bytes) -> str:
#     return base64.b64encode(image_bytes).decode("utf-8")

# def build_vision_message(question: str, image_bytes: bytes, mime_type: str = "image/jpeg") -> list:
#     # FIX: Groq VLM does NOT support separate system role — merged into user message
#     base64_image = encode_image_to_base64(image_bytes)
#     return [
#         {
#             "role": "user",
#             "content": [
#                 {"type": "text", "text": f"{BASE_SYSTEM_PROMPT}\n\n{question}"},
#                 {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}}
#             ]
#         }
#     ]

# def build_vision_message_from_url(question: str, image_url: str) -> list:
#     # FIX: Groq VLM does NOT support separate system role — merged into user message
#     return [
#         {
#             "role": "user",
#             "content": [
#                 {"type": "text", "text": f"{BASE_SYSTEM_PROMPT}\n\n{question}"},
#                 {"type": "image_url", "image_url": {"url": image_url}}
#             ]
#         }
#     ]

# def generate_vision_response(question: str, image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
#     image_bytes = compress_image(image_bytes)
#     mime_type = "image/jpeg"
#     headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
#     payload = {"model": GROQ_VLM, "messages": build_vision_message(question, image_bytes, mime_type), "stream": False, "temperature": 0.7, "max_tokens": 1024}
#     response = requests.post(GROQ_URL, headers=headers, json=payload)
#     if response.status_code != 200:
#         print("GROQ VLM ERROR:", response.status_code, response.text)
#     response.raise_for_status()
#     return response.json()["choices"][0]["message"]["content"]

# def generate_vision_response_from_url(question: str, image_url: str) -> str:
#     headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
#     payload = {"model": GROQ_VLM, "messages": build_vision_message_from_url(question, image_url), "stream": False, "temperature": 0.7, "max_tokens": 1024}
#     response = requests.post(GROQ_URL, headers=headers, json=payload)
#     if response.status_code != 200:
#         print("GROQ VLM URL ERROR:", response.status_code, response.text)
#     response.raise_for_status()
#     return response.json()["choices"][0]["message"]["content"]

# def generate_vision_response_stream(question: str, image_bytes: bytes, mime_type: str = "image/jpeg"):
#     image_bytes = compress_image(image_bytes)
#     mime_type = "image/jpeg"
#     headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
#     payload = {"model": GROQ_VLM, "messages": build_vision_message(question, image_bytes, mime_type), "stream": True, "temperature": 0.7, "max_tokens": 1024}
#     response = requests.post(GROQ_URL, headers=headers, json=payload, stream=True)
#     if response.status_code != 200:
#         print("GROQ VLM STREAM ERROR:", response.status_code, response.text)
#     response.raise_for_status()
#     for line in response.iter_lines():
#         if not line:
#             continue
#         line = line.decode("utf-8")
#         if line == "data: [DONE]":
#             yield "", True
#             break
#         if line.startswith("data: "):
#             try:
#                 data = json.loads(line[6:])
#                 token = data["choices"][0]["delta"].get("content", "")
#                 done = data["choices"][0]["finish_reason"] is not None
#                 yield token, done
#             except (json.JSONDecodeError, KeyError, IndexError):
#                 continue



import os
import json
import base64
import requests
import io
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL   = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_VLM     = os.getenv("GROQ_VLM_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

BASE_SYSTEM_PROMPT = """You are a helpful, friendly and intelligent AI assistant.
You have a good memory and remember everything the user has told you in this conversation.
Always respond clearly and concisely.
If the user tells you their name, preferences, or any personal details — remember and use them.
Be conversational and engaging.
IMPORTANT: Never use markdown formatting in your responses.
Never use *, **, ***, bullet points, #, ##, or any special characters for formatting.
Never use hyphens as bullet points.
Always write in plain sentences and paragraphs only.
No lists, no bold, no italics, no symbols."""

RAG_SYSTEM_PROMPT = """{base}

You also have access to a knowledge base. When answering, use ONLY the context below if it is relevant.
If the context does not contain the answer, rely on your general knowledge and say so.

KNOWLEDGE BASE CONTEXT:
{context}
"""

def build_system_prompt(rag_context: str = "") -> dict:
    if rag_context:
        content = RAG_SYSTEM_PROMPT.format(base=BASE_SYSTEM_PROMPT, context=rag_context)
    else:
        content = BASE_SYSTEM_PROMPT
    return {"role": "system", "content": content}

def build_messages(messages: list, rag_context: str = "") -> list:
    system_msg = build_system_prompt(rag_context)
    filtered = [m for m in messages if m.get("role") != "system"]
    return [system_msg] + filtered

def generate_ai_response(messages: list, rag_context: str = "") -> str:
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": GROQ_MODEL, "messages": build_messages(messages, rag_context), "stream": False, "temperature": 0.7}
    response = requests.post(GROQ_URL, headers=headers, json=payload)
    if response.status_code != 200:
        print("GROQ LLM ERROR:", response.status_code, response.text)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def generate_ai_response_stream(messages: list, rag_context: str = ""):
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": GROQ_MODEL, "messages": build_messages(messages, rag_context), "stream": True, "temperature": 0.7}
    response = requests.post(GROQ_URL, headers=headers, json=payload, stream=True)
    if response.status_code != 200:
        print("GROQ LLM STREAM ERROR:", response.status_code, response.text)
    response.raise_for_status()
    for line in response.iter_lines():
        if not line:
            continue
        line = line.decode("utf-8")
        if line == "data: [DONE]":
            yield "", True
            break
        if line.startswith("data: "):
            try:
                data = json.loads(line[6:])
                token = data["choices"][0]["delta"].get("content", "")
                done = data["choices"][0]["finish_reason"] is not None
                yield token, done
            except (json.JSONDecodeError, KeyError, IndexError):
                continue

def compress_image(image_bytes: bytes) -> bytes:
    img = Image.open(io.BytesIO(image_bytes))
    if img.mode in ("RGBA", "P", "LA", "L"):
        img = img.convert("RGB")
    max_dim = 1024
    w, h = img.size
    if max(w, h) > max_dim:
        ratio = max_dim / max(w, h)
        img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
    output = io.BytesIO()
    quality = 85
    img.save(output, format="JPEG", quality=quality)
    while output.tell() > 500 * 1024 and quality > 20:
        output = io.BytesIO()
        quality -= 10
        img.save(output, format="JPEG", quality=quality)
    output.seek(0)
    return output.read()

def encode_image_to_base64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")

# ──────────────────────────────────────────────────────────────
# UPDATED VISION FUNCTIONS (using the new working model)
# ──────────────────────────────────────────────────────────────

def build_vision_message(question: str, image_bytes: bytes, mime_type: str = "image/jpeg") -> list:
    base64_image = encode_image_to_base64(image_bytes)
    return [
        {"role": "system", "content": BASE_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": question},
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}}
            ]
        }
    ]

def build_vision_message_from_url(question: str, image_url: str) -> list:
    return [
        {"role": "system", "content": BASE_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": question},
                {"type": "image_url", "image_url": {"url": image_url}}
            ]
        }
    ]

def generate_vision_response(question: str, image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    image_bytes = compress_image(image_bytes)
    mime_type = "image/jpeg"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_VLM,
        "messages": build_vision_message(question, image_bytes, mime_type),
        "stream": False,
        "temperature": 0.7,
        "max_tokens": 1024
    }
    response = requests.post(GROQ_URL, headers=headers, json=payload)
    if response.status_code != 200:
        print("GROQ VLM ERROR:", response.status_code, response.text)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def generate_vision_response_from_url(question: str, image_url: str) -> str:
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_VLM,
        "messages": build_vision_message_from_url(question, image_url),
        "stream": False,
        "temperature": 0.7,
        "max_tokens": 1024
    }
    response = requests.post(GROQ_URL, headers=headers, json=payload)
    if response.status_code != 200:
        print("GROQ VLM URL ERROR:", response.status_code, response.text)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def generate_vision_response_stream(question: str, image_bytes: bytes, mime_type: str = "image/jpeg"):
    image_bytes = compress_image(image_bytes)
    mime_type = "image/jpeg"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_VLM,
        "messages": build_vision_message(question, image_bytes, mime_type),
        "stream": True,
        "temperature": 0.7,
        "max_tokens": 1024
    }
    response = requests.post(GROQ_URL, headers=headers, json=payload, stream=True)
    if response.status_code != 200:
        print("GROQ VLM STREAM ERROR:", response.status_code, response.text)
    response.raise_for_status()
    for line in response.iter_lines():
        if not line:
            continue
        line = line.decode("utf-8")
        if line == "data: [DONE]":
            yield "", True
            break
        if line.startswith("data: "):
            try:
                data = json.loads(line[6:])
                token = data["choices"][0]["delta"].get("content", "")
                done = data["choices"][0]["finish_reason"] is not None
                yield token, done
            except (json.JSONDecodeError, KeyError, IndexError):
                continue