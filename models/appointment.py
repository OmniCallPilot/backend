from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field

from models.base import BaseModel


class Appointment(BaseModel, table=True):
    """Appointment database model"""
    __tablename__ = "appointments"
    
    user_id: str = Field(index=True)
    provider_name: str
    status: str = Field(default="pending")  # pending, scheduled, completed, cancelled
    scheduled_time: Optional[datetime] = None
    call_sid: Optional[str] = None  # ElevenLabs/Twilio call identifier
