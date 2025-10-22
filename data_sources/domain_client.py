"""
Domain.com.au API client for Australian property data.
"""

from typing import List, Dict, Any, Optional
from .base_client import BaseAPIClient
from config import settings, DOMAIN_API_BASE, RATE_LIMIT_DOMAIN, CACHE_TTL_PROPERTY_DETAILS
from utils.cache import cached


class DomainClient(BaseAPIClient):
    """Client for Domain.com.au API."""
    
    def __init__(self):
        super().__init__(
            base_url=DOMAIN_API_BASE,
            api_key=settings.domain_api_key,
            rate_limit_per_minute=RATE_LIMIT_DOMAIN
        )
    
    def is_available(self) -> bool:
        """Check if Domain API is configured."""
        return settings.has_domain_access()
    
    @cached(ttl_seconds=CACHE_TTL_PROPERTY_DETAILS)
    async def search_properties(
        self,
        locations: List[str],
        property_types: Optional[List[str]] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        min_bedrooms: Optional[int] = None,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        Search for properties on Domain.
        
        Args:
            locations: List of suburb/location names
            property_types: Property types to filter
            min_price: Minimum price
            max_price: Maximum price
            min_bedrooms: Minimum bedrooms
            page_size: Results per page
            
        Returns:
            Search results with property listings
        """
        if not self.is_available():
            raise ValueError("Domain API key not configured")
        
        params = {
            "locations": locations,
            "pageSize": page_size
        }
        
        if property_types:
            params["propertyTypes"] = property_types
        if min_price:
            params["minPrice"] = min_price
        if max_price:
            params["maxPrice"] = max_price
        if min_bedrooms:
            params["minBedrooms"] = min_bedrooms
        
        return await self.post("listings/residential/_search", json_data=params)
    
    @cached(ttl_seconds=CACHE_TTL_PROPERTY_DETAILS)
    async def get_property_details(self, listing_id: str) -> Dict[str, Any]:
        """
        Get detailed information for a specific listing.
        
        Args:
            listing_id: Domain listing ID
            
        Returns:
            Detailed property information
        """
        if not self.is_available():
            raise ValueError("Domain API key not configured")
        
        return await self.get(f"listings/{listing_id}")
    
    @cached(ttl_seconds=3600)
    async def get_suburb_performance(self, suburb: str, state: str) -> Dict[str, Any]:
        """
        Get market performance statistics for a suburb.
        
        Args:
            suburb: Suburb name
            state: State abbreviation (NSW, VIC, etc.)
            
        Returns:
            Market performance metrics
        """
        if not self.is_available():
            raise ValueError("Domain API key not configured")
        
        return await self.get(f"suburbPerformanceStatistics/{state}/{suburb}")
