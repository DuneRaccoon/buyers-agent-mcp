"""
Geographic utilities for the Property Analysis MCP Server.

Provides geocoding, distance calculations, and geographic data operations.
"""

from typing import Optional, Tuple, Dict, Any
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import asyncio
from functools import lru_cache


# Initialize geocoder
_geocoder = Nominatim(user_agent="property_analysis_mcp")


@lru_cache(maxsize=1000)
def geocode_address(address: str) -> Optional[Tuple[float, float]]:
    """
    Geocode an address to lat/lon coordinates.
    
    Args:
        address: Address string to geocode
        
    Returns:
        Tuple of (latitude, longitude) or None if not found
    """
    try:
        location = _geocoder.geocode(address, timeout=10)
        if location:
            return (location.latitude, location.longitude)
    except Exception as e:
        print(f"Geocoding error for {address}: {e}")
    
    return None


async def geocode_address_async(address: str) -> Optional[Tuple[float, float]]:
    """
    Async wrapper for geocoding.
    
    Args:
        address: Address string to geocode
        
    Returns:
        Tuple of (latitude, longitude) or None if not found
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, geocode_address, address)


def calculate_distance_miles(
    coord1: Tuple[float, float],
    coord2: Tuple[float, float]
) -> float:
    """
    Calculate distance between two coordinates in miles.
    
    Args:
        coord1: First coordinate (lat, lon)
        coord2: Second coordinate (lat, lon)
        
    Returns:
        Distance in miles
    """
    return geodesic(coord1, coord2).miles


def is_within_radius(
    center: Tuple[float, float],
    point: Tuple[float, float],
    radius_miles: float
) -> bool:
    """
    Check if a point is within a radius of a center point.
    
    Args:
        center: Center coordinate (lat, lon)
        point: Point to check (lat, lon)
        radius_miles: Radius in miles
        
    Returns:
        True if point is within radius
    """
    distance = calculate_distance_miles(center, point)
    return distance <= radius_miles


def parse_location(location: str) -> Dict[str, Any]:
    """
    Parse a location string into components.
    
    Args:
        location: Location string (address, city, zip, etc.)
        
    Returns:
        Dict with parsed components and coordinates
    """
    coords = geocode_address(location)
    
    result = {
        "original": location,
        "coordinates": coords,
        "latitude": coords[0] if coords else None,
        "longitude": coords[1] if coords else None
    }
    
    # Try to parse components from the original string
    parts = location.split(',')
    if len(parts) >= 2:
        result["city"] = parts[-2].strip() if len(parts) >= 2 else None
        result["state"] = parts[-1].strip() if len(parts) >= 1 else None
    
    return result


def get_bounding_box(
    center: Tuple[float, float],
    radius_miles: float
) -> Dict[str, float]:
    """
    Get a bounding box around a center point.
    
    Args:
        center: Center coordinate (lat, lon)
        radius_miles: Radius in miles
        
    Returns:
        Dict with min_lat, max_lat, min_lon, max_lon
    """
    # Approximate: 1 degree latitude ~= 69 miles
    # Longitude varies by latitude but use approximation
    lat_delta = radius_miles / 69.0
    lon_delta = radius_miles / (69.0 * abs(geodesic((center[0], 0), (center[0], 1)).miles / 69.0))
    
    return {
        "min_lat": center[0] - lat_delta,
        "max_lat": center[0] + lat_delta,
        "min_lon": center[1] - lon_delta,
        "max_lon": center[1] + lon_delta
    }