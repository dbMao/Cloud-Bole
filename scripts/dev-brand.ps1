param(
    [switch]$Build,
    [switch]$Start,
    [int]$Port = 3000
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$brandRoot = Join-Path $repoRoot "brand-site"
$nodeDir = "C:\Program Files\nodejs"
$npmCmd = Join-Path $nodeDir "npm.cmd"

if (-not (Test-Path $npmCmd)) {
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if ($npm) {
        $npmCmd = $npm.Source
    }
}

if (-not (Test-Path $npmCmd)) {
    throw "npm.cmd not found. Install Node.js 18+ or add 'C:\Program Files\nodejs' to PATH."
}

if ($env:Path -notlike "*$nodeDir*") {
    $env:Path = "$nodeDir;$env:Path"
}

Push-Location $brandRoot
try {
    if ($Build) {
        & $npmCmd run build
    }
    elseif ($Start) {
        & $npmCmd run start -- --port $Port
    }
    else {
        & $npmCmd run dev -- --port $Port
    }
}
finally {
    Pop-Location
}
