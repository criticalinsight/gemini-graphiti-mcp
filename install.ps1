$ErrorActionPreference = "Stop"

function Write-Step { param([string]$msg) Write-Host "`n🔹 $msg" -ForegroundColor Cyan }
function Write-Success { param([string]$msg) Write-Host "✅ $msg" -ForegroundColor Green }
function Write-Warn { param([string]$msg) Write-Host "⚠️ $msg" -ForegroundColor Yellow }

Write-Host "
===========================================
🚀 Graphiti MCP Server - Auto Installer
===========================================
" -ForegroundColor Magenta

# -----------------------------------------------------------------------------
# 1. System Checks
# -----------------------------------------------------------------------------
Write-Step "Checking System Prerequisites..."

# Check Python
try {
    $pyVersion = python --version 2>&1
    Write-Host "Found: $pyVersion" -ForegroundColor Gray
}
catch {
    Write-Error "Python is not installed or not in PATH. Please install Python 3.10+."
}

# Check Docker
try {
    $dockerInfo = docker info 2>&1 | Out-Null
    Write-Success "Docker is running."
}
catch {
    Write-Warn "Docker is NOT running or not installed."
    
    # Check for winget
    try {
        $winget = Get-Command winget -ErrorAction Stop
        Write-Host "Auto-installing Docker Desktop via Winget..." -ForegroundColor Cyan
        
        # Install Docker
        winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
        
        Write-Warn "Docker Desktop has been installed."
        Write-Warn "⚠️ YOU MUST RESTART YOUR COMPUTER (or log off/on) to complete Docker setup!"
        Write-Warn "After restart, launch Docker Desktop and run this script again."
        exit 0
    }
    catch {
        Write-Error "Winget not found. Please manually install Docker Desktop: https://www.docker.com/products/docker-desktop/"
    }
}

# -----------------------------------------------------------------------------
# 2. Dependencies
# -----------------------------------------------------------------------------
Write-Step "Installing Python Dependencies..."
try {
    # Install in editable mode
    $pipOutput = pip install -e . 2>&1
    Write-Success "Dependencies installed successfully."
}
catch {
    Write-Error "Failed to install dependencies: $_"
}

# -----------------------------------------------------------------------------
# 3. Environment Setup
# -----------------------------------------------------------------------------
Write-Step "Configuring Environment..."

if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "Created .env from template." -ForegroundColor Gray
    }
    else {
        New-Item -ItemType File ".env" | Out-Null
    }
}

# Read .env content
$envContent = Get-Content ".env" -Raw
if ($envContent -notmatch "GEMINI_API_KEY=AI") {
    Write-Warn "Gemini API Key is missing or default."
    Write-Host "`n🔑 You need a Gemini API Key to proceed." -ForegroundColor Cyan
    Write-Host "👉 Get one for free here: https://ai.google.dev/" -ForegroundColor Cyan
    
    $apiKey = Read-Host "`n👉 Enter your Google Gemini API Key"
    
    if (-not [string]::IsNullOrWhiteSpace($apiKey)) {
        if ($envContent -match "GEMINI_API_KEY=") {
            $envContent = $envContent -replace "GEMINI_API_KEY=.*", "GEMINI_API_KEY=$apiKey"
        }
        else {
            $envContent += "`nGEMINI_API_KEY=$apiKey"
        }
        Set-Content ".env" $envContent
        Write-Success "API Key saved to .env"
    }
    else {
        Write-Warn "Skipping API Key setup. Server may fail to start."
    }
}
else {
    Write-Success "API Key configuration found."
}

# -----------------------------------------------------------------------------
# 4. Start Backend
# -----------------------------------------------------------------------------
Write-Step "Installing/Starting FalkorDB Backend..."
try {
    # Ensure Docker is responsive
    docker info > $null
    
    # Check if container already running
    $running = docker ps --filter "name=graphiti-falkordb" --format "{{.Status}}"
    if (-not $running) {
        Write-Host "Container not running. Starting..." -ForegroundColor Gray
        
        # Try docker compose first
        if (Test-Path "docker-compose.yml") {
            docker compose pull
            docker compose up -d
        }
        else {
            Write-Warn "docker-compose.yml not found. Falling back to docker run..."
            docker run -d --name graphiti-falkordb -p 6379:6379 -p 3000:3000 -v falkordb_data:/data falkordb/falkordb:latest
        }
        Write-Success "FalkorDB started."
    }
    else {
        Write-Success "FalkorDB is already running."
    }
}
catch {
    Write-Error "Failed to start Docker containers: $_"
}

