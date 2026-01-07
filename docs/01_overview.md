# 1. Overview & Features

The **Graphiti MCP Server** is a next-generation memory system for AI agents, built on the **Model Context Protocol (MCP)**. It combines the strengths of temporal knowledge graphs and high-speed semantic memory to give your AI assistants a "second brain."

## Core Value Proposition

Traditional AI memory is often either too ephemeral (chat history) or too static (RAG). Graphiti MCP bridges this gap:

*   **Long-Term Knowledge**: Remembers facts, relationships, and entities forever.
*   **Temporal Awareness**: Understands *when* things happened (e.g., "What was my address in 2023?").
*   **Efficient Recall**: Uses token-optimized retrieval to save 90% of context window costs compared to raw history.
*   **High Performance**: Backed by **FalkorDB**, a Redis-based graph database that is up to **500x faster** than traditional graph stores like Neo4j.

## Key Features

### 1. Hybrid Memory Architecture
*   **Graphiti Layer (Long-term)**: Stores complex relationships (e.g., "Alice works at Corp X", "Corp X acquired Startup Y"). Best for reasoning, fact retrieval, and connecting dots.
*   **Mem0 Layer (Short-term/Episodic)**: Stores conversations and user preferences in a vector store. Best for "fuzzy" recall and recent context.

### 2. Pure Gemini Integration ♊
*   **Zero OpenAI Dependency**: The entire stack is optimized for Google's Gemini ecosystem.
*   **Free Tier Friendly**: Uses `gemini-embedding-001` and `gemini-2.0-flash` which have generous free tiers.
*   **Advanced Reranking**: Includes a cross-encoder reranking step powered by Gemini to ensure the most relevant results are returned.

### 3. FalkorDB Backend ⚡
*   **Speed**: Built on Redis, FalkorDB offers ultra-low latency graph traversals.
*   **Simplicity**: Runs as a single Docker container.
*   **Compatibility**: Uses the Cypher query language (familiar to Neo4j users) but executes it faster.

### 4. MCP Native
*   **Plug-and-Play**: Works instantly with **Claude Desktop**, **Cursor**, **VS Code**, and any other MCP-compliant client.
*   **Standardized Tools**: Exposes clear, typed tools like `add_episode` and `search_memories`.

## Use Cases

*   **Personal Assistants**: remember family members, important dates, and preferences.
*   **Coding Agents**: Remember architectural decisions, project structures, and code patterns.
*   **Research Assistants**: Connect distinct papers, authors, and concepts into a queryable graph.

---
[Next: Installation & Setup Guide](./02_installation.md)
