from typing import List
from fastapi import APIRouter, HTTPException, status
from schemas.provider import ProviderCreate, ProviderUpdate, ProviderResponse
from services.provider_service import ProviderService

router = APIRouter()
service = ProviderService()


@router.post("/", response_model=ProviderResponse, status_code=status.HTTP_201_CREATED)
async def create_provider(provider: ProviderCreate):
    """Create a new provider"""
    return await service.create(provider)


@router.get("/", response_model=List[ProviderResponse])
async def get_providers(skip: int = 0, limit: int = 100):
    """Get all providers"""
    return await service.get_all(skip, limit)


@router.get("/{provider_id}", response_model=ProviderResponse)
async def get_provider(provider_id: int):
    """Get provider by ID"""
    provider = await service.get_by_id(provider_id)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider with id {provider_id} not found"
        )
    return provider


@router.get("/phone/{phone}", response_model=ProviderResponse)
async def get_provider_by_phone(phone: str):
    """Get provider by phone number"""
    provider = await service.get_by_phone(phone)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider with phone {phone} not found"
        )
    return provider


@router.get("/ranked/list", response_model=List[ProviderResponse])
async def get_ranked_providers(min_rating: float = 0.0):
    """Get ranked providers by rating"""
    return await service.rank_providers(min_rating)


@router.put("/{provider_id}", response_model=ProviderResponse)
async def update_provider(provider_id: int, provider: ProviderUpdate):
    """Update a provider"""
    updated = await service.update(provider_id, provider)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider with id {provider_id} not found"
        )
    return updated


@router.delete("/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_provider(provider_id: int):
    """Delete a provider"""
    deleted = await service.delete(provider_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider with id {provider_id} not found"
        )
