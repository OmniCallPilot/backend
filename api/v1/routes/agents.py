from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from elevenlabs.core.api_error import ApiError
from schemas.agent import (
    AgentConfig,
    AgentResponse,
    AgentCreate,
    AgentUpdate
)
from services.agent_service import AgentService

router = APIRouter()
agent_service = AgentService()


@router.post("/", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(request: AgentCreate):
    """Create a new agent"""
    try:
        agent = await agent_service.client.create_agent(request.config)
        return agent
    except ApiError as e:
        if e.status_code == 401:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid ElevenLabs API key. Please check your ELEVENLABS_API_KEY"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ElevenLabs API error: {e.body.get('detail', {}).get('message', str(e)) if hasattr(e, 'body') else str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create agent: {str(e)}"
        )


@router.get("/", response_model=List[AgentResponse])
async def list_agents():
    """List all agents"""
    try:
        agents = await agent_service.list_agents()
        return agents
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list agents: {str(e)}"
        )


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str):
    """Get agent by ID"""
    try:
        agent = await agent_service.get_agent(agent_id)
        return agent
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent not found: {str(e)}"
        )


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(agent_id: str, request: AgentUpdate):
    """Update agent configuration"""
    try:
        agent = await agent_service.update_agent(agent_id, request.config)
        return agent
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update agent: {str(e)}"
        )


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(agent_id: str):
    """Delete an agent"""
    try:
        success = await agent_service.delete_agent(agent_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete agent: {str(e)}"
        )


@router.post("/default", response_model=AgentResponse)
async def get_or_create_default_agent():
    """Get or create the default CallPilot agent"""
    try:
        # Verify API key is loaded
        from core.config import settings
        if not settings.elevenlabs_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="ELEVENLABS_API_KEY is not set in environment variables"
            )
        
        agent = await agent_service.get_or_create_default_agent()
        return agent
    except ApiError as e:
        # Handle ElevenLabs API errors
        if e.status_code == 401:
            error_detail = "Invalid ElevenLabs API key"
            if hasattr(e, 'body') and isinstance(e.body, dict):
                detail = e.body.get('detail', {})
                if isinstance(detail, dict):
                    error_detail = detail.get('message', error_detail)
                    # Check for permission errors
                    if "permission" in error_detail.lower() or "convai_write" in error_detail.lower():
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail="Your API key is missing the 'convai_write' permission. Please create a new API key with Conversational AI permissions at https://elevenlabs.io/app/settings/api-keys"
                        )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"{error_detail}. Please verify your ELEVENLABS_API_KEY in .env file is correct and has not expired."
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ElevenLabs API error: {e.body.get('detail', {}).get('message', str(e)) if hasattr(e, 'body') and isinstance(e.body, dict) else str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        error_type = type(e).__name__
        
        # Check for API key related errors
        if "invalid_api_key" in error_msg.lower() or "401" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid ElevenLabs API key. Please check your ELEVENLABS_API_KEY in .env file"
            )
        
        # Check for permission errors
        if "permission" in error_msg.lower() or "convai_write" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your API key is missing the 'convai_write' permission. Please create a new API key with Conversational AI permissions at https://elevenlabs.io/app/settings/api-keys"
            )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get/create default agent ({error_type}): {error_msg}"
        )
