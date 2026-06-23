# Creates .env files from the example templates and optionally seeds the admin operator.
# Run from the repo root: .\scripts\setup-env.ps1
# Seed admin after docker is up: .\scripts\setup-env.ps1 -SeedAdmin

param(
    [switch]$SeedAdmin,
    [string]$AdminEmail    = "admin@saasplug.com",
    [string]$AdminPassword = "Admin1234!Admin",
    [string]$AdminName     = "Admin"
)

$root = Split-Path $PSScriptRoot -Parent

function Copy-EnvFile($src, $dst, $label) {
    if (Test-Path $dst) {
        Write-Host "[skip] $label already exists at $dst"
    } else {
        Copy-Item $src $dst
        Write-Host "[ok]   Created $dst from $src"
    }
}

function Read-EnvVar($envFile, $key) {
    $line = Get-Content $envFile | Where-Object { $_ -match "^$key=" } | Select-Object -First 1
    if ($line) { return $line.Split("=", 2)[1].Trim() }
    return $null
}

Copy-EnvFile "$root\env.example"           "$root\.env"           "Root .env"
Copy-EnvFile "$root\frontend\.env.example" "$root\frontend\.env"  "Frontend .env"

Write-Host ""
Write-Host "Done. Edit the files above and replace every 'change-me-*' value before starting Docker Compose."

if (-not $SeedAdmin) { return }

Write-Host ""
Write-Host "Seeding admin operator..."

$envFile = "$root\.env"
$port   = Read-EnvVar $envFile "ACCOUNTS_HOST_PORT"
$secret = Read-EnvVar $envFile "ACCOUNTS_OPERATOR_SIGNUP_SECRET"

if (-not $port)   { $port = "5522" }
if (-not $secret) { Write-Host "[error] ACCOUNTS_OPERATOR_SIGNUP_SECRET not found in .env"; exit 1 }

$url  = "http://localhost:$port/operators/signup"
$body = @{ email = $AdminEmail; password = $AdminPassword; full_name = $AdminName; signup_secret = $secret } | ConvertTo-Json

Write-Host "  Waiting for accounts service on port $port..."
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $r = Invoke-WebRequest "http://localhost:$port/health" -UseBasicParsing -ErrorAction Stop
        if ($r.StatusCode -eq 200) { $ready = $true; break }
    } catch {}
    Start-Sleep -Seconds 2
}

if (-not $ready) {
    Write-Host "[error] Accounts service did not become ready. Is Docker running?"
    exit 1
}

try {
    $resp = Invoke-RestMethod -Uri $url -Method POST -Body $body -ContentType "application/json" -ErrorAction Stop
    Write-Host "[ok]   Admin operator created: $AdminEmail"
} catch {
    $status = $_.Exception.Response.StatusCode.value__
    if ($status -eq 409) {
        Write-Host "[skip] Admin operator already exists: $AdminEmail"
    } else {
        Write-Host "[error] Failed to create admin: $_"
        exit 1
    }
}
