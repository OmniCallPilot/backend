from fastapi import APIRouter, HTTPException, status, Request, Header
from typing import Optional
from schemas.webhook import ElevenLabsWebhookPayload, ParsedCallData
from services.transcript_parser import TranscriptParser
from services.orchestrator import OrchestrationService
from repositories.call_instance_repository import CallInstanceRepository
from core.config import settings

router = APIRouter()
transcript_parser = TranscriptParser()
orchestration_service = OrchestrationService()
call_instance_repo = CallInstanceRepository()


@router.post("/elevenlabs/call-complete", status_code=status.HTTP_200_OK)
async def handle_elevenlabs_webhook(
    request: Request,
    payload: dict,
    x_elevenlabs_signature: Optional[str] = Header(None, alias="X-ElevenLabs-Signature")
):
    """
    Handle ElevenLabs post-call webhook
    
    This endpoint:
    1. Verifies the call_id against call_instances table
    2. Extracts structured data from transcript
    3. Updates Supabase record status
    4. Triggers Supabase Realtime for UI updates
    """
    try:
        # Extract call_id from payload (ElevenLabs format may vary)
        call_id = payload.get("call_id") or payload.get("callId") or payload.get("id")
        
        if not call_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing call_id in webhook payload"
            )
        
        # Verify call_id exists in call_instances table
        call_instance = await call_instance_repo.get_by_call_sid(call_id)
        
        if not call_instance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Call instance with call_id {call_id} not found"
            )
        
        # Extract transcript and other data
        transcript = payload.get("transcript") or payload.get("transcription")
        duration = payload.get("duration") or payload.get("call_duration")
        call_status = payload.get("status") or "completed"
        
        # Parse transcript to extract structured data
        parsed_data: Optional[ParsedCallData] = None
        if transcript:
            parsed_data = transcript_parser.parse_transcript(transcript)
        
        # Determine new status based on call result
        new_status = _determine_call_status(call_status, parsed_data)
        
        # Prepare update data
        from datetime import datetime
        update_data = {
            "status": new_status,
            "call_duration": duration,
            "call_result": call_status,
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Add parsed data
        if parsed_data:
            if parsed_data.availability_status:
                update_data["availability_status"] = parsed_data.availability_status
            
            # Build notes from parsed data
            notes_parts = []
            if transcript:
                notes_parts.append(f"Transcript: {transcript[:500]}")
            if parsed_data.proposed_time:
                notes_parts.append(f"Proposed time: {parsed_data.proposed_time}")
            if parsed_data.proposed_price:
                notes_parts.append(f"Proposed price: ${parsed_data.proposed_price}")
            if parsed_data.refusal_reason:
                notes_parts.append(f"Refusal reason: {parsed_data.refusal_reason}")
            if parsed_data.additional_notes:
                notes_parts.append(f"Notes: {parsed_data.additional_notes}")
            
            update_data["notes"] = "\n".join(notes_parts)
        
        # Update call instance in Supabase
        # Note: Supabase Realtime automatically triggers when records are updated via the Supabase client
        # The frontend (Lovable UI) should subscribe to the 'call_instances' table changes
        # Example: supabase.from('call_instances').on('UPDATE', payload => { ... }).subscribe()
        updated_instance = await call_instance_repo.update(call_instance.id, update_data)
        
        if not updated_instance:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update call instance"
            )
        
        # Recalculate score with new availability status
        if parsed_data and parsed_data.availability_status:
            score = orchestration_service._calculate_provider_score(
                updated_instance,
                orchestration_service.default_scoring_weights
            )
            if score is not None:
                await call_instance_repo.update_score(updated_instance.id, score)
        
        # Return success response
        return {
            "status": "success",
            "message": "Call instance updated successfully",
            "call_id": call_id,
            "new_status": new_status,
            "parsed_data": parsed_data.model_dump() if parsed_data else None
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing webhook: {str(e)}"
        )


@router.post("/elevenlabs/call-update", status_code=status.HTTP_200_OK)
async def handle_elevenlabs_update_webhook(
    request: Request,
    payload: dict
):
    """
    Handle ElevenLabs real-time call update webhook
    
    This can be used for mid-call updates (e.g., status changes)
    """
    try:
        call_id = payload.get("call_id") or payload.get("callId")
        
        if not call_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing call_id in webhook payload"
            )
        
        # Verify call exists
        call_instance = await call_instance_repo.get_by_call_sid(call_id)
        
        if not call_instance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Call instance with call_id {call_id} not found"
            )
        
        # Update status if provided
        from datetime import datetime
        new_status = payload.get("status")
        if new_status:
            update_data = {
                "status": new_status,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # If status is "negotiating", update it
            if new_status == "negotiating" or new_status == "in_progress":
                update_data["status"] = "negotiating"
            
            await call_instance_repo.update(call_instance.id, update_data)
        
        return {
            "status": "success",
            "message": "Call instance updated",
            "call_id": call_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing update webhook: {str(e)}"
        )


def _determine_call_status(call_status: str, parsed_data: Optional[ParsedCallData]) -> str:
    """Determine the appropriate status based on call result and parsed data"""
    if call_status in ["failed", "error", "cancelled"]:
        return "failed"
    
    if parsed_data:
        # If we have availability info, use it to determine status
        if parsed_data.availability_status == "available":
            return "completed"
        elif parsed_data.availability_status == "unavailable":
            return "completed"  # Still completed, just unavailable
        elif parsed_data.availability_status == "maybe":
            return "negotiating"
    
    # Default to completed if call finished successfully
    if call_status == "completed":
        return "completed"
    
    return "negotiating"  # Default for ongoing negotiations
