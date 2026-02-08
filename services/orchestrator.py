import asyncio
import uuid
from typing import List, Optional
from datetime import datetime

from core.google_places import GooglePlacesClient
from core.elevenlabs_client import ElevenLabsClient
from core.config import settings
from services.agent_service import AgentService
from models.call_instance import CallInstance
from schemas.orchestrator import (
    MissionBrief,
    ProviderInfo,
    CallInstanceCreate,
    CallInstanceUpdate,
    CallInstanceResponse,
    OrchestrationRequest,
    OrchestrationResponse,
    ScoringWeights
)
from repositories.call_instance_repository import CallInstanceRepository


class OrchestrationService:
    """Service for orchestrating parallel calls to multiple providers"""
    
    def __init__(self):
        self.places_client = GooglePlacesClient()
        self.elevenlabs_client = ElevenLabsClient()
        self.agent_service = AgentService()
        self.call_instance_repo = CallInstanceRepository()
        self.default_scoring_weights = ScoringWeights()
        self._default_agent_id: Optional[str] = None
    
    async def orchestrate_mission(self, request: OrchestrationRequest) -> OrchestrationResponse:
        """
        Main orchestration method that:
        1. Receives MissionBrief
        2. Queries Google Places API
        3. Launches parallel calls via ElevenLabs
        4. Creates call_instances records
        5. Implements scoring algorithm
        """
        mission_brief = request.mission_brief
        mission_id = str(uuid.uuid4())
        
        # Step 1: Query Google Places API
        providers = await self._find_providers(mission_brief)
        
        if not providers:
            return OrchestrationResponse(
                mission_id=mission_id,
                total_providers_found=0,
                calls_initiated=0,
                call_instances=[],
                message="No providers found matching the criteria"
            )
        
        # Step 2: Create call instance records
        call_instances = await self._create_call_instances(mission_id, providers)
        
        # Step 3: Launch parallel calls using asyncio.gather
        await self._launch_parallel_calls(call_instances, mission_brief)
        
        # Step 4: Calculate scores for all call instances
        await self._calculate_scores(call_instances)
        
        # Get updated call instances
        updated_instances = await self.call_instance_repo.get_by_mission_id(mission_id)
        call_instance_responses = [
            self._to_response(instance) for instance in updated_instances
        ]
        
        return OrchestrationResponse(
            mission_id=mission_id,
            total_providers_found=len(providers),
            calls_initiated=len(call_instances),
            call_instances=call_instance_responses,
            message=f"Successfully initiated {len(call_instances)} calls"
        )
    
    async def _find_providers(self, mission_brief: MissionBrief) -> List[ProviderInfo]:
        """Query Google Places API to find providers"""
        try:
            providers = await self.places_client.search_nearby(
                service_type=mission_brief.service_type,
                location=mission_brief.location,
                radius=5000,  # 5km radius
                max_results=mission_brief.max_providers
            )
            return providers
        except Exception as e:
            # Log error in production
            print(f"Error finding providers: {e}")
            return []
    
    async def _create_call_instances(
        self,
        mission_id: str,
        providers: List[ProviderInfo]
    ) -> List[CallInstance]:
        """Create call instance records in database"""
        call_instances = []
        
        for provider in providers:
            if not provider.phone:
                continue  # Skip providers without phone numbers
            
            instance_data = CallInstanceCreate(
                mission_id=mission_id,
                provider_id=provider.place_id,
                provider_name=provider.name,
                provider_phone=provider.phone,
                provider_address=provider.address,
                provider_rating=provider.rating,
                provider_distance=provider.distance,
                status="initiated"
            )
            
            instance = await self.call_instance_repo.create(instance_data.model_dump())
            call_instances.append(instance)
        
        return call_instances
    
    async def _get_agent_id(self) -> str:
        """Get or create default agent ID"""
        if self._default_agent_id:
            return self._default_agent_id
        
        # Check if agent ID is configured in settings
        if settings.elevenlabs_default_agent_id:
            self._default_agent_id = settings.elevenlabs_default_agent_id
            return self._default_agent_id
        
        # Get or create default agent
        agent = await self.agent_service.get_or_create_default_agent()
        self._default_agent_id = agent.agent_id
        return self._default_agent_id
    
    async def _launch_parallel_calls(
        self,
        call_instances: List[CallInstance],
        mission_brief: MissionBrief
    ):
        """Launch parallel outbound calls using asyncio.gather"""
        
        # Get agent ID once for all calls
        agent_id = await self._get_agent_id()
        
        async def initiate_single_call(instance: CallInstance) -> Optional[str]:
            """Initiate a single call and return call_sid"""
            try:
                # Build mission context
                context_parts = [f"Service type: {mission_brief.service_type}"]
                
                if mission_brief.preferred_time:
                    context_parts.append(f"Preferred time: {mission_brief.preferred_time}")
                
                if mission_brief.special_requirements:
                    context_parts.append(f"Requirements: {', '.join(mission_brief.special_requirements)}")
                
                context = ". ".join(context_parts) + "."
                
                # Build call metadata
                metadata = {
                    "mission_id": instance.mission_id,
                    "provider_id": instance.provider_id,
                    "provider_name": instance.provider_name,
                    "service_type": mission_brief.service_type
                }
                
                # Initiate call via ElevenLabs using agent_id
                call_response = await self.elevenlabs_client.initiate_call(
                    phone_number=instance.provider_phone,
                    agent_id=agent_id,
                    context=context,
                    metadata=metadata
                )
                
                call_id = call_response.call_id
                
                # Update call instance with call_id
                if call_id:
                    await self.call_instance_repo.update(
                        instance.id,
                        {"call_sid": call_id, "status": "calling"}
                    )
                
                return call_id
                
            except Exception as e:
                # Update status to failed
                await self.call_instance_repo.update(
                    instance.id,
                    {"status": "failed", "notes": f"Call initiation failed: {str(e)}"}
                )
                return None
        
        # Launch all calls in parallel
        await asyncio.gather(*[initiate_single_call(instance) for instance in call_instances])
    
    async def _calculate_scores(self, call_instances: List[CallInstance]):
        """Implement scoring algorithm based on rating, distance, and availability"""
        for instance in call_instances:
            score = self._calculate_provider_score(
                instance,
                self.default_scoring_weights
            )
            
            if score is not None:
                await self.call_instance_repo.update_score(instance.id, score)
    
    def _calculate_provider_score(
        self,
        instance: CallInstance,
        weights: ScoringWeights
    ) -> Optional[float]:
        """
        Scoring algorithm that ranks providers based on:
        - Rating (0-5 scale, normalized to 0-1)
        - Distance (inverse, normalized to 0-1)
        - Availability status (normalized to 0-1)
        """
        score = 0.0
        
        # Rating component (0-5 -> 0-1)
        if instance.provider_rating is not None:
            rating_score = instance.provider_rating / 5.0
            score += rating_score * weights.rating_weight
        else:
            # If no rating, use average (0.5)
            score += 0.5 * weights.rating_weight
        
        # Distance component (inverse, normalized)
        if instance.provider_distance is not None:
            # Normalize distance (assume max 10km = 10000m)
            max_distance = 10000
            distance_normalized = 1.0 - min(instance.provider_distance / max_distance, 1.0)
            score += distance_normalized * weights.distance_weight
        else:
            # If no distance, use average (0.5)
            score += 0.5 * weights.distance_weight
        
        # Availability component
        availability_score = 0.0
        if instance.availability_status:
            status_lower = instance.availability_status.lower()
            if status_lower == "available":
                availability_score = 1.0
            elif status_lower == "maybe":
                availability_score = 0.5
            else:
                availability_score = 0.0
        else:
            # If no availability info yet, use average
            availability_score = 0.5
        
        score += availability_score * weights.availability_weight
        
        # Normalize to 0-100 scale
        return round(score * 100, 2)
    
    def _to_response(self, instance: CallInstance) -> CallInstanceResponse:
        """Convert CallInstance model to CallInstanceResponse"""
        return CallInstanceResponse(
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
    
    async def update_call_result(
        self,
        call_sid: str,
        call_result: str,
        availability_status: Optional[str] = None,
        call_duration: Optional[int] = None,
        notes: Optional[str] = None
    ) -> Optional[CallInstanceResponse]:
        """Update call instance with results after call completion"""
        instance = await self.call_instance_repo.get_by_call_sid(call_sid)
        
        if not instance:
            return None
        
        update_data = {
            "status": "completed",
            "call_result": call_result,
            "call_duration": call_duration
        }
        
        if availability_status:
            update_data["availability_status"] = availability_status
        if notes:
            update_data["notes"] = notes
        
        updated = await self.call_instance_repo.update(instance.id, update_data)
        
        if updated:
            # Recalculate score with updated availability
            score = self._calculate_provider_score(updated, self.default_scoring_weights)
            if score is not None:
                await self.call_instance_repo.update_score(updated.id, score)
                updated = await self.call_instance_repo.get_by_id(updated.id)
            
            return self._to_response(updated) if updated else None
        
        return None
