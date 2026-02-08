from typing import Optional, List
from .base import BaseRepository
from models.call_instance import CallInstance


class CallInstanceRepository(BaseRepository[CallInstance]):
    """Repository for call instance data operations"""
    
    def __init__(self):
        super().__init__(CallInstance, "call_instances")
    
    async def get_by_mission_id(self, mission_id: str) -> List[CallInstance]:
        """Get all call instances for a mission"""
        result = self.supabase.table(self.table_name).select("*").eq("mission_id", mission_id).execute()
        return [CallInstance(**item) for item in result.data]
    
    async def get_by_status(self, status: str) -> List[CallInstance]:
        """Get call instances by status"""
        result = self.supabase.table(self.table_name).select("*").eq("status", status).execute()
        return [CallInstance(**item) for item in result.data]
    
    async def get_by_call_sid(self, call_sid: str) -> Optional[CallInstance]:
        """Get call instance by call SID"""
        result = self.supabase.table(self.table_name).select("*").eq("call_sid", call_sid).execute()
        if result.data:
            return CallInstance(**result.data[0])
        return None
    
    async def update_score(self, id: int, score: float) -> Optional[CallInstance]:
        """Update call instance score"""
        return await self.update(id, {"score": score})
