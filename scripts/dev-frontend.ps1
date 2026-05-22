param(
    [switch]$Build,
    [switch]$Preview,
    [int]$Port
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$frontendRoot = Join-Path $repoRoot "frontend"
$nodeDir = "C:\Program Files\nodejs"
$npmCmd = Join-Path $nodeDir "npm.cmd"

if (-not (Test-Path $npmCmd)) {
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if ($npm) {
        $npmCmd = $npm.Source
    }
}

if (-not (Test-Path $npmCmd)) {
    throw "npm.cmd not found. Install Node.js 18+ or add 'C:\\Program Files\\nodejs' to PATH."
}

if ($env:Path -notlike "*$nodeDir*") {
    $env:Path = "$nodeDir;$env:Path"
}

Push-Location $frontendRoot
try {
    $npmArgs = @()

    if ($Build) {
        $npmArgs += "run", "build"
    }
    elseif ($Preview) {
        $npmArgs += "run", "preview"
        if ($Port) {
            $npmArgs += "--", "--port", $Port.ToString()
        }
    }
    else {
        $npmArgs += "run", "dev"
        if ($Port) {
            $npmArgs += "--", "--port", $Port.ToString()
        }
    }

    & $npmCmd @npmArgs
}
finally {
    Pop-Location
}
