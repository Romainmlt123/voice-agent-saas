"""
Database models for Voice Agent SaaS.
"""

from sqlalchemy import Column, String, Boolean, DateTime, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from app.core.database import Base


class BusinessProfile(Base):
    """
    Business profile model.
    Stores configuration for each business using the voice agent service.
    """

    __tablename__ = "business_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    business_name = Column(String(255), nullable=False, index=True)
    phone_number = Column(String(20), nullable=False, unique=True, index=True)

    # AI Agent Configuration
    voice_id = Column(
        String(100), nullable=False, default="21m00Tcm4TlvDq8ikWAM"
    )  # ElevenLabs voice ID
    system_prompt = Column(
        Text,
        nullable=False,
        default="Tu es un assistant vocal professionnel et chaleureux.",
    )

    # Business Context (JSON field for flexibility)
    # Example: {"type": "restaurant", "hours": "12h-22h", "services": [...]}
    context = Column(JSON, nullable=False, default=dict)

    # Status
    active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<BusinessProfile(id={self.id}, name={self.business_name}, phone={self.phone_number})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "business_name": self.business_name,
            "phone_number": self.phone_number,
            "voice_id": self.voice_id,
            "system_prompt": self.system_prompt,
            "context": self.context,
            "active": self.active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class CallSession(Base):
    """
    Call session model.
    Tracks each phone call and its metadata.
    """

    __tablename__ = "call_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    call_sid = Column(String(100), nullable=False, unique=True, index=True)  # Twilio Call SID

    # Relationships
    business_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    # Call Details
    caller_number = Column(String(20), nullable=False)
    recipient_number = Column(String(20), nullable=False)

    # Call Status
    status = Column(
        String(50), nullable=False, default="initiated"
    )  # initiated, in-progress, completed, failed
    duration = Column(String(20), nullable=True)  # Duration in seconds

    # Conversation Data (optional, for analytics)
    transcript = Column(Text, nullable=True)
    metadata = Column(JSON, nullable=True, default=dict)

    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    ended_at = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<CallSession(id={self.id}, call_sid={self.call_sid}, status={self.status})>"

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "call_sid": self.call_sid,
            "business_id": str(self.business_id),
            "caller_number": self.caller_number,
            "recipient_number": self.recipient_number,
            "status": self.status,
            "duration": self.duration,
            "transcript": self.transcript,
            "metadata": self.metadata,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
        }
