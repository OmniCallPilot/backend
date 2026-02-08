from typing import List
from fastapi import APIRouter, HTTPException, status
from schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    BookingSwarmRequest,
    BookingSwarmResponse
)
from services.appointment_service import AppointmentService

router = APIRouter()
service = AppointmentService()


@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def create_appointment(appointment: AppointmentCreate):
    """Create a new appointment"""
    return await service.create(appointment)


@router.post("/booking-swarm", response_model=BookingSwarmResponse, status_code=status.HTTP_201_CREATED)
async def trigger_booking_swarm(request: BookingSwarmRequest):
    """Trigger a new booking swarm - initiates ElevenLabs call orchestration"""
    return await service.trigger_booking_swarm(request)


@router.get("/", response_model=List[AppointmentResponse])
async def get_appointments(skip: int = 0, limit: int = 100):
    """Get all appointments"""
    return await service.get_all(skip, limit)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(appointment_id: int):
    """Get appointment by ID"""
    appointment = await service.get_by_id(appointment_id)
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Appointment with id {appointment_id} not found"
        )
    return appointment


@router.get("/user/{user_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_user(user_id: str):
    """Get appointments by user ID"""
    return await service.get_by_user_id(user_id)


@router.get("/status/{status}", response_model=List[AppointmentResponse])
async def get_appointments_by_status(status: str):
    """Get appointments by status"""
    return await service.get_by_status(status)


@router.get("/call/{call_sid}", response_model=AppointmentResponse)
async def get_appointment_by_call_sid(call_sid: str):
    """Get appointment by call SID"""
    appointment = await service.get_by_call_sid(call_sid)
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Appointment with call_sid {call_sid} not found"
        )
    return appointment


@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(appointment_id: int, appointment: AppointmentUpdate):
    """Update an appointment"""
    updated = await service.update(appointment_id, appointment)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Appointment with id {appointment_id} not found"
        )
    return updated


@router.put("/call/{call_sid}/status", response_model=AppointmentResponse)
async def update_appointment_status_by_call(call_sid: str, status: str):
    """Update appointment status by call SID"""
    updated = await service.update_call_status(call_sid, status)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Appointment with call_sid {call_sid} not found"
        )
    return updated


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_appointment(appointment_id: int):
    """Delete an appointment"""
    deleted = await service.delete(appointment_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Appointment with id {appointment_id} not found"
        )
