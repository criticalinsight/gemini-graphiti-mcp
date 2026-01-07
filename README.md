# Graphiti MCP Server

A Model Context Protocol (MCP) server combining **Graphiti** (knowledge graph) with **Mem0** (token-efficient memory) for AI agents.

## Features

- 🧠 **Knowledge Graph** - Store facts, entities, and relationships via Graphiti
- 💾 **Token-Efficient Memory** - 90% token savings via Mem0 selective extraction
- ⚡ **FalkorDB Backend** - 496x faster than Neo4j at P99 latency
- 🎯 **Gemini Integration** - Native Google Gemini embeddings and LLM
- 🔌 **MCP Protocol** - Works with Claude, Cursor, VS Code, and any MCP client

## Quick Start

### 1. Batteries-Included Installation (Recommended)

Run the automated installer to set up dependencies, Docker, keys, and IDEs in one go:

```powershell
.\install.ps1
```

Follow the prompts to enter your API key. The script will:
- Check/Install Python dependencies
- Start FalkorDB via Docker
- Configure your `.env` file
- Configure VS Code / Cursor / Claude Desktop automatically

### 2. Manual Installation

If you prefer to set up manually:

**Start FalkorDB:**
```powershell
docker compose up -d
```

**Install Dependencies:**
```powershell
pip install -e .
```

**Configure Environment:**
```powershell
copy .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

**Run Server:**
```powershell
python -m graphiti_mcp.server
```

## MCP Tools

### Knowledge Graph (Graphiti)

| Tool | Description |
|------|-------------|
| `add_episode` | Add content to knowledge graph |
| `search_facts` | Search for facts and relationships |
| `get_entities` | List entity nodes |
| `get_relationships` | Get relationships for an entity |

### Memory (Mem0)

| Tool | Description |
|------|-------------|
| `add_memory` | Store conversation memories |
| `search_memories` | Search for relevant memories |
| `get_memories` | Get all memories for a user |
| `update_memory` | Update an existing memory |
| `delete_memory` | Delete a specific memory |
| `delete_all_memories` | Delete all user memories |

## IDE Integration

### VS Code / Cursor

Add to your MCP settings (`settings.json`):

```json
{
  "mcp.servers": {
    "graphiti": {
      "command": "python",
      "args": ["-m", "graphiti_mcp.server"],
      "cwd": "C:\\Users\\Lenovo\\Desktop\\Graphiti"
    }
  }
}
```

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "graphiti": {
      "command": "python",
      "args": ["-m", "graphiti_mcp.server"],
      "cwd": "C:\\Users\\Lenovo\\Desktop\\Graphiti"
    }
  }
}
```

## Architecture

```
┌─────────────────────────────────────────┐
│           MCP Server (Python)           │
├───────────────────┬─────────────────────┤
│   Mem0 Layer      │   Graphiti Layer    │
│   (Short-term)    │   (Knowledge Graph) │
├───────────────────┴─────────────────────┤
│      FalkorDB (Docker, port 6379)       │
├─────────────────────────────────────────┤
│         Gemini API (Free Tier)          │
└─────────────────────────────────────────┘
```

## Token Usage Comparison

One of the primary benefits of this server is the massive reduction in context window usage. Instead of stuffing every past conversation into the prompt, the server retrieves only what is relevant.

| Scenario | Raw Context | Graphiti/Mem0 Comparison | Savings |
|----------|:------------:|:---------:|:-------:|
| **10-turn conversation** | ~15K tokens | ~1.5K tokens | **90%** |
| **50-turn session** | ~75K tokens | ~7K tokens | **91%** |
| **Cross-session recall** | Full history (Unfeasible) | Smart retrieval | **99%+** |

## Workflow Improvements

This server implements a "Dual-Memory" architecture that mimics human cognition:

### 1. Short-Term Context (Mem0)
**"The Working Memory"**
*   **Workflow**: As you chat, the agent stores summaries and user preferences (e.g., "Don't use TypeScript", "Prefer brevity").
*   **Improvement**: You never have to repeat your instructions. The agent "just knows" your style immediately in a new session.
*   **Search Style**: Fuzzy vector search (Approximate Nearest Neighbor).

### 2. Long-Term Knowledge (Graphiti)
**"The Hippocampus"**
*   **Workflow**: When you explain complex logic (e.g., "The authentication flow uses JWT with a 15m expiry"), the agent extracts this as a fact graph.
*   **Improvement**: Months later, you can ask "How does auth work?" and it retrieves the exact structural relationship, unmodified by hallucination.
*   **Search Style**: Hybrid Search (Vector + Graph Traversal).

## License

MIT
