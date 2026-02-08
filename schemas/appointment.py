from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AppointmentBase(BaseModel):
    """Base appointment schema"""
    user_id: str
    provider_name: str
    scheduled_time: Optional[datetime] = None


class AppointmentCreate(AppointmentBase):
    """Schema for creating an appointment"""
    pass


class AppointmentUpdate(BaseModel):
    """Schema for updating an appointment"""
    provider_name: Optional[str] = None
    status: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    call_sid: Optional[str] = None


class AppointmentResponse(AppointmentBase):
    """Schema for appointment response"""
    id: int
    status: str
    call_sid: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BookingSwarmRequest(BaseModel):
    """Schema for triggering a booking swarm"""
    user_id: str
    provider_name: str
    scheduled_time: Optional[datetime] = None


class BookingSwarmResponse(BaseModel):
    """Schema for booking swarm response"""
    appointment_id: int
    status: str
    message: str
    call_sid: Optional[str] = None
