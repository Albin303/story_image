import json
import hashlib
import functools
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)

# Simple in-memory cache for demo
_cache = {}

class CacheManager:
    def __init__(self):
        self.enabled = True
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        return _cache.get(key)
    
    def set(self, key: str, value: Any, timeout: int = 3600) -> bool:
        """Set value in cache"""
        _cache[key] = value
        return True
    
    def generate_key(self, prefix: str, *args) -> str:
        """Generate cache key from arguments"""
        key_string = f"{prefix}:" + ":".join(str(arg) for arg in args)
        return hashlib.md5(key_string.encode()).hexdigest()

# Global cache instance
cache_manager = CacheManager()

def cache_result(timeout: int = 3600, prefix: str = "default"):
    """Decorator to cache function results"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = cache_manager.generate_key(
                f"{prefix}:{func.__name__}", 
                *args, 
                *kwargs.values()
            )
            
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                logger.info(f"Cache hit for {func.__name__}")
                return cached_result
            
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, timeout)
            
            return result
        return wrapper
    return decorator
