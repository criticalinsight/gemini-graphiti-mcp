# 5. Client Integration Guide

This guide explains how to connect your Graphiti MCP server to various clients.

## VS Code & Cursor

Both VS Code (with the MCP extension) and Cursor support MCP natively.

1.  Open your project.
2.  Locate `settings.json` (or `.cursor/mcp.json` for Cursor specific settings).
3.  Add the server configuration:

```json
{
  "mcp.servers": {
    "graphiti": {
      "command": "python",
      "args": ["-m", "graphiti_mcp.server"],
      "cwd": "C:\\Users\\Lenovo\\Desktop\\Graphiti\\src",
      "env": {
        "PYTHONPATH": "src"
      }
    }
  }
}
```

*Note: Adjust the `cwd` path to match your actual installation path.*

## Claude Desktop

To use Graphiti with the Claude desktop app:

1.  Open your config file:
    *   **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
    *   **Mac**: `~/Library/Application Support/Claude/claude_desktop_config.json`

2.  Add the server:
```json
{
  "mcpServers": {
    "graphiti": {
      "command": "python",
      "args": ["-m", "graphiti_mcp.server"],
      "cwd": "C:\\Users\\Lenovo\\Desktop\\Graphiti\\src"
    }
  }
}
```

3.  Restart Claude Desktop. Look for the plug icon to confirm the connection.

## Troubleshooting Connections

If tools don't appear:
1.  **Check Paths**: Ensure the `cwd` is correct.
2.  **Check Python**: Ensure the `python` command is in your PATH, or provide the full path to the executable (e.g., `C:\\Python310\\python.exe`).
3.  **Check Logs**: MCP clients usually act silently on failure. Try running the server manually in a terminal to see if it starts without errors.

---
[Next: Operations & Maintenance](./06_operations.md)
