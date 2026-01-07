# 3. Architecture Deep Dive

This document explains the internal design of the Graphiti MCP Server and how its components interact.

## High-Level Architecture

The server follows a layered architecture pattern:

```mermaid
graph TD
    Client[MCP Client (Claude/Cursor)] <--> Server[MCP Server (Python)]
    Server --> Graphiti[Graphiti Layer]
    Server --> Mem0[Mem0 Layer]
    
    subgraph "Storage & AI"
        Graphiti --> FalkorDB[(FalkorDB)]
        Graphiti --> Gemini[Gemini API]
        Mem0 --> LocalDB[(Chroma/Local)]
        Mem0 --> Gemini
    end
```

## Comparisons

### Why FalkorDB vs Neo4j?

We switched from Neo4j to FalkorDB for several reasons:

| Feature | FalkorDB | Neo4j |
|---------|----------|-------|
| **Core Tech** | Redis Module | Java (JVM) |
| **Protocol** | Redis (Simple) | Bolt (Complex) |
| **Startup Time** | < 1 second | 30-60 seconds |
| **Latency** | ~0.5ms | ~20ms |
| **Vector Search** | Native (RediSearch) | Plugin Required |

FalkorDB's low latency is critical for real-time agent interactions where every millisecond counts.

### Why Gemini?

The **Google Gemini** ecosystem provides a comprehensive free tier that includes:
1.  **LLM**: `gemini-2.0-flash` (Fast, large context window)
2.  **Embeddings**: `text-embedding-004` (High dimensional, multilingual)
3.  **Reranking**: Semantic ranking for search results.

By standardizing on Gemini, we remove the complexity of managing multiple API keys (e.g., OpenAI + Pinecone + Cohere).

## Data Flow

### 1. Adding a Memory (Mem0)
1.  User sends `add_memory(messages=[...])`.
2.  **Mem0 Layer** embeds the messages using `text-embedding-004`.
3.  Embeddings are stored in a local **Chroma** vector store (`./.mem0_data`).
4.  Metadata (user_id, timestamp) is indexed.

### 2. Adding Knowledge (Graphiti)
1.  User sends `add_episode(content="...")`.
2.  **Graphiti Layer** sends content to Gemini LLM to extract **Nodes** (Entities) and **Edges** (Relationships).
3.  Entities are embedded.
4.  Data is written to **FalkorDB** using Cypher queries.
5.  Temporal tags are added to edges (ValidAt, InvalidAt) to track knowledge changes over time.

### 3. Searching
*   **Mem0 Search**: Pure vector similarity search. Fast, finds relevant past conversations.
*   **Graphiti Search**: Hybrid search.
    1.  Vector search finding relevant nodes.
    2.  Graph traversal (2-3 hops) to find connected context.
    3.  **Reranking**: Candidate facts are reranked by a cross-encoder to ensure relevance.

---
[Next: MCP Tools Reference](./04_tools_reference.md)
