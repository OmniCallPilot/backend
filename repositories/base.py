from typing import Generic, TypeVar, Type, Optional, List
from supabase import Client

from core.database import get_supabase_client

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    """Base repository for data persistence operations"""
    
    def __init__(self, model: Type[ModelType], table_name: str):
        self.model = model
        self.table_name = table_name
        self.supabase: Client = get_supabase_client()
    
    async def get_by_id(self, id: int) -> Optional[ModelType]:
        """Get a record by ID"""
        result = self.supabase.table(self.table_name).select("*").eq("id", id).execute()
        if result.data:
            return self.model(**result.data[0])
        return None
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """Get all records with pagination"""
        result = self.supabase.table(self.table_name).select("*").range(skip, skip + limit - 1).execute()
        return [self.model(**item) for item in result.data]
    
    async def create(self, data: dict) -> ModelType:
        """Create a new record"""
        result = self.supabase.table(self.table_name).insert(data).execute()
        return self.model(**result.data[0])
    
    async def update(self, id: int, data: dict) -> Optional[ModelType]:
        """Update a record by ID"""
        result = self.supabase.table(self.table_name).update(data).eq("id", id).execute()
        if result.data:
            return self.model(**result.data[0])
        return None
    
    async def delete(self, id: int) -> bool:
        """Delete a record by ID"""
        result = self.supabase.table(self.table_name).delete().eq("id", id).execute()
        return len(result.data) > 0
