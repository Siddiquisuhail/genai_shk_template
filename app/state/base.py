"""
Base classes for state management.

This module defines the abstract base class for state management.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
import json
import pickle

from app.core.logging import get_logger

logger = get_logger(__name__)


class StateData:
    """Data model for state storage."""
    
    def __init__(self, key: str, value: Any, ttl: Optional[int] = None):
        self.key = key
        self.value = value
        self.ttl = ttl


class BaseStateManager(ABC):
    """Abstract base class for state management."""
    
    def __init__(self):
        self.logger = get_logger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a value in state."""
        pass
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Get a value from state."""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete a value from state."""
        pass
    
    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check if a key exists in state."""
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        """Clear all state."""
        pass
    
    async def set_json(self, key: str, value: Dict[str, Any], ttl: Optional[int] = None) -> bool:
        """Set a JSON value in state."""
        try:
            json_str = json.dumps(value)
            return await self.set(key, json_str, ttl)
        except Exception as e:
            self.logger.error(f"Failed to serialize JSON for key {key}: {e}")
            return False
    
    async def get_json(self, key: str) -> Optional[Dict[str, Any]]:
        """Get a JSON value from state."""
        try:
            value = await self.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            self.logger.error(f"Failed to deserialize JSON for key {key}: {e}")
            return None
    
    async def set_pickle(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a pickled value in state."""
        try:
            pickle_data = pickle.dumps(value)
            return await self.set(key, pickle_data, ttl)
        except Exception as e:
            self.logger.error(f"Failed to pickle value for key {key}: {e}")
            return False
    
    async def get_pickle(self, key: str) -> Optional[Any]:
        """Get a pickled value from state."""
        try:
            value = await self.get(key)
            if value is None:
                return None
            return pickle.loads(value)
        except Exception as e:
            self.logger.error(f"Failed to unpickle value for key {key}: {e}")
            return None
    
    async def increment(self, key: str, amount: int = 1, ttl: Optional[int] = None) -> Optional[int]:
        """Increment a numeric value in state."""
        try:
            current = await self.get(key)
            if current is None:
                new_value = amount
            else:
                new_value = int(current) + amount
            
            success = await self.set(key, new_value, ttl)
            return new_value if success else None
        except Exception as e:
            self.logger.error(f"Failed to increment value for key {key}: {e}")
            return None
    
    async def get_size(self) -> int:
        """Get the size of the state store."""
        # Default implementation - override in subclasses
        return 0 