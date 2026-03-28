

# from sqlalchemy.orm import Session
# from models import User, Conversation, Message
# from passlib.context import CryptContext


# # =========================
# # PASSWORD CONFIG
# # =========================

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# def hash_password(password: str):
#     return pwd_context.hash(password)


# def verify_password(plain_password: str, hashed_password: str):
#     return pwd_context.verify(plain_password, hashed_password)


# # =========================
# # USER / AUTH
# # =========================

# def get_user_by_email(db: Session, email: str):
#     return db.query(User).filter(User.email == email).first()


# def get_user(db: Session, user_id: int):
#     return db.query(User).filter(User.id == user_id).first()


# def register_user(db: Session, username: str, email: str, password: str):

#     print("PASSWORD VALUE:", password)
#     print("PASSWORD TYPE:", type(password))
#     print("PASSWORD LENGTH:", len(password))

#     hashed_pw = hash_password(password)

#     user = User(
#         username=username,
#         email=email,
#         password=hashed_pw
#     )

#     db.add(user)
#     db.commit()
#     db.refresh(user)
#     return user


# def authenticate_user(db: Session, email: str, password: str):
#     user = get_user_by_email(db, email)

#     if not user:
#         return None

#     if not verify_password(password, user.password):
#         return None

#     return user


# # =========================
# # CONVERSATION
# # =========================

# def create_conversation(db: Session, user_id: int):
#     conversation = Conversation(user_id=user_id)
#     db.add(conversation)
#     db.commit()
#     db.refresh(conversation)
#     return conversation


# def get_conversation(db: Session, conversation_id: int):
#     return db.query(Conversation).filter(
#         Conversation.id == conversation_id
#     ).first()


# # def get_user_conversations(db: Session, user_id: int):
# #     return db.query(Conversation).filter(
# #         Conversation.user_id == user_id
# #     ).order_by(Conversation.created_at.desc()).all()


# def get_user_conversations(db: Session, user_id: int):
#     conversations = db.query(Conversation).filter(
#         Conversation.user_id == user_id
#     ).order_by(Conversation.created_at.desc()).all()

#     result = []
#     for conv in conversations:
#         # ✅ Get first user message of each conversation
#         first_message = db.query(Message).filter(
#             Message.conversation_id == conv.id,
#             Message.role == "user"  # only user messages
#         ).order_by(Message.timestamp.asc()).first()

#         # ✅ Trim to first sentence (max 60 chars)
#         preview = None
#         if first_message:
#             text = first_message.content.strip()
#             preview = text[:60] + "..." if len(text) > 60 else text

#         result.append({
#             "id": conv.id,
#             "user_id": conv.user_id,
#             "created_at": conv.created_at,
#             "first_message": preview  # ✅ send to frontend
#         })

#     return result

# # =========================
# # MESSAGE
# # =========================

# def create_message(db: Session, conversation_id: int, role: str, content: str):
#     message = Message(
#         conversation_id=conversation_id,
#         role=role,
#         content=content
#     )
#     db.add(message)
#     db.commit()
#     db.refresh(message)
#     return message


# def get_conversation_messages(db: Session, conversation_id: int):
#     return db.query(Message).filter(
#         Message.conversation_id == conversation_id
#     ).order_by(Message.timestamp.asc()).all()



from sqlalchemy.orm import Session
from models import User, Conversation, Message, Document
from passlib.context import CryptContext

# =========================
# PASSWORD CONFIG
# =========================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


# =========================
# USER / AUTH
# =========================

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def register_user(db: Session, username: str, email: str, password: str):
    hashed_pw = hash_password(password)
    user = User(username=username, email=email, password=hashed_pw)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    return user


# =========================
# CONVERSATION
# =========================

def create_conversation(db: Session, user_id: int):
    conversation = Conversation(user_id=user_id)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversation(db: Session, conversation_id: int):
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def get_user_conversations(db: Session, user_id: int):
    conversations = (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.created_at.desc())
        .all()
    )

    result = []
    for conv in conversations:
        first_message = (
            db.query(Message)
            .filter(Message.conversation_id == conv.id, Message.role == "user")
            .order_by(Message.timestamp.asc())
            .first()
        )
        preview = None
        if first_message:
            text = first_message.content.strip()
            preview = text[:60] + "..." if len(text) > 60 else text

        result.append({
            "id": conv.id,
            "user_id": conv.user_id,
            "created_at": conv.created_at,
            "first_message": preview,
        })

    return result


# =========================
# MESSAGE
# =========================

def create_message(db: Session, conversation_id: int, role: str, content: str):
    message = Message(conversation_id=conversation_id, role=role, content=content)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_conversation_messages(db: Session, conversation_id: int):
    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.timestamp.asc())
        .all()
    )


# =========================
# RAG — DOCUMENTS
# =========================

def get_all_sources(db: Session):
    """Return a summary of all ingested document sources."""
    rows = (
        db.query(Document.source, Document.source_type)
        .distinct()
        .all()
    )
    return [{"source": r.source, "source_type": r.source_type} for r in rows]


def delete_source(db: Session, source: str):
    """Delete all chunks belonging to a specific source."""
    deleted = db.query(Document).filter(Document.source == source).delete()
    db.commit()
    return deleted