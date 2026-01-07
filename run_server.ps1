$ErrorActionPreference = "Stop"

Write-Host "🚀 Starting Graphiti MCP Server..." -ForegroundColor Cyan

# Check if FalkorDB container is running
$falkorStatus = docker ps --filter "name=falkordb" --format "{{.Status}}"
if (-not $falkorStatus) {
    Write-Host "📦 FalkorDB container not found or stopped. Starting..." -ForegroundColor Yellow
    try {
        docker compose up -d
        Start-Sleep -Seconds 2
    } catch {
        Write-Error "Failed to start FalkorDB. Ensure Docker Desktop is running."
    }
} else {
    Write-Host "✅ FalkorDB is running." -ForegroundColor Green
}

# Check for .env file
if (-not (Test-Path ".env")) {
    Write-Warning ".env file not found! Please creating one from .env.example"
    exit 1
}

# Install/Update dependencies if needed (optional check)
# Write-Host "📦 Verifying dependencies..." -ForegroundColor Cyan
# pip install -e . > $null

# Run Server
Write-Host "✨ Launching MCP Server..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop." -ForegroundColor Gray

$env:PYTHONPATH = "src"
python -m graphiti_mcp.server
