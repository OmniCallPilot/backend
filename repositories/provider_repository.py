from typing import Optional, List
from .base import BaseRepository
from models.provider import Provider


class ProviderRepository(BaseRepository[Provider]):
    """Repository for provider data operations"""
    
    def __init__(self):
        super().__init__(Provider, "providers")
    
    async def get_by_phone(self, phone: str) -> Optional[Provider]:
        """Get provider by phone number"""
        result = self.supabase.table(self.table_name).select("*").eq("phone", phone).execute()
        if result.data:
            return Provider(**result.data[0])
        return None
    
    async def get_by_rating(self, min_rating: float) -> List[Provider]:
        """Get providers with minimum rating"""
        result = self.supabase.table(self.table_name).select("*").gte("rating", min_rating).order("rating", desc=True).execute()
        return [Provider(**item) for item in result.data]
