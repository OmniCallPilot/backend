from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field

from models.base import BaseModel


class CallInstance(BaseModel, table=True):
    """Call instance database model for tracking individual calls"""
    __tablename__ = "call_instances"
    
    mission_id: str = Field(index=True)  # Links to the mission/orchestration
    provider_id: Optional[str] = None  # Google Places ID or provider identifier
    provider_name: str
    provider_phone: str
    provider_address: Optional[str] = None
    provider_rating: Optional[float] = None
    provider_distance: Optional[float] = None  # Distance in meters
    status: str = Field(default="initiated")  # initiated, calling, completed, failed, cancelled
    call_sid: Optional[str] = None  # ElevenLabs call identifier
    call_duration: Optional[int] = None  # Duration in seconds
    call_result: Optional[str] = None  # Success, no_answer, busy, etc.
    availability_status: Optional[str] = None  # available, unavailable, maybe
    score: Optional[float] = None  # Calculated score from algorithm (match_score)
    transcript_summary: Optional[str] = None  # Summary of call transcript
    notes: Optional[str] = None  # Call notes or transcript summary
    match_score: Optional[float] = Field(default=None, index=True)  # Final match score for ranking