from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ProviderBase(BaseModel):
    """Base provider schema"""
    name: str
    phone: str
    email: Optional[str] = None


class ProviderCreate(ProviderBase):
    """Schema for creating a provider"""
    pass


class ProviderUpdate(BaseModel):
    """Schema for updating a provider"""
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    rating: Optional[float] = None
    is_active: Optional[bool] = None


class ProviderResponse(ProviderBase):
    """Schema for provider response"""
    id: int
    rating: float
    total_calls: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
