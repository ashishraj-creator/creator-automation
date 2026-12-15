$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

function New-Hex([int]$Length) {
  $Bytes = New-Object byte[] $Length
  $Rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  try { $Rng.GetBytes($Bytes) } finally { $Rng.Dispose() }
  return ([System.BitConverter]::ToString($Bytes) -replace "-", "").ToLowerInvariant()
}

if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw "Install Node.js 24 LTS: https://nodejs.org/en/download" }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw "npm is required with Node.js." }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Install Python 3.10+: https://www.python.org/downloads/" }

$Version = (& node -p "process.versions.node").Trim()
if (-not $Version.StartsWith("24.") -and -not $Version.StartsWith("22.22.") -and -not $Version.StartsWith("25.") -and -not $Version.StartsWith("26.")) {
  throw "Use Node.js 24 LTS or supported 22.22.2+/25/26."
}

$Data = Join-Path $env:APPDATA "CreatorAutomation\OmniRoute"
New-Item -ItemType Directory -Force -Path $Data | Out-Null
$EnvFile = Join-Path $Data ".env"
if (-not (Test-Path $EnvFile)) {
  @(
    "JWT_SECRET=$(New-Hex 48)",
    "API_KEY_SECRET=$(New-Hex 32)",
    "STORAGE_ENCRYPTION_KEY=$(New-Hex 32)",
    "REQUIRE_API_KEY=false",
    "HOST=127.0.0.1",
    "PORT=20128",
    "API_HOST=127.0.0.1",
    "API_PORT=20129"
  ) | Set-Content -Path $EnvFile -Encoding ASCII
}
$env:DATA_DIR = $Data
$env:HOST = "127.0.0.1"
$env:PORT = "20128"
$env:API_HOST = "127.0.0.1"
$env:API_PORT = "20129"
$env:OMNIROUTE_BASE_URL = "http://127.0.0.1:20128"
$env:OMNIROUTE_MEMORY_MB = "2048"
Get-Content $EnvFile | ForEach-Object {
  if ($_ -match "^([A-Z0-9_]+)=(.*)$") { Set-Item -Path ("Env:" + $Matches[1]) -Value $Matches[2] }
}

$Omni = Join-Path $Data "node_modules\.bin\omniroute.cmd"
if (-not (Test-Path $Omni)) {
  Write-Host "Installing OmniRoute locally..."
  & npm install --prefix $Data "omniroute@3.8.56"
  if ($LASTEXITCODE -ne 0) { throw "OmniRoute install failed." }
}

$GatewayReady = $false
try {
  Invoke-RestMethod "http://127.0.0.1:20128/healthz" -TimeoutSec 3 | Out-Null
  $GatewayReady = $true
} catch {}
if (-not $GatewayReady) {
  Write-Host "Starting local OmniRoute gateway..."
  $GatewayOut = Join-Path $Data "omniroute.log"
  $GatewayErr = Join-Path $Data "omniroute-error.log"
  $CmdLine = '/c "' + $Omni + '"'
  Start-Process -FilePath $env:ComSpec -ArgumentList $CmdLine -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $GatewayOut -RedirectStandardError $GatewayErr | Out-Null
  for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 3
    try {
      Invoke-RestMethod "http://127.0.0.1:20128/healthz" -TimeoutSec 3 | Out-Null
      $GatewayReady = $true
      break
    } catch {}
  }
}
if (-not $GatewayReady) { throw "OmniRoute did not start. Check $Data\omniroute-error.log" }

$ProviderJson = ""
try { $ProviderJson = (& $Omni providers list --json 2>$null | Out-String) } catch {}
$HasHorde = $false
if ($ProviderJson) {
  try {
    $Parsed = $ProviderJson | ConvertFrom-Json
    $HasHorde = [bool]($Parsed.providers | Where-Object { $_.provider -eq "aihorde" })
  } catch {}
}
if (-not $HasHorde) {
  Write-Host "Connecting the no-key AI Horde community provider..."
  & $Omni providers add aihorde --no-credential --yes --json
  if ($LASTEXITCODE -ne 0) { throw "AI Horde provider connection failed." }
}

& python -m pip install --user requests
if ($LASTEXITCODE -ne 0) { throw "Python requests installation failed." }

$AgentReady = $false
try { Invoke-RestMethod "http://127.0.0.1:8765/healthz" -TimeoutSec 2 | Out-Null; $AgentReady = $true } catch {}
if (-not $AgentReady) {
  $AgentOut = Join-Path $Data "content-agent.log"
  $AgentErr = Join-Path $Data "content-agent-error.log"
  $PythonExe = (Get-Command python).Source
  Start-Process -FilePath $PythonExe -ArgumentList @("-m", "automation.local_agent") -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $AgentOut -RedirectStandardError $AgentErr | Out-Null
  for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Seconds 1
    try {
      Invoke-RestMethod "http://127.0.0.1:8765/healthz" -TimeoutSec 2 | Out-Null
      $AgentReady = $true
      break
    } catch {}
  }
}
if (-not $AgentReady) { throw "Local AI dashboard did not start. Check $Data\content-agent-error.log" }

Start-Process "http://127.0.0.1:8765"
Write-Host "READY: http://127.0.0.1:8765"
Write-Host "Both services bind to 127.0.0.1 only. Keep the computer awake while generating."
Write-Host "AI Horde is community inference. Privacy, speed and capacity are not guaranteed."
