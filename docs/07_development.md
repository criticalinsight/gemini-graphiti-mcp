# 7. Developer Guide

This guide is for developers who want to modify or extend the Graphiti MCP Server.

## Project Structure

```
Graphiti/
├── src/
│   ├── graphiti_mcp/
│   │   ├── config.py         # Pydantic settings
│   │   ├── graphiti_layer.py # Knowledge Graph logic
│   │   ├── mem0_layer.py     # Memory logic
│   │   └── server.py         # Main MCP entry point
│   ├── test_graphiti.py      # End-to-end test for KG
│   └── test_gemini.py        # End-to-end test for Mem0
├── docs/                     # You are here
├── pyproject.toml            # Dependencies
├── Dockerfile                # (Optional) for containerizing the app
└── run_server.ps1            # Helper script
```

## Running Tests

We have two main test scripts that verify end-to-end functionality.

### 1. Test Graphiti Layer
Verifies FalkorDB connection, episode creation, and graph search.
```powershell
python src/test_graphiti.py
```

### 2. Test Mem0 Layer
Verifies embedding generation, vector storage, and memory retrieval.
```powershell
python src/test_gemini.py
```

## Extending Functionality

### Adding a New Tool

1.  **Define the Logic**: Add a method to `GraphitiLayer` or `Mem0Layer` in their respective files.
2.  **Define the Tool**: Add a `Tool` definition to the `TOOLS` list in `server.py`.
    *   Give it a unique `name`.
    *   Define a JSON Schema for `inputSchema`.
3.  **Handle the Call**: Add an `elif name == "your_tool":` block in the `execute_tool` function in `server.py`.

### Switching LLMs

Currently, the stack is optimized for Gemini. To switch to OpenAI or Anthropic:
1.  **Graphiti**: Update `graphiti_layer.py` to import `OpenAIClient` or `AnthropicClient` from `graphiti_core`.
2.  **Mem0**: Update the config dictionary in `mem0_layer.py` to change the provider from `gemini` to `openai`.

## Release Process

1.  Bump version in `pyproject.toml`.
2.  Update `docs/`.
3.  Commit and push.

Thank you for using Graphiti MCP!
