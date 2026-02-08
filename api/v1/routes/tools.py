from fastapi import APIRouter, HTTPException, status, Request
from typing import Dict, Any
from schemas.agent import ToolConfig

router = APIRouter()


@router.post("/check-availability", status_code=status.HTTP_200_OK)
async def check_availability(request: Request, payload: Dict[str, Any]):
    """
    Tool endpoint for agent to check provider availability
    
    This endpoint is called by ElevenLabs agents when they need to check
    provider availability. The agent will call this as a function/tool.
    
    Expected payload from agent:
    {
        "provider_id": "string",
        "datetime": "ISO datetime string",
        "service_type": "string"
    }
    """
    try:
        # Extract parameters from agent tool call
        provider_id = payload.get("provider_id")
        datetime_str = payload.get("datetime")
        service_type = payload.get("service_type")
        
        if not provider_id:
            return {
                "available": False,
                "error": "Missing provider_id"
            }
        
        # TODO: Implement actual availability checking logic
        # This would typically query your database or external API
        
        # For now, return a mock response
        return {
            "available": True,
            "provider_id": provider_id,
            "datetime": datetime_str,
            "service_type": service_type,
            "message": "Provider is available at the requested time"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error checking availability: {str(e)}"
        )


@router.post("/schedule-appointment", status_code=status.HTTP_200_OK)
async def schedule_appointment(request: Request, payload: Dict[str, Any]):
    """
    Tool endpoint for agent to schedule an appointment
    
    Expected payload:
    {
        "provider_id": "string",
        "client_name": "string",
        "client_phone": "string",
        "datetime": "ISO datetime string",
        "service_type": "string",
        "notes": "string (optional)"
    }
    """
    try:
        provider_id = payload.get("provider_id")
        client_name = payload.get("client_name")
        client_phone = payload.get("client_phone")
        datetime_str = payload.get("datetime")
        service_type = payload.get("service_type")
        notes = payload.get("notes")
        
        if not all([provider_id, client_name, client_phone, datetime_str, service_type]):
            return {
                "success": False,
                "error": "Missing required fields"
            }
        
        # TODO: Implement actual appointment scheduling logic
        # This would create an appointment record in the database
        
        return {
            "success": True,
            "appointment_id": "mock-appointment-id",
            "provider_id": provider_id,
            "client_name": client_name,
            "datetime": datetime_str,
            "message": "Appointment scheduled successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scheduling appointment: {str(e)}"
        )
