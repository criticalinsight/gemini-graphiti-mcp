"""Graphiti knowledge graph layer for MCP server."""

import asyncio
import logging
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from graphiti_core import Graphiti
from graphiti_core.edges import EntityEdge
from graphiti_core.nodes import EntityNode, EpisodeType
from graphiti_core.search.search_config import SearchConfig

from graphiti_mcp.config import settings

logger = logging.getLogger(__name__)


class GraphitiLayer:
    """Graphiti knowledge graph integration layer."""

    def __init__(self):
        """Initialize Graphiti layer."""
        self._client: Optional[Graphiti] = None
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize the Graphiti client with FalkorDB or Neo4j."""
        if self._initialized:
            return

        try:
            # Import correct Gemini clients
            from graphiti_core.llm_client.config import LLMConfig
            from graphiti_core.llm_client.gemini_client import GeminiClient
            from graphiti_core.embedder.gemini import GeminiEmbedder, GeminiEmbedderConfig
            from graphiti_core.cross_encoder.gemini_reranker_client import GeminiRerankerClient

            # Debug API Key
            masked_key = f"{settings.gemini_api_key[:5]}...{settings.gemini_api_key[-5:]}" if settings.gemini_api_key else "None"
            logger.info(f"Initializing Graphiti with Gemini API Key: {masked_key}")
            print(f"DEBUG: Initializing Graphiti with Gemini API Key: {masked_key}")

            # Set environment variable for google-genai client auto-discovery
            import os
            os.environ["GOOGLE_API_KEY"] = settings.gemini_api_key

            # Initialize LLM Client
            llm_config = LLMConfig(
                api_key=settings.gemini_api_key,
                model="gemini-2.0-flash",
            )
            llm_client = GeminiClient(config=llm_config)

            # Initialize Embedder
            embedder = GeminiEmbedder(
                config=GeminiEmbedderConfig(
                    api_key=settings.gemini_api_key,
                    embedding_model="models/gemini-embedding-001",
                )
            )

            # Initialize Reranker (Cross Encoder)
            cross_encoder = GeminiRerankerClient(config=llm_config)

            # Use optimized FalkorDB driver (Redis protocol)
            from graphiti_core.driver.falkordb_driver import FalkorDriver
            
            logger.info(f"Connecting to FalkorDB at {settings.falkordb_host}:{settings.falkordb_port}")
            driver = FalkorDriver(
                host=settings.falkordb_host,
                port=settings.falkordb_port
            )
            
            self._client = Graphiti(
                graph_driver=driver,
                llm_client=llm_client,
                embedder=embedder,
                cross_encoder=cross_encoder,
            )


            # Build indices for efficient search
            await self._client.build_indices_and_constraints()
            self._initialized = True
            logger.info("Graphiti layer initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Graphiti: {e}")
            raise

        except Exception as e:
            logger.error(f"Failed to initialize Graphiti: {e}")
            raise

    async def add_episode(
        self,
        content: str,
        source: str = "user",
        group_id: Optional[str] = None,
        source_description: str = "MCP input",
    ) -> dict[str, Any]:
        """
        Add an episode to the knowledge graph.

        Args:
            content: The text content to ingest
            source: Source type (user, assistant, system, etc.)
            group_id: Optional group ID for organizing episodes
            source_description: Description of the source

        Returns:
            Dictionary with episode details
        """
        await self.initialize()

        episode_id = str(uuid4())
        timestamp = datetime.now()

        try:
            await self._client.add_episode(
                name=f"episode_{episode_id[:8]}",
                episode_body=content,
                source=EpisodeType.message,
                source_description=source_description,
                group_id=group_id or "default",
                reference_time=timestamp,
            )

            return {
                "episode_id": episode_id,
                "content": content,
                "source": source,
                "group_id": group_id or "default",
                "timestamp": timestamp.isoformat(),
                "status": "success",
            }

        except Exception as e:
            logger.error(f"Failed to add episode: {e}")
            return {
                "episode_id": episode_id,
                "status": "error",
                "error": str(e),
            }

    async def search_facts(
        self,
        query: str,
        group_id: Optional[str] = None,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """
        Search for facts in the knowledge graph.

        Args:
            query: Search query
            group_id: Optional group ID filter
            limit: Maximum number of results

        Returns:
            List of matching facts
        """
        await self.initialize()

        try:
            # Import EntityNode locally to avoid circular imports if any
            from graphiti_core.nodes import EntityNode

            edges = await self._client.search(
                query=query,
                group_ids=[group_id] if group_id else None,
                num_results=limit,
            )

            # Collect node UUIDs
            node_uuids = set()
            for edge in edges:
                node_uuids.add(edge.source_node_uuid)
                node_uuids.add(edge.target_node_uuid)

            # Fetch nodes
            nodes_map = {}
            if node_uuids:
                start_time = datetime.now()
                nodes = await EntityNode.get_by_uuids(self._client.driver, list(node_uuids))
                nodes_map = {n.uuid: n for n in nodes}
                logger.debug(f"Fetched {len(nodes)} nodes in {(datetime.now() - start_time).total_seconds()}s")

            facts = []
            for edge in edges:
                source = nodes_map.get(edge.source_node_uuid)
                target = nodes_map.get(edge.target_node_uuid)
                
                facts.append({
                    "fact": edge.fact,
                    "subject": source.name if source else "Unknown",
                    "predicate": edge.name,
                    "object": target.name if target else "Unknown",
                    "created_at": edge.created_at.isoformat() if edge.created_at else None,
                    "valid_at": edge.valid_at.isoformat() if edge.valid_at else None,
                })

            return facts

        except Exception as e:
            logger.error(f"Search failed: {e}")
            import traceback
            traceback.print_exc()
            return []

    async def get_entities(
        self,
        group_id: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """
        Get entity nodes from the knowledge graph.

        Args:
            group_id: Optional group ID filter
            limit: Maximum number of results

        Returns:
            List of entity nodes
        """
        await self.initialize()

        try:
            from graphiti_core.nodes import EntityNode

            # For get_entities, we can use EntityNode.get_by_group_ids if group_id is provided
            # Otherwise we might have to search for edges and extract nodes, but get_by_group_ids is better if available.
            # EntityNode has get_by_group_ids!
            
            if group_id:
                nodes = await EntityNode.get_by_group_ids(
                    driver=self._client.driver,
                    group_ids=[group_id],
                    limit=limit
                )
            else:
                # If no group_id, fall back to search edges approach or maybe we can't efficiently list all?
                # Actually EntityNode.get_by_group_ids might require group_id.
                # Let's try to search edges if no group_id, or default to a common group/error.
                # But wait, we can just use search("") and collect nodes as before, but hydrating them.
                
                edges = await self._client.search(
                    query="",
                    group_ids=None,
                    num_results=limit,
                )
                
                node_uuids = set()
                for edge in edges:
                    node_uuids.add(edge.source_node_uuid)
                    node_uuids.add(edge.target_node_uuid)
                
                if not node_uuids:
                    return []
                    
                nodes = await EntityNode.get_by_uuids(self._client.driver, list(node_uuids))

            entities = []
            seen_ids = set()

            for node in nodes:
                if node.uuid not in seen_ids:
                    seen_ids.add(node.uuid)
                    entities.append({
                        "id": node.uuid,
                        "name": node.name,
                        "summary": node.summary if hasattr(node, 'summary') else None,
                        "group_id": node.group_id if hasattr(node, 'group_id') else None,
                    })

            return entities

        except Exception as e:
            logger.error(f"Failed to get entities: {e}")
            import traceback
            traceback.print_exc()
            return []



    async def get_relationships(
        self,
        entity_name: str,
        group_id: Optional[str] = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """
        Get relationships for a specific entity.

        Args:
            entity_name: Name of the entity
            group_id: Optional group ID filter
            limit: Maximum number of results

        Returns:
            List of relationships
        """
        await self.initialize()

        try:
            # Search for relationships involving the entity
            results = await self.search_facts(
                query=entity_name,
                group_id=group_id,
                limit=limit,
            )

            return results

        except Exception as e:
            logger.error(f"Failed to get relationships: {e}")
            return []

    async def clear_graph(self, group_id: Optional[str] = None) -> dict[str, Any]:
        """
        Clear the knowledge graph.

        Args:
            group_id: Optional group ID to clear (if None, clears all)

        Returns:
            Status dictionary
        """
        await self.initialize()

        try:
            # Note: Graphiti doesn't have a direct clear method
            # This is a placeholder for future implementation
            logger.warning("Graph clearing not fully implemented yet")
            return {
                "status": "warning",
                "message": "Graph clearing requires manual database operation",
            }

        except Exception as e:
            logger.error(f"Failed to clear graph: {e}")
            return {
                "status": "error",
                "error": str(e),
            }

    async def close(self) -> None:
        """Close the Graphiti client connection."""
        if self._client:
            await self._client.close()
            self._initialized = False
            logger.info("Graphiti layer closed")


# Global instance
graphiti_layer = GraphitiLayer()
