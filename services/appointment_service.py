from typing import List, Optional
from datetime import datetime
from .base import BaseService
from models.appointment import Appointment
from schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    BookingSwarmRequest,
    BookingSwarmResponse
)
from repositories.appointment_repository import AppointmentRepository


class AppointmentService(BaseService[Appointment, AppointmentCreate, AppointmentUpdate, AppointmentResponse]):
    """Service for appointment business logic and ElevenLabs call orchestration"""
    
    def __init__(self):
        super().__init__(AppointmentRepository())
    
    def _to_response(self, model: Appointment) -> AppointmentResponse:
        """Convert Appointment model to AppointmentResponse"""
        return AppointmentResponse(
            id=model.id,
            user_id=model.user_id,
            provider_name=model.provider_name,
            status=model.status,
            scheduled_time=model.scheduled_time,
            call_sid=model.call_sid,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
    
    async def get_by_user_id(self, user_id: str) -> List[AppointmentResponse]:
        """Get appointments by user ID"""
        models = await self.repository.get_by_user_id(user_id)
        return [self._to_response(model) for model in models]
    
    async def get_by_status(self, status: str) -> List[AppointmentResponse]:
        """Get appointments by status"""
        models = await self.repository.get_by_status(status)
        return [self._to_response(model) for model in models]
    
    async def get_by_call_sid(self, call_sid: str) -> Optional[AppointmentResponse]:
        """Get appointment by call SID"""
        model = await self.repository.get_by_call_sid(call_sid)
        if model:
            return self._to_response(model)
        return None
    
    async def trigger_booking_swarm(self, request: BookingSwarmRequest) -> BookingSwarmResponse:
        """
        Trigger a new booking swarm - orchestrates ElevenLabs call
        
        This method will:
        1. Create an appointment record
        2. Initiate ElevenLabs call orchestration
        3. Update appointment with call_sid
        """
        # Create appointment record
        appointment_data = AppointmentCreate(
            user_id=request.user_id,
            provider_name=request.provider_name,
            scheduled_time=request.scheduled_time or datetime.utcnow()
        )
        
        appointment = await self.create(appointment_data)
        
        # TODO: Implement ElevenLabs call orchestration
        # This is where the call swarm logic will go
        # Example flow:
        # 1. Call ElevenLabs API to initiate call
        # 2. Get call_sid from response
        # 3. Update appointment with call_sid
        # 4. Set status to 'scheduled' or 'in_progress'
        
        call_sid = None  # Placeholder - will be set by ElevenLabs integration
        
        # Update appointment with call_sid if available
        if call_sid:
            update_data = AppointmentUpdate(call_sid=call_sid, status="scheduled")
            appointment = await self.update(appointment.id, update_data)
        
        return BookingSwarmResponse(
            appointment_id=appointment.id,
            status=appointment.status,
            message="Booking swarm initiated successfully",
            call_sid=call_sid
        )
    
    async def update_call_status(self, call_sid: str, status: str) -> Optional[AppointmentResponse]:
        """Update appointment status based on call SID"""
        appointment = await self.get_by_call_sid(call_sid)
        if appointment:
            update_data = AppointmentUpdate(status=status)
            return await self.update(appointment.id, update_data)
        return None
