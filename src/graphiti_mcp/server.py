"""MCP Server combining Graphiti knowledge graph with Mem0 memory layer."""

import asyncio
import json
import logging
import sys
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from graphiti_mcp.config import settings
from graphiti_mcp.graphiti_layer import graphiti_layer
from graphiti_mcp.mem0_layer import mem0_layer

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.mcp_log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger(__name__)

# Create MCP server instance
server = Server(settings.mcp_server_name)


# =============================================================================
# Tool Definitions
# =============================================================================

TOOLS = [
    # Graphiti Tools (Knowledge Graph)
    Tool(
        name="add_episode",
        description="Add an episode (text content) to the knowledge graph. Use this to store facts, conversations, or any knowledge that should be remembered long-term with relationships.",
        inputSchema={
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "The text content to add to the knowledge graph",
                },
                "source": {
                    "type": "string",
                    "description": "Source of the content (user, assistant, system)",
                    "default": "user",
                },
                "group_id": {
                    "type": "string",
                    "description": "Optional group ID for organizing related episodes",
                },
            },
            "required": ["content"],
        },
    ),
    Tool(
        name="search_facts",
        description="Search for facts and relationships in the knowledge graph. Returns entities and their relationships based on semantic and keyword matching.",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query to find relevant facts",
                },
                "group_id": {
                    "type": "string",
                    "description": "Optional group ID to filter results",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results",
                    "default": 10,
                },
            },
            "required": ["query"],
        },
    ),
    Tool(
        name="get_entities",
        description="Get all entity nodes from the knowledge graph. Entities are people, places, concepts, or things that have been extracted.",
        inputSchema={
            "type": "object",
            "properties": {
                "group_id": {
                    "type": "string",
                    "description": "Optional group ID to filter entities",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of entities to return",
                    "default": 50,
                },
            },
        },
    ),
    Tool(
        name="get_relationships",
        description="Get relationships for a specific entity from the knowledge graph.",
        inputSchema={
            "type": "object",
            "properties": {
                "entity_name": {
                    "type": "string",
                    "description": "Name of the entity to get relationships for",
                },
                "group_id": {
                    "type": "string",
                    "description": "Optional group ID to filter results",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of relationships",
                    "default": 20,
                },
            },
            "required": ["entity_name"],
        },
    ),
    # Mem0 Tools (Short-term Memory)
    Tool(
        name="add_memory",
        description="Add a memory from conversation messages. Use this for user preferences, recent context, and information that should be recalled quickly with minimal tokens.",
        inputSchema={
            "type": "object",
            "properties": {
                "messages": {
                    "type": "array",
                    "description": "List of message objects with 'role' and 'content'",
                    "items": {
                        "type": "object",
                        "properties": {
                            "role": {"type": "string"},
                            "content": {"type": "string"},
                        },
                    },
                },
                "user_id": {
                    "type": "string",
                    "description": "User identifier for memory scoping",
                    "default": "default",
                },
            },
            "required": ["messages"],
        },
    ),
    Tool(
        name="search_memories",
        description="Search for relevant memories. Returns the most relevant stored memories based on semantic similarity. Token-efficient retrieval.",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query to find relevant memories",
                },
                "user_id": {
                    "type": "string",
                    "description": "User identifier",
                    "default": "default",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of memories to return",
                    "default": 5,
                },
            },
            "required": ["query"],
        },
    ),
    Tool(
        name="get_memories",
        description="Get all memories for a user.",
        inputSchema={
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "string",
                    "description": "User identifier",
                    "default": "default",
                },
            },
        },
    ),
    Tool(
        name="update_memory",
        description="Update an existing memory by ID.",
        inputSchema={
            "type": "object",
            "properties": {
                "memory_id": {
                    "type": "string",
                    "description": "ID of the memory to update",
                },
                "data": {
                    "type": "string",
                    "description": "New memory content",
                },
            },
            "required": ["memory_id", "data"],
        },
    ),
    Tool(
        name="delete_memory",
        description="Delete a specific memory by ID.",
        inputSchema={
            "type": "object",
            "properties": {
                "memory_id": {
                    "type": "string",
                    "description": "ID of the memory to delete",
                },
            },
            "required": ["memory_id"],
        },
    ),
    Tool(
        name="delete_all_memories",
        description="Delete all memories for a user. Use with caution.",
        inputSchema={
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "string",
                    "description": "User identifier",
                    "default": "default",
                },
            },
        },
    ),
]


# =============================================================================
# MCP Handlers
# =============================================================================


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return the list of available tools."""
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls from MCP clients."""
    logger.info(f"Tool call: {name} with args: {arguments}")

    try:
        result = await execute_tool(name, arguments)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]

    except Exception as e:
        logger.error(f"Tool execution failed: {e}")
        error_result = {"status": "error", "error": str(e)}
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]


async def execute_tool(name: str, arguments: dict[str, Any]) -> Any:
    """Execute the specified tool with given arguments."""

    # Graphiti Tools
    if name == "add_episode":
        return await graphiti_layer.add_episode(
            content=arguments["content"],
            source=arguments.get("source", "user"),
            group_id=arguments.get("group_id"),
        )

    elif name == "search_facts":
        return await graphiti_layer.search_facts(
            query=arguments["query"],
            group_id=arguments.get("group_id"),
            limit=arguments.get("limit", 10),
        )

    elif name == "get_entities":
        return await graphiti_layer.get_entities(
            group_id=arguments.get("group_id"),
            limit=arguments.get("limit", 50),
        )

    elif name == "get_relationships":
        return await graphiti_layer.get_relationships(
            entity_name=arguments["entity_name"],
            group_id=arguments.get("group_id"),
            limit=arguments.get("limit", 20),
        )

    # Mem0 Tools
    elif name == "add_memory":
        return mem0_layer.add_memory(
            messages=arguments["messages"],
            user_id=arguments.get("user_id", "default"),
        )

    elif name == "search_memories":
        return mem0_layer.search_memories(
            query=arguments["query"],
            user_id=arguments.get("user_id", "default"),
            limit=arguments.get("limit", 5),
        )

    elif name == "get_memories":
        return mem0_layer.get_memories(
            user_id=arguments.get("user_id", "default"),
        )

    elif name == "update_memory":
        return mem0_layer.update_memory(
            memory_id=arguments["memory_id"],
            data=arguments["data"],
        )

    elif name == "delete_memory":
        return mem0_layer.delete_memory(
            memory_id=arguments["memory_id"],
        )

    elif name == "delete_all_memories":
        return mem0_layer.delete_all_memories(
            user_id=arguments.get("user_id", "default"),
        )

    else:
        return {"status": "error", "error": f"Unknown tool: {name}"}


# =============================================================================
# Main Entry Point
# =============================================================================


async def run_server():
    """Run the MCP server."""
    logger.info(f"Starting {settings.mcp_server_name} MCP server...")

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main():
    """Main entry point."""
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    finally:
        # Cleanup
        asyncio.run(graphiti_layer.close())
        logger.info("Server stopped")


if __name__ == "__main__":
    main()
