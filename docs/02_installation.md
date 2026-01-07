# 2. Installation & Setup Guide

This guide will walk you through setting up the Graphiti MCP Server from scratch.

## Prerequisites

Before starting, ensure you have the following installed:
1.  **Python 3.10+**: [Download](https://www.python.org/downloads/)
2.  **Docker Desktop**: [Download](https://www.docker.com/products/docker-desktop/) (Required for FalkorDB)
3.  **Git**: [Download](https://git-scm.com/downloads)

## Step 1: Batteries-Included Installation (Recommended)

Run the automated installer to set up dependencies, Docker, keys, and IDEs in one go:

```powershell
.\install.ps1
```

Follow the prompts to enter your API key. The script will:
- Check/Install Python dependencies
- Start FalkorDB via Docker
- Configure your `.env` file
- Configure VS Code / Cursor / Claude Desktop automatically

## Step 2: Manual Installation (Optional)

If you prefer to set up manually, follow the steps below.

### Clone the Repository

Clone the project to your local machine:

```powershell
git clone https://github.com/yourusername/graphiti-mcp.git
cd graphiti-mcp
```
*(Adjust the URL if you are using a local folder)*

### Start FalkorDB

The server uses FalkorDB as its graph database backend. We use Docker to run it.

1.  Open **Docker Desktop** and ensure it's running.
2.  Start the container:

```powershell
docker compose up -d
```

3.  Verify it's running:
```powershell
docker ps
```
You should see a container named `falkordb` listening on port `6379`.

## Step 3: Install Python Dependencies

It's recommended to use a virtual environment, but for MCP servers, installing globally or in the user scope is often easier for IDEs to find.

```powershell
pip install -e .
```
This installs the package in "editable" mode along with all required libraries (`graphiti-core`, `mem0ai`, `falkordb`, `google-genai`).

## Step 4: Configure Environment Variables

The server needs your Google Gemini API key to function.

1.  Copy the example configuration:
```powershell
copy .env.example .env
```

2.  Open `.env` in a text editor.
3.  Add your API Key:
```env
# Get a free key from https://ai.google.dev
GEMINI_API_KEY=AIzaSy...YourKeyHere
```

4.  (Optional) Adjust FalkorDB settings if you aren't using defaults:
```env
FALKORDB_HOST=localhost
FALKORDB_PORT=6379
```

## Step 5: Verification

To ensure everything is working, you can run the provided helper script:

```powershell
.\run_server.ps1
```

If successful, you will see `Starting graphiti-mcp MCP server...` and it will wait for input. Press `Ctrl+C` to stop it.

You can also run the test suite:
```powershell
python src/test_graphiti.py
```

---
[Next: Architecture Deep Dive](./03_architecture.md)
