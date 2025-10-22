"""
Base API client with rate limiting, retries, and error handling.
"""

import httpx
import asyncio
from typing import Optional, Dict, Any
from aiolimiter import AsyncLimiter
from tenacity import retry, stop_after_attempt, wait_exponential
from config import settings


class BaseAPIClient:
    """Base class for API clients with common functionality."""
    
    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        rate_limit_per_minute: int = 60,
        timeout: int = 30
    ):
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout
        self._rate_limiter = AsyncLimiter(rate_limit_per_minute, 60)
        self._client: Optional[httpx.AsyncClient] = None
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self.timeout)
        return self._client
    
    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None
    
    def _get_headers(self, additional_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """Get request headers with API key if available."""
        headers = {
            "User-Agent": "PropertyAnalysisMCP/1.0",
            "Accept": "application/json"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        if additional_headers:
            headers.update(additional_headers)
        
        return headers
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        additional_headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Make an API request with rate limiting and retries.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters
            json_data: JSON body data
            additional_headers: Additional headers
            
        Returns:
            Response data as dict
            
        Raises:
            httpx.HTTPStatusError: On HTTP errors
        """
        async with self._rate_limiter:
            client = await self._get_client()
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            headers = self._get_headers(additional_headers)
            
            response = await client.request(
                method=method,
                url=url,
                params=params,
                json=json_data,
                headers=headers
            )
            
            response.raise_for_status()
            return response.json()
    
    async def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Make a GET request."""
        return await self._request("GET", endpoint, params=params, **kwargs)
    
    async def post(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Make a POST request."""
        return await self._request("POST", endpoint, json_data=json_data, **kwargs)


class MockAPIClient(BaseAPIClient):
    """Mock API client for testing without real API keys."""
    
    def __init__(self):
        super().__init__(base_url="https://mock.api", api_key=None)
    
    async def get_mock_property_data(self, address: str) -> Dict[str, Any]:
        """Return mock property data for testing."""
        return {
            "address": address,
            "price": 450000,
            "bedrooms": 3,
            "bathrooms": 2.5,
            "square_feet": 2100,
            "lot_size_sqft": 7500,
            "year_built": 2005,
            "property_type": "single_family",
            "zestimate": 465000,
            "rent_zestimate": 2800
        }
