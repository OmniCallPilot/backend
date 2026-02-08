from typing import List, Optional
from .base import BaseService
from models.provider import Provider
from schemas.provider import ProviderCreate, ProviderUpdate, ProviderResponse
from repositories.provider_repository import ProviderRepository


class ProviderService(BaseService[Provider, ProviderCreate, ProviderUpdate, ProviderResponse]):
    """Service for provider business logic"""
    
    def __init__(self):
        super().__init__(ProviderRepository())
    
    def _to_response(self, model: Provider) -> ProviderResponse:
        """Convert Provider model to ProviderResponse"""
        return ProviderResponse(
            id=model.id,
            name=model.name,
            phone=model.phone,
            email=model.email,
            rating=model.rating,
            total_calls=model.total_calls,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
    
    async def get_by_phone(self, phone: str) -> Optional[ProviderResponse]:
        """Get provider by phone number"""
        model = await self.repository.get_by_phone(phone)
        if model:
            return self._to_response(model)
        return None
    
    async def rank_providers(self, min_rating: float = 0.0) -> List[ProviderResponse]:
        """Rank providers by rating (business logic)"""
        models = await self.repository.get_by_rating(min_rating)
        return [self._to_response(model) for model in models]