# -----------------------------------------------------------------------------
# 5. IDE Configuration
# -----------------------------------------------------------------------------
Write-Step "Configuring IDEs..."

$currentDir = (Get-Location).Path
$srcDir = Join-Path $currentDir "src"
$configEntry = @{
    "command" = "python"
    "args"    = @("-m", "graphiti_mcp.server")
    "cwd"     = $srcDir
    "env"     = @{ "PYTHONPATH" = "src" }
}

function Update-JsonConfig {
    param($path, $keyPath, $newConfig, $appName)
    
    if (Test-Path $path) {
        Write-Host "Found $appName config at: $path" -ForegroundColor Gray
        try {
            $json = Get-Content $path -Raw | ConvertFrom-Json
            
            # Navigate/Create structure
            if (-not $json.PSObject.Properties[$keyPath]) {
                $json | Add-Member -MemberType NoteProperty -Name $keyPath -Value @{}
            }
            
            # Add Graphiti config
            $json.$keyPath | Add-Member -MemberType NoteProperty -Name "graphiti" -Value $newConfig -Force
            
            # Write back
            $json | ConvertTo-Json -Depth 10 | Set-Content $path
            Write-Success "Configured $appName."
        }
        catch {
            Write-Warn "Failed to update $appName config: $_"
        }
    }
    else {
        Write-Host "❌ $appName not found (skipping)." -ForegroundColor DarkGray
    }
}

# VS Code
$vscodePath = "$env:APPDATA\Code\User\settings.json"
Update-JsonConfig -path $vscodePath -keyPath "mcp.servers" -newConfig $configEntry -appName "VS Code"

# Cursor
$cursorPath = "$env:APPDATA\Cursor\User\settings.json"
Update-JsonConfig -path $cursorPath -keyPath "mcp.servers" -newConfig $configEntry -appName "Cursor"

# Claude Desktop
$claudePath = "$env:APPDATA\Claude\claude_desktop_config.json"
# Claude uses a lighter config structure usually, but we'll try to match standard format
# Note: Claude Desktop config format is slightly different usually: { "mcpServers": { ... } }
$claudeConfigEntry = @{
    "command" = "python"
    "args"    = @("-m", "graphiti_mcp.server")
    "cwd"     = $srcDir
}
if (Test-Path $claudePath) {
    Write-Host "Found Claude Desktop config at: $claudePath" -ForegroundColor Gray
    try {
        $json = Get-Content $claudePath -Raw | ConvertFrom-Json
        if (-not $json.PSObject.Properties["mcpServers"]) {
            $json | Add-Member -MemberType NoteProperty -Name "mcpServers" -Value @{}
        }
        $json.mcpServers | Add-Member -MemberType NoteProperty -Name "graphiti" -Value $claudeConfigEntry -Force
        $json | ConvertTo-Json -Depth 10 | Set-Content $claudePath
        Write-Success "Configured Claude Desktop."
    }
    catch {
        Write-Warn "Failed to update Claude config: $_"
    }
}
else {
    Write-Host "❌ Claude Desktop not found (skipping)." -ForegroundColor DarkGray
}


# -----------------------------------------------------------------------------
# Done
# -----------------------------------------------------------------------------
Write-Host "
===========================================
✅ Installation Complete!
===========================================
" -ForegroundColor Green

Write-Host "Quick Test:"
Write-Host "  python src/test_graphiti.py" -ForegroundColor Cyan
Write-Host "  python src/test_gemini.py" -ForegroundColor Cyan
Write-Host "`nRunning test_graphiti.py now..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
python src/test_graphiti.py
