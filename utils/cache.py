"""
Caching utilities for the Property Analysis MCP Server.

Provides simple in-memory caching with TTL support.
"""

import time
from typing import Any, Optional, Dict, Callable
from functools import wraps
import hashlib
import json


class SimpleCache:
    """Simple in-memory cache with TTL support."""
    
    def __init__(self):
        self._cache: Dict[str, tuple[Any, float]] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired."""
        if key in self._cache:
            value, expiry = self._cache[key]
            if time.time() < expiry:
                return value
            else:
                del self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: int):
        """Set value in cache with TTL."""
        expiry = time.time() + ttl_seconds
        self._cache[key] = (value, expiry)
    
    def delete(self, key: str):
        """Delete key from cache."""
        if key in self._cache:
            del self._cache[key]
    
    def clear(self):
        """Clear all cache entries."""
        self._cache.clear()
    
    def size(self) -> int:
        """Get number of cached items."""
        # Clean expired entries first
        current_time = time.time()
        expired_keys = [k for k, (_, expiry) in self._cache.items() if current_time >= expiry]
        for key in expired_keys:
            del self._cache[key]
        return len(self._cache)


# Global cache instance
_global_cache = SimpleCache()


def get_cache_key(*args, **kwargs) -> str:
    """
    Generate a cache key from function arguments.
    
    Args:
        *args: Positional arguments
        **kwargs: Keyword arguments
        
    Returns:
        Cache key string
    """
    # Create a deterministic string from args
    key_data = {
        'args': args,
        'kwargs': sorted(kwargs.items())
    }
    key_str = json.dumps(key_data, sort_keys=True, default=str)
    return hashlib.md5(key_str.encode()).hexdigest()


def cached(ttl_seconds: int):
    """
    Decorator to cache function results.
    
    Args:
        ttl_seconds: Time to live in seconds
        
    Usage:
        @cached(ttl_seconds=3600)
        async def my_function(arg1, arg2):
            # expensive operation
            return result
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}:{get_cache_key(*args, **kwargs)}"
            
            # Try to get from cache
            cached_value = _global_cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function and cache result
            result = await func(*args, **kwargs)
            _global_cache.set(cache_key, result, ttl_seconds)
            return result
        
        return wrapper
    return decorator


def get_cache() -> SimpleCache:
    """Get the global cache instance."""
    return _global_cache


def clear_cache():
    """Clear all cache entries."""
    _global_cache.clear()
