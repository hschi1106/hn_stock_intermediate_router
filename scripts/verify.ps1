[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot '.venv\Scripts\python.exe'
$apiDll = 'C:\HNSP\XQTrade\HNS\exe\apiHNS.dll'
$bridgeHost = Join-Path $repoRoot '.runtime\HuananPowerShellHost.exe'
$bridgeScript = Join-Path $repoRoot 'bridge\HuananBridgeHost.ps1'
$interopDll = Join-Path $repoRoot '.runtime\Interop.DJTRADEOBJLibHNS.dll'
$stockConfig = Join-Path $repoRoot '.runtime\ConfigAPI\Stock.xml'
$futureConfig = Join-Path $repoRoot '.runtime\ConfigAPI\Future.xml'
$quotaConfig = Join-Path $repoRoot '.runtime\Config\XTC\TW\HNS_StockQuota.xml'

foreach ($path in @($python, $apiDll, $bridgeHost, $bridgeScript, $interopDll, $stockConfig, $futureConfig, $quotaConfig)) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Required file is missing: $path"
    }
}

$check = @'
import struct
import sys
import os

from dotnet_bridge import PowerShellTradeApp

if struct.calcsize("P") * 8 != 32:
    raise SystemExit("ERROR: .venv is not using 32-bit Python")

root = os.getcwd()
bridge = PowerShellTradeApp(
    os.path.join(root, ".runtime", "HuananPowerShellHost.exe"),
    os.path.join(root, "bridge", "HuananBridgeHost.ps1"),
    os.path.join(root, ".runtime", "Interop.DJTRADEOBJLibHNS.dll"),
    startup=False,
)
try:
    print(f"Python: {sys.executable}")
    print("Python architecture: 32-bit")
    print("Hua Nan strongly typed COM bridge: available")
finally:
    bridge.Dispose()
'@

$check | & $python -
if ($LASTEXITCODE -ne 0) {
    throw 'COM verification failed. See README.md troubleshooting.'
}

Write-Host 'Setup verification passed. No login or order was sent.'
