[CmdletBinding()]
param(
    [string]$InstallRoot = (Join-Path $env:LOCALAPPDATA "Conteo\Saraguro"),
    [int]$Port = 8765
)

$ErrorActionPreference = "Stop"
$Canton = "saraguro"
$Project = "conteo-saraguro"
$SourceRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\.."))

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker Desktop is required. Install and start Docker Desktop, then run this installer again."
}
& docker info *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Docker Desktop is installed but not running. Start it, then run this installer again."
}
& docker compose version *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Docker Compose is required through Docker Desktop."
}

New-Item -ItemType Directory -Force -Path $InstallRoot | Out-Null
Get-ChildItem -Force $InstallRoot | Remove-Item -Recurse -Force
Get-ChildItem -Force $SourceRoot | Where-Object { $_.Name -notin ".git", ".env" } | Copy-Item -Destination $InstallRoot -Recurse -Force

$EnvironmentFile = Join-Path $InstallRoot ".env"
$PasswordBytes = New-Object byte[] 24
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($PasswordBytes)
$DatabasePassword = [Convert]::ToHexString($PasswordBytes).ToLowerInvariant()
$SessionBytes = New-Object byte[] 32
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($SessionBytes)
$SessionSecret = [Convert]::ToHexString($SessionBytes).ToLowerInvariant()
$AdminBytes = New-Object byte[] 24
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($AdminBytes)
$AdminPassword = [Convert]::ToHexString($AdminBytes).ToLowerInvariant()
$AdminUsername = "admin-local"
@("CONTEO_DB_PASSWORD=$DatabasePassword", "CONTEO_PORT=$Port", "CONTEO_SESSION_SECRET=$SessionSecret", "CONTEO_BOOTSTRAP_ADMIN_USERNAME=$AdminUsername", "CONTEO_BOOTSTRAP_ADMIN_PASSWORD=$AdminPassword") | Set-Content -Path $EnvironmentFile -Encoding ascii
Write-Host "Initial local administrator: $AdminUsername" -ForegroundColor Yellow
Write-Host "Initial local administrator password (store it securely): $AdminPassword" -ForegroundColor Yellow

Push-Location $InstallRoot
try {
    & docker compose -p $Project up --build --wait
    if ($LASTEXITCODE -ne 0) { throw "The local Conteo stack did not become healthy." }
}
finally {
    Pop-Location
}

$Url = "http://127.0.0.1:$Port"
Start-Process $Url
Write-Host "Conteo Saraguro is running at $Url. Stop it with: docker compose -p $Project stop" -ForegroundColor Green
