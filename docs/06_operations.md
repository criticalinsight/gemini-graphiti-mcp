# 6. Operations & Maintenance

Owning your memory means managing your data. This guide covers how to keep your Graphiti server healthy.

## Backups

Your Knowledge Graph is stored in FalkorDB (which persists to disk), and your memories are stored in `src/.mem0_data` (ChromaDB).

### Backing up FalkorDB

FalkorDB saves data to `/data` inside the container. If you used the provided `docker-compose.yml`, this volume is anonymous by default. To make it persistent and backup-able:

1.  Stop the container:
    ```powershell
    docker compose down
    ```

2.  Edit `docker-compose.yml` to map a local folder:
    ```yaml
    volumes:
      - ./falkordb_data:/data
    ```

3.  Restart:
    ```powershell
    docker compose up -d
    ```

Now, simply backing up the `falkordb_data` folder on your host machine will backup your entire graph.

### Backing up Mem0

Mem0 stores its data in the `src/.mem0_data` directory (SQLite + Chroma files).
**Action**: Periodically zip/copy this folder to a safe location.

## Updates

To update the server:

1.  **Pull latest code**:
    ```powershell
    git pull
    ```

2.  **Update dependencies**:
    ```powershell
    pip install -e .
    ```

3.  **Update FalkorDB**:
    ```powershell
    docker pull falkordb/falkordb:latest
    docker compose up -d
    ```

## Logging

The server logs to `stderr` (standard error), which MCP clients capture.

*   **Config**: Change `MCP_LOG_LEVEL` in `.env` (INFO, DEBUG, ERROR).
*   **Viewing Logs**:
    *   **In Terminal**: Logs appear directly in the output.
    *   **In Clients**: Check the "Output" or "Logs" tab of your MCP client extensions.

---
[Next: Developer Guide](./07_development.md)
