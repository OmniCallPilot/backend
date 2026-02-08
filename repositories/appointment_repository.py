from typing import Optional, List
from .base import BaseRepository
from models.appointment import Appointment


class AppointmentRepository(BaseRepository[Appointment]):
    """Repository for appointment data operations"""
    
    def __init__(self):
        super().__init__(Appointment, "appointments")
    
    async def get_by_user_id(self, user_id: str) -> List[Appointment]:
        """Get appointments by user ID"""
        result = self.supabase.table(self.table_name).select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return [Appointment(**item) for item in result.data]
    
    async def get_by_status(self, status: str) -> List[Appointment]:
        """Get appointments by status"""
        result = self.supabase.table(self.table_name).select("*").eq("status", status).execute()
        return [Appointment(**item) for item in result.data]
    
    async def get_by_call_sid(self, call_sid: str) -> Optional[Appointment]:
        """Get appointment by call SID"""
        result = self.supabase.table(self.table_name).select("*").eq("call_sid", call_sid).execute()
        if result.data:
            return Appointment(**result.data[0])
        return None
