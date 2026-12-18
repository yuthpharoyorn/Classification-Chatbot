import os
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://chatbot:change_me@localhost:5432/support_chatbot")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class SupportIntent(Base):
    __tablename__ = "support_intents"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    intent_code: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class TrainingExample(Base):
    __tablename__ = "training_examples"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    message: Mapped[str] = mapped_column(Text)
    intent_id: Mapped[int] = mapped_column(ForeignKey("support_intents.id", ondelete="CASCADE"))
    language: Mapped[str] = mapped_column(String(20), default="en")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class SupportKnowledge(Base):
    __tablename__ = "support_knowledge"
    __table_args__ = (UniqueConstraint("intent_id", "language", name="uq_support_knowledge_intent_language"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    intent_id: Mapped[int] = mapped_column(ForeignKey("support_intents.id", ondelete="CASCADE"))
    language: Mapped[str] = mapped_column(String(20))
    answer: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(100), default="General")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    session_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    workflow: Mapped[str | None] = mapped_column(String(40), nullable=True)
    workflow_data: Mapped[str] = mapped_column(Text, default="{}")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[str] = mapped_column(String(100), index=True)
    message: Mapped[str] = mapped_column(Text)
    predicted_intent: Mapped[str] = mapped_column(String(100), default="UNKNOWN")
    confidence: Mapped[float] = mapped_column(Float, default=0)
    response: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(20), default="en")
    status: Mapped[str] = mapped_column(String(30), default="answered")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class UserFeedback(Base):
    __tablename__ = "user_feedback"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    message_id: Mapped[int] = mapped_column(ForeignKey("chat_messages.id", ondelete="CASCADE"))
    is_helpful: Mapped[bool] = mapped_column(Boolean)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class SupportTicket(Base):
    __tablename__ = "support_tickets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticket_reference: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)
    session_id: Mapped[str] = mapped_column(String(100), index=True)
    issue_category: Mapped[str] = mapped_column(String(100))
    module_name: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="OPEN")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class SupportRequest(Base):
    __tablename__ = "support_requests"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    support_reference: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)
    idempotency_key: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    session_id: Mapped[str] = mapped_column(String(100), index=True)
    category: Mapped[str] = mapped_column(String(50))
    workflow_request_id: Mapped[str | None] = mapped_column(String(150), nullable=True)
    summary: Mapped[str] = mapped_column(String(250))
    description: Mapped[str] = mapped_column(Text)
    priority: Mapped[str | None] = mapped_column(String(50), nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="SUBMITTED")
    notification_status: Mapped[str] = mapped_column(String(30), default="PENDING")
    notification_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class SupportRequestUser(Base):
    __tablename__ = "support_request_users"
    __table_args__ = (UniqueConstraint("support_request_id", "user_identifier", name="uq_support_request_user"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    support_request_id: Mapped[int] = mapped_column(ForeignKey("support_requests.id", ondelete="CASCADE"), index=True)
    user_identifier: Mapped[str] = mapped_column(String(150))
    display_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    source: Mapped[str] = mapped_column(String(20), default="manual")

class SupportRequestChange(Base):
    __tablename__ = "support_request_changes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    support_request_id: Mapped[int] = mapped_column(ForeignKey("support_requests.id", ondelete="CASCADE"), index=True)
    field_name: Mapped[str] = mapped_column(String(200))
    current_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    requested_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    applies_to_all: Mapped[bool] = mapped_column(Boolean, default=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

class SupportRequestChangeUser(Base):
    __tablename__ = "support_request_change_users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    change_id: Mapped[int] = mapped_column(ForeignKey("support_request_changes.id", ondelete="CASCADE"), index=True)
    affected_user_id: Mapped[int] = mapped_column(ForeignKey("support_request_users.id", ondelete="CASCADE"), index=True)

class SupportRequestAttachment(Base):
    __tablename__ = "support_request_attachments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    support_request_id: Mapped[int] = mapped_column(ForeignKey("support_requests.id", ondelete="CASCADE"), index=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    stored_file_id: Mapped[str] = mapped_column(String(100), unique=True)
    content_type: Mapped[str] = mapped_column(String(150))
    size_bytes: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class SupportRequestEvent(Base):
    __tablename__ = "support_request_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    support_request_id: Mapped[int] = mapped_column(ForeignKey("support_requests.id", ondelete="CASCADE"), index=True)
    event_type: Mapped[str] = mapped_column(String(50))
    event_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
