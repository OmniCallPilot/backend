from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class ElevenLabsWebhookPayload(BaseModel):
    """Schema for ElevenLabs post-call webhook payload"""
    call_id: str = Field(..., alias="call_id")
    status: str  # completed, failed, etc.
    duration: Optional[int] = None  # Duration in seconds
    transcript: Optional[str] = None
    transcript_segments: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ParsedCallData(BaseModel):
    """Structured data extracted from call transcript"""
    proposed_time: Optional[datetime] = None
    proposed_price: Optional[float] = None
    refusal_reason: Optional[str] = None
    availability_status: Optional[str] = None  # available, unavailable, maybe, busy
    additional_notes: Optional[str] = None
    extracted_entities: Optional[Dict[str, Any]] = None


class WebhookUpdateRequest(BaseModel):
    """Request to update call instance from webhook"""
    call_id: str
    status: str
    transcript: Optional[str] = None
    duration: Optional[int] = None
    parsed_data: Optional[ParsedCallData] = None
