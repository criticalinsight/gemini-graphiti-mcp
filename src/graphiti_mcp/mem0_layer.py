"""Mem0 memory layer for token-efficient short-term memory."""

import logging
from typing import Any, Optional

from mem0 import Memory

from graphiti_mcp.config import settings

logger = logging.getLogger(__name__)


class Mem0Layer:
    """Mem0 memory integration layer for token-efficient memory management."""

    def __init__(self):
        """Initialize Mem0 layer."""
        self._memory: Optional[Memory] = None
        self._initialized = False

    def initialize(self) -> None:
        """Initialize the Mem0 client."""
        if self._initialized:
            return

        try:
            # Set GOOGLE_API_KEY for Mem0/GoogleGenAI
            import os
            os.environ["GOOGLE_API_KEY"] = settings.gemini_api_key

            # Configure Mem0 with Gemini as LLM provider
            config = {
                "llm": {
                    "provider": "gemini",
                    "config": {
                        "model": "gemini-2.0-flash",
                        "api_key": settings.gemini_api_key,
                    },
                },
                "embedder": {
                    "provider": "gemini",
                    "config": {
                        "model": "models/text-embedding-004",
                        "api_key": settings.gemini_api_key,
                    },
                },
                "vector_store": {
                    "provider": "chroma",
                    "config": {
                        "collection_name": "graphiti_mcp_memories",
                        "path": "./.mem0_data",
                    },
                },
            }

            self._memory = Memory.from_config(config)
            self._initialized = True
            logger.info("Mem0 layer initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Mem0: {e}")
            raise

    def add_memory(
        self,
        messages: list[dict[str, str]],
        user_id: str = "default",
        metadata: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """
        Add memories from conversation messages.

        Args:
            messages: List of message dicts with 'role' and 'content'
            user_id: User identifier for memory scoping
            metadata: Optional metadata to attach

        Returns:
            Dictionary with memory operation results
        """
        self.initialize()

        try:
            result = self._memory.add(
                messages=messages,
                user_id=user_id,
                metadata=metadata or {},
            )

            return {
                "status": "success",
                "memories_added": len(result.get("results", [])) if isinstance(result, dict) else 0,
                "user_id": user_id,
            }

        except Exception as e:
            logger.error(f"Failed to add memory: {e}")
            return {
                "status": "error",
                "error": str(e),
            }

    def search_memories(
        self,
        query: str,
        user_id: str = "default",
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """
        Search for relevant memories.

        Args:
            query: Search query
            user_id: User identifier
            limit: Maximum number of results

        Returns:
            List of matching memories
        """
        self.initialize()

        try:
            results = self._memory.search(
                query=query,
                user_id=user_id,
                limit=limit,
            )

            memories = []
            for item in results.get("results", []):
                memories.append({
                    "id": item.get("id"),
                    "memory": item.get("memory"),
                    "score": item.get("score"),
                    "created_at": item.get("created_at"),
                })

            return memories

        except Exception as e:
            logger.error(f"Memory search failed: {e}")
            return []

    def get_memories(
        self,
        user_id: str = "default",
    ) -> list[dict[str, Any]]:
        """
        Get all memories for a user.

        Args:
            user_id: User identifier

        Returns:
            List of all memories
        """
        self.initialize()

        try:
            results = self._memory.get_all(user_id=user_id)

            memories = []
            for item in results.get("results", []):
                memories.append({
                    "id": item.get("id"),
                    "memory": item.get("memory"),
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                })

            return memories

        except Exception as e:
            logger.error(f"Failed to get memories: {e}")
            return []

    def update_memory(
        self,
        memory_id: str,
        data: str,
    ) -> dict[str, Any]:
        """
        Update an existing memory.

        Args:
            memory_id: Memory identifier
            data: New memory content

        Returns:
            Status dictionary
        """
        self.initialize()

        try:
            result = self._memory.update(
                memory_id=memory_id,
                data=data,
            )

            return {
                "status": "success",
                "memory_id": memory_id,
                "result": result,
            }

        except Exception as e:
            logger.error(f"Failed to update memory: {e}")
            return {
                "status": "error",
                "error": str(e),
            }

    def delete_memory(
        self,
        memory_id: str,
    ) -> dict[str, Any]:
        """
        Delete a specific memory.

        Args:
            memory_id: Memory identifier

        Returns:
            Status dictionary
        """
        self.initialize()

        try:
            self._memory.delete(memory_id=memory_id)

            return {
                "status": "success",
                "memory_id": memory_id,
                "deleted": True,
            }

        except Exception as e:
            logger.error(f"Failed to delete memory: {e}")
            return {
                "status": "error",
                "error": str(e),
            }

    def delete_all_memories(
        self,
        user_id: str = "default",
    ) -> dict[str, Any]:
        """
        Delete all memories for a user.

        Args:
            user_id: User identifier

        Returns:
            Status dictionary
        """
        self.initialize()

        try:
            self._memory.delete_all(user_id=user_id)

            return {
                "status": "success",
                "user_id": user_id,
                "deleted_all": True,
            }

        except Exception as e:
            logger.error(f"Failed to delete all memories: {e}")
            return {
                "status": "error",
                "error": str(e),
            }


# Global instance
mem0_layer = Mem0Layer()
