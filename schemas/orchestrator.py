from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class MissionBrief(BaseModel):
    """Mission brief schema from Gemini JSON"""
    service_type: str  # e.g., "plumber", "electrician", "doctor"
    location: Dict[str, Any]  # Contains lat, lng, address, etc.
    urgency: Optional[str] = "normal"  # urgent, normal, flexible
    preferred_time: Optional[datetime] = None
    budget_range: Optional[Dict[str, float]] = None
    special_requirements: Optional[List[str]] = None
    max_providers: int = Field(default=15, ge=1, le=15)


class ProviderInfo(BaseModel):
    """Provider information from Google Places API"""
    place_id: str
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    rating: Optional[float] = None
    user_ratings_total: Optional[int] = None
    distance: Optional[float] = None  # Distance in meters
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class CallInstanceCreate(BaseModel):
    """Schema for creating a call instance"""
    mission_id: str
    provider_id: Optional[str] = None
    provider_name: str
    provider_phone: str
    provider_address: Optional[str] = None
    provider_rating: Optional[float] = None
    provider_distance: Optional[float] = None
    status: str = "initiated"


class CallInstanceUpdate(BaseModel):
    """Schema for updating a call instance"""
    status: Optional[str] = None
    call_sid: Optional[str] = None
    call_duration: Optional[int] = None
    call_result: Optional[str] = None
    availability_status: Optional[str] = None
    score: Optional[float] = None
    notes: Optional[str] = None


class CallInstanceResponse(BaseModel):
    """Schema for call instance response"""
    id: int
    mission_id: str
    provider_id: Optional[str] = None
    provider_name: str
    provider_phone: str
    provider_address: Optional[str] = None
    provider_rating: Optional[float] = None
    provider_distance: Optional[float] = None
    status: str
    call_sid: Optional[str] = None
    call_duration: Optional[int] = None
    call_result: Optional[str] = None
    availability_status: Optional[str] = None
    score: Optional[float] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class OrchestrationRequest(BaseModel):
    """Request to start an orchestration"""
    mission_brief: MissionBrief


class OrchestrationResponse(BaseModel):
    """Response from orchestration"""
    mission_id: str
    total_providers_found: int
    calls_initiated: int
    call_instances: List[CallInstanceResponse]
    message: str


class ScoringWeights(BaseModel):
    """Weights for scoring algorithm"""
    rating_weight: float = 0.4
    distance_weight: float = 0.3
    availability_weight: float = 0.3
