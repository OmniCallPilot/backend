from typing import List
from fastapi import APIRouter, HTTPException, status
from schemas.orchestrator import (
    OrchestrationRequest,
    OrchestrationResponse,
    CallInstanceResponse
)
from services.orchestrator import OrchestrationService

router = APIRouter()
service = OrchestrationService()


@router.post("/orchestrate", response_model=OrchestrationResponse, status_code=status.HTTP_201_CREATED)
async def orchestrate_mission(request: OrchestrationRequest):
    """
    Orchestrate a mission - receives MissionBrief and launches parallel calls
    
    This endpoint:
    1. Receives MissionBrief (JSON from Gemini)
    2. Queries Google Places API for up to 15 providers
    3. Launches parallel calls via ElevenLabs
    4. Creates call_instances records
    5. Calculates scores for providers
    """
    return await service.orchestrate_mission(request)


@router.get("/mission/{mission_id}/calls", response_model=List[CallInstanceResponse])
async def get_mission_calls(mission_id: str):
    """Get all call instances for a mission"""
    from repositories.call_instance_repository import CallInstanceRepository
    
    repo = CallInstanceRepository()
    instances = await repo.get_by_mission_id(mission_id)
    return [
        CallInstanceResponse(
            id=instance.id,
            mission_id=instance.mission_id,
            provider_id=instance.provider_id,
            provider_name=instance.provider_name,
            provider_phone=instance.provider_phone,
            provider_address=instance.provider_address,
            provider_rating=instance.provider_rating,
            provider_distance=instance.provider_distance,
            status=instance.status,
            call_sid=instance.call_sid,
            call_duration=instance.call_duration,
            call_result=instance.call_result,
            availability_status=instance.availability_status,
            score=instance.score,
            notes=instance.notes,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )
        for instance in instances
    ]


@router.put("/call/{call_sid}/result", response_model=CallInstanceResponse)
async def update_call_result(
    call_sid: str,
    call_result: str,
    availability_status: str = None,
    call_duration: int = None,
    notes: str = None
):
    """Update call instance with results after call completion"""
    updated = await service.update_call_result(
        call_sid=call_sid,
        call_result=call_result,
        availability_status=availability_status,
        call_duration=call_duration,
        notes=notes
    )
    
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Call instance with call_sid {call_sid} not found"
        )
    
    return updated
