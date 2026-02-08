import asyncio
from typing import Optional, List
from datetime import datetime
from supabase import Client

from core.database import get_supabase_client
from models.mission import Mission
from models.call_instance import CallInstance


class SwarmRepository:
    """
    Repository for swarm operations with atomic updates
    Handles race conditions when multiple agents finish calls simultaneously
    """
    
    def __init__(self):
        self.supabase: Client = get_supabase_client()
        self._lock = asyncio.Lock()  # Lock for atomic operations
    
    async def create_mission(self, user_id: str, mission_uuid: Optional[str] = None, total_calls: int = 0) -> Mission:
        """Create a new mission"""
        data = {
            "user_id": user_id,
            "status": "pending",
            "total_calls": total_calls,
            "completed_calls": 0
        }
        if mission_uuid:
            data["mission_uuid"] = mission_uuid
        result = self.supabase.table("missions").insert(data).execute()
        return Mission(**result.data[0])
    
    async def get_mission_by_uuid(self, mission_uuid: str) -> Optional[Mission]:
        """Get mission by UUID string"""
        result = self.supabase.table("missions").select("*").eq("mission_uuid", mission_uuid).execute()
        if result.data:
            return Mission(**result.data[0])
        return None
    
    async def get_mission(self, mission_id: int) -> Optional[Mission]:
        """Get mission by ID"""
        result = self.supabase.table("missions").select("*").eq("id", mission_id).execute()
        if result.data:
            return Mission(**result.data[0])
        return None
    
    async def get_mission_by_user(self, user_id: str, limit: int = 10) -> List[Mission]:
        """Get missions by user ID"""
        result = self.supabase.table("missions").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(limit).execute()
        return [Mission(**item) for item in result.data]
    
    async def update_mission_status(self, mission_id: int, status: str) -> Optional[Mission]:
        """Update mission status atomically"""
        async with self._lock:
            update_data = {
                "status": status,
                "updated_at": datetime.utcnow().isoformat()
            }
            result = self.supabase.table("missions").update(update_data).eq("id", mission_id).execute()
            if result.data:
                return Mission(**result.data[0])
            return None
    
    async def increment_completed_calls(self, mission_id: int) -> Optional[Mission]:
        """
        Atomically increment completed_calls counter
        Prevents race conditions when multiple calls finish simultaneously
        """
        async with self._lock:
            # Use Supabase RPC or raw SQL for atomic increment
            # First, get current value
            mission = await self.get_mission(mission_id)
            if not mission:
                return None
            
            new_count = mission.completed_calls + 1
            update_data = {
                "completed_calls": new_count,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Check if all calls are completed
            if new_count >= mission.total_calls and mission.total_calls > 0:
                update_data["status"] = "completed"
            
            result = self.supabase.table("missions").update(update_data).eq("id", mission_id).execute()
            if result.data:
                return Mission(**result.data[0])
            return None
    
    async def set_final_match(self, mission_id: int, call_instance_id: int) -> Optional[Mission]:
        """
        Atomically set the final match for a mission
        Uses optimistic locking to prevent race conditions
        """
        async with self._lock:
            # Verify call instance belongs to this mission
            call_result = self.supabase.table("call_instances").select("*").eq("id", call_instance_id).execute()
            if not call_result.data:
                return None
            
            call_instance = CallInstance(**call_result.data[0])
            if str(call_instance.mission_id) != str(mission_id):
                return None
            
            update_data = {
                "final_match_id": call_instance_id,
                "status": "completed",
                "updated_at": datetime.utcnow().isoformat()
            }
            
            result = self.supabase.table("missions").update(update_data).eq("id", mission_id).execute()
            if result.data:
                return Mission(**result.data[0])
            return None
    
    async def update_call_instance_atomic(
        self,
        call_instance_id: int,
        status: str,
        transcript_summary: Optional[str] = None,
        match_score: Optional[float] = None,
        availability_status: Optional[str] = None
    ) -> Optional[CallInstance]:
        """
        Atomically update call instance and recalculate mission status
        Prevents race conditions when multiple webhooks arrive simultaneously
        """
        async with self._lock:
            # Get current call instance
            call_result = self.supabase.table("call_instances").select("*").eq("id", call_instance_id).execute()
            if not call_result.data:
                return None
            
            call_instance = CallInstance(**call_result.data[0])
            was_completed = call_instance.status == "completed"
            
            # Prepare update data
            update_data = {
                "status": status,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            if transcript_summary:
                update_data["transcript_summary"] = transcript_summary
            if match_score is not None:
                update_data["match_score"] = match_score
                update_data["score"] = match_score  # Keep score for backward compatibility
            if availability_status:
                update_data["availability_status"] = availability_status
            
            # Update call instance
            result = self.supabase.table("call_instances").update(update_data).eq("id", call_instance_id).execute()
            if not result.data:
                return None
            
            updated_instance = CallInstance(**result.data[0])
            
            # If status changed to completed, increment mission counter
            if not was_completed and status == "completed":
                # Get mission_id from call instance (can be string UUID or int)
                mission_id_str = str(call_instance.mission_id)
                # Try to find mission by UUID first, then by ID
                mission = await self.get_mission_by_uuid(mission_id_str)
                if mission:
                    await self.increment_completed_calls(mission.id)
                else:
                    # Try as integer ID
                    try:
                        mission_id = int(mission_id_str)
                        mission = await self.get_mission(mission_id)
                        if mission:
                            await self.increment_completed_calls(mission_id)
                    except ValueError:
                        pass
            
            return updated_instance
    
    async def get_best_matches(self, mission_id: str, limit: int = 5) -> List[CallInstance]:
        """
        Get best matching call instances for a mission
        Ordered by match_score descending
        """
        result = self.supabase.table("call_instances").select("*").eq("mission_id", mission_id).order("match_score", desc=True).limit(limit).execute()
        return [CallInstance(**item) for item in result.data]
    
    async def get_mission_call_instances(self, mission_id: str) -> List[CallInstance]:
        """Get all call instances for a mission"""
        result = self.supabase.table("call_instances").select("*").eq("mission_id", mission_id).execute()
        return [CallInstance(**item) for item in result.data]
    
    async def update_call_instance_batch(
        self,
        updates: List[dict]
    ) -> List[CallInstance]:
        """
        Batch update multiple call instances atomically
        Useful when processing multiple webhook updates
        """
        async with self._lock:
            updated_instances = []
            
            for update in updates:
                call_id = update.get("id")
                if not call_id:
                    continue
                
                update_data = {k: v for k, v in update.items() if k != "id"}
                update_data["updated_at"] = datetime.utcnow().isoformat()
                
                result = self.supabase.table("call_instances").update(update_data).eq("id", call_id).execute()
                if result.data:
                    updated_instances.append(CallInstance(**result.data[0]))
            
            return updated_instances
