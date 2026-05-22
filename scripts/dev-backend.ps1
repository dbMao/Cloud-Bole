param(
    [string]$BindHost = "0.0.0.0",
    [int]$Port = 8011,
    [switch]$NoReload
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot "backend\.venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Backend virtualenv not found at '$python'. Create it with: python -m venv backend/.venv"
}

$activeListeners = [System.Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
if ($activeListeners | Where-Object { $_.Port -eq $Port }) {
    throw "Port $Port is already in use. Stop the process that is listening on that port, or rerun with a different port like: powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\dev-backend.ps1 -Port 8011"
}

Push-Location $repoRoot
try {
    $args = @(
        "-m",
        "uvicorn",
        "backend.main:app",
        "--host",
        $BindHost,
        "--port",
        $Port
    )

    if (-not $NoReload) {
        $args += @(
            "--reload",
            "--reload-dir",
            (Join-Path $repoRoot "backend"),
            "--reload-dir",
            (Join-Path $repoRoot "scripts")
        )
    }

    & $python @args
}
finally {
    Pop-Location
}
