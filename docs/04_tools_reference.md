# 4. MCP Tools Reference

The server exposes **10 tools** organized into two categories.

## Knowledge Graph Tools (Graphiti)

These tools interact with the long-term knowledge graph stored in **FalkorDB**.

### `add_episode`
Adds new knowledge to the graph. The text is analyzed, and entities/relationships are extracted automatically.
*   **Arguments**:
    *   `content` (string, required): The text to process (e.g., "Alice started working at Google in 2022").
    *   `source` (string, optional): Origin of the data (default: "user").
    *   `group_id` (string, optional): Use this to partition graphs (e.g., by project or user).

### `search_facts`
Retrieves facts based on semantic meaning or keywords.
*   **Arguments**:
    *   `query` (string, required): What you are looking for (e.g., "Where does Alice work?").
    *   `limit` (integer, optional): Max results (default: 10).

### `get_entities`
Lists known entities in the graph. Useful for exploration.
*   **Arguments**:
    *   `limit` (integer, optional): Max results (default: 50).
    *   `group_id` (string, optional): Filter by partition.

### `get_relationships`
Finds network connections for a specific entity.
*   **Arguments**:
    *   `entity_name` (string, required): The exact name of the entity (e.g., "Alice").

---

## Memory Tools (Mem0)

These tools interact with short-term, token-efficient memory using **Chroma**.

### `add_memory`
Stores a conversation turn or specific memory.
*   **Arguments**:
    *   `messages` (array, required): List of message objects `[{role: "user", content: "..."}]`.
    *   `user_id` (string, optional): ID to scope memory to (default: "default").

### `search_memories`
Finds relevant past conversations.
*   **Arguments**:
    *   `query` (string, required): Search text.
    *   `user_id` (string, optional): Scope to user.
    *   `limit` (integer, optional): Max results.

### `get_memories`
Retrieves all stored memories for a user.
*   **Arguments**:
    *   `user_id` (string, optional).

### `update_memory`
Modifies a specific memory entry.
*   **Arguments**:
    *   `memory_id` (string, required): UUID of the memory.
    *   `data` (string, required): New content.

### `delete_memory`
Removes a single memory.
*   **Arguments**:
    *   `memory_id` (string, required).

### `delete_all_memories`
**Danger Zone**. Wipes all memories for a user.
*   **Arguments**:
    *   `user_id` (string, optional).

---
[Next: Integration Guide](./05_integration.md)
