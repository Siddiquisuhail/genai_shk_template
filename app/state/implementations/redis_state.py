"""
Redis state management implementation.

This module implements Redis-based state management.
"""

import json
from typing import Any, Optional

import redis.asyncio as redis

from app.core.config import settings
from app.core.logging import get_logger
from app.state.base import BaseStateManager

logger = get_logger(__name__)


class RedisStateManager(BaseStateManager):
    """Redis-based state management implementation."""
    
    def __init__(self):
        super().__init__()
        self.redis_url = settings.redis_url
        self.db = settings.redis_db
        self._client: Optional[redis.Redis] = None
    
    async def _get_client(self) -> redis.Redis:
        """Get Redis client instance."""
        if self._client is None:
            self._client = redis.from_url(
                self.redis_url,
                db=self.db,
                decode_responses=True
            )
        return self._client
    
    async def test_connection(self) -> bool:
        """Test Redis connection."""
        try:
            client = await self._get_client()
            await client.ping()
            return True
        except Exception as e:
            self.logger.error(f"Redis connection test failed: {e}")
            return False
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a value in Redis."""
        try:
            client = await self._get_client()
            
            # Convert value to string if it's not already
            if not isinstance(value, str):
                value = str(value)
            
            if ttl:
                await client.setex(key, ttl, value)
            else:
                await client.set(key, value)
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to set key {key}: {e}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Get a value from Redis."""
        try:
            client = await self._get_client()
            value = await client.get(key)
            return value
        except Exception as e:
            self.logger.error(f"Failed to get key {key}: {e}")
            return None
    
    async def delete(self, key: str) -> bool:
        """Delete a value from Redis."""
        try:
            client = await self._get_client()
            result = await client.delete(key)
            return result > 0
        except Exception as e:
            self.logger.error(f"Failed to delete key {key}: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if a key exists in Redis."""
        try:
            client = await self._get_client()
            result = await client.exists(key)
            return result > 0
        except Exception as e:
            self.logger.error(f"Failed to check existence of key {key}: {e}")
            return False
    
    async def clear(self) -> bool:
        """Clear all keys in the current database."""
        try:
            client = await self._get_client()
            await client.flushdb()
            return True
        except Exception as e:
            self.logger.error(f"Failed to clear Redis database: {e}")
            return False
    
    async def get_size(self) -> int:
        """Get the number of keys in the current database."""
        try:
            client = await self._get_client()
            return await client.dbsize()
        except Exception as e:
            self.logger.error(f"Failed to get Redis database size: {e}")
            return 0
    
    async def set_json(self, key: str, value: dict, ttl: Optional[int] = None) -> bool:
        """Set a JSON value in Redis."""
        try:
            client = await self._get_client()
            json_str = json.dumps(value)
            
            if ttl:
                await client.setex(key, ttl, json_str)
            else:
                await client.set(key, json_str)
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to set JSON key {key}: {e}")
            return False
    
    async def get_json(self, key: str) -> Optional[dict]:
        """Get a JSON value from Redis."""
        try:
            client = await self._get_client()
            value = await client.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            self.logger.error(f"Failed to get JSON key {key}: {e}")
            return None
    
    async def increment(self, key: str, amount: int = 1, ttl: Optional[int] = None) -> Optional[int]:
        """Increment a numeric value in Redis."""
        try:
            client = await self._get_client()
            result = await client.incrby(key, amount)
            
            # Set TTL if specified
            if ttl:
                await client.expire(key, ttl)
            
            return result
        except Exception as e:
            self.logger.error(f"Failed to increment key {key}: {e}")
            return None
    
    async def close(self):
        """Close Redis connection."""
        if self._client:
            await self._client.close()
            self._client = None 