from typing import Generic, TypeVar, List, Optional
from abc import ABC

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")
ResponseSchemaType = TypeVar("ResponseSchemaType")


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType, ResponseSchemaType], ABC):
    """Base service for business logic"""
    
    def __init__(self, repository):
        self.repository = repository
    
    async def get_by_id(self, id: int) -> Optional[ResponseSchemaType]:
        """Get a record by ID"""
        model = await self.repository.get_by_id(id)
        if model:
            return self._to_response(model)
        return None
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[ResponseSchemaType]:
        """Get all records"""
        models = await self.repository.get_all(skip, limit)
        return [self._to_response(model) for model in models]
    
    async def create(self, data: CreateSchemaType) -> ResponseSchemaType:
        """Create a new record"""
        model = await self.repository.create(data.model_dump())
        return self._to_response(model)
    
    async def update(self, id: int, data: UpdateSchemaType) -> Optional[ResponseSchemaType]:
        """Update a record"""
        update_data = {k: v for k, v in data.model_dump().items() if v is not None}
        model = await self.repository.update(id, update_data)
        if model:
            return self._to_response(model)
        return None
    
    async def delete(self, id: int) -> bool:
        """Delete a record"""
        return await self.repository.delete(id)
    
    def _to_response(self, model: ModelType) -> ResponseSchemaType:
        """Convert model to response schema"""
        raise NotImplementedError("Subclasses must implement _to_response method")
