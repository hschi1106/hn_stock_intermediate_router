[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot '.venv\Scripts\python.exe'
$apiDll = 'C:\HNSP\XQTrade\HNS\exe\apiHNS.dll'

foreach ($path in @($python, $apiDll)) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Required file is missing: $path"
    }
}

$check = @'
import struct
import sys

import pythoncom
import win32com.client

if struct.calcsize("P") * 8 != 32:
    raise SystemExit("ERROR: .venv is not using 32-bit Python")

pythoncom.CoInitialize()
try:
    app = win32com.client.Dispatch("{CA21A016-FA04-41C5-AD06-536BF37D85AE}")
    print(f"Python: {sys.executable}")
    print("Python architecture: 32-bit")
    print("Hua Nan TradeApp COM: available")
    app = None
finally:
    pythoncom.CoFreeUnusedLibraries()
    pythoncom.CoUninitialize()
'@

$check | & $python -
if ($LASTEXITCODE -ne 0) {
    throw 'COM verification failed. See README.md troubleshooting.'
}

Write-Host 'Setup verification passed. No login or order was sent.'
