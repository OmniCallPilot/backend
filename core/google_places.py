import asyncio
from typing import List, Optional
import httpx
from core.config import settings
from schemas.orchestrator import ProviderInfo


class GooglePlacesClient:
    """Client for Google Places API"""
    
    def __init__(self):
        self.api_key = settings.google_places_api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place"
    
    async def search_nearby(
        self,
        service_type: str,
        location: dict,
        radius: int = 5000,
        max_results: int = 15
    ) -> List[ProviderInfo]:
        """
        Search for nearby providers using Google Places API
        
        Args:
            service_type: Type of service (e.g., "plumber", "electrician")
            location: Dict with 'lat' and 'lng' keys
            radius: Search radius in meters (default 5000m = 5km)
            max_results: Maximum number of results (max 15)
        
        Returns:
            List of ProviderInfo objects
        """
        if max_results > 15:
            max_results = 15
        
        lat = location.get("lat")
        lng = location.get("lng")
        
        if not lat or not lng:
            raise ValueError("Location must contain 'lat' and 'lng' keys")
        
        # Build search query
        query = f"{service_type} near me"
        
        # Text search endpoint
        url = f"{self.base_url}/textsearch/json"
        params = {
            "query": query,
            "location": f"{lat},{lng}",
            "radius": radius,
            "key": self.api_key
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
        
        providers = []
        results = data.get("results", [])[:max_results]
        
        for result in results:
            # Get place details for phone number
            place_id = result.get("place_id")
            if place_id:
                details = await self.get_place_details(place_id)
                phone = details.get("formatted_phone_number") or details.get("international_phone_number")
            else:
                phone = None
            
            # Calculate distance if geometry is available
            distance = None
            if "geometry" in result and "location" in result["geometry"]:
                result_lat = result["geometry"]["location"].get("lat")
                result_lng = result["geometry"]["location"].get("lng")
                if result_lat and result_lng:
                    distance = self._calculate_distance(
                        lat, lng, result_lat, result_lng
                    )
            
            provider = ProviderInfo(
                place_id=place_id or "",
                name=result.get("name", ""),
                phone=phone,
                address=result.get("formatted_address"),
                rating=result.get("rating"),
                user_ratings_total=result.get("user_ratings_total"),
                distance=distance,
                latitude=result.get("geometry", {}).get("location", {}).get("lat"),
                longitude=result.get("geometry", {}).get("location", {}).get("lng")
            )
            providers.append(provider)
        
        return providers
    
    async def get_place_details(self, place_id: str) -> dict:
        """Get detailed information about a place"""
        url = f"{self.base_url}/details/json"
        params = {
            "place_id": place_id,
            "fields": "formatted_phone_number,international_phone_number,name,rating,formatted_address",
            "key": self.api_key
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
        
        return data.get("result", {})
    
    @staticmethod
    def _calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points using Haversine formula (in meters)"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371000  # Earth radius in meters
        
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lat = radians(lat2 - lat1)
        delta_lng = radians(lng2 - lng1)
        
        a = sin(delta_lat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(delta_lng / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        
        return R * c
