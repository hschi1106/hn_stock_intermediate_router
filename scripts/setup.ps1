[CmdletBinding()]
param(
    [switch]$SkipEzhifaInstaller,
    [switch]$SkipPythonInstaller
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$vendorRoot = Join-Path $repoRoot 'vendor'
$ezhifaInstallerUrl = 'https://www.entrust.com.tw/upload/entrust/software/%E6%96%B0%E8%8F%AF%E5%8D%97e%E6%8C%87%E7%99%BC_10.20%E7%89%88_hnssetup.exe'
$ezhifaInstaller = Join-Path ([IO.Path]::GetTempPath()) 'huanan-ezhifa-10.20-hnssetup.exe'
$pythonInstaller = Join-Path $vendorRoot 'python-3.10.11-x86.exe'
$requirements = Join-Path $repoRoot 'requirements.txt'
$runtimeDirectory = Join-Path $repoRoot '.runtime'
$bridgeScript = Join-Path $repoRoot 'bridge\HuananBridgeHost.ps1'
$apiDirectory = 'C:\HNSP\XQTrade\HNS\exe'
$apiDll = Join-Path $apiDirectory 'apiHNS.dll'

function Test-Administrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Find-X86Python {
    $venvPython = Join-Path $repoRoot '.venv\Scripts\python.exe'
    if (Test-Path -LiteralPath $venvPython) {
        $bits = & $venvPython -c "import struct; print(struct.calcsize('P') * 8)"
        if ($LASTEXITCODE -eq 0 -and $bits -eq '32') {
            return $venvPython
        }
    }

    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        $previousErrorAction = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Continue'
            $candidate = & $launcher.Source -3.10-32 -c "import sys; print(sys.executable)" 2>$null
            $launcherExitCode = $LASTEXITCODE
        } finally {
            $ErrorActionPreference = $previousErrorAction
        }
        if ($launcherExitCode -eq 0 -and $candidate -and (Test-Path -LiteralPath $candidate)) {
            return $candidate.Trim()
        }
    }

    $knownPaths = @(
        (Join-Path $env:LocalAppData 'Programs\Python\Python310-32\python.exe'),
        'C:\Program Files (x86)\Python310-32\python.exe',
        'C:\Program Files (x86)\Python310\python.exe'
    )
    foreach ($candidate in $knownPaths) {
        if (Test-Path -LiteralPath $candidate) {
            $bits = & $candidate -c "import struct; print(struct.calcsize('P') * 8)"
            if ($LASTEXITCODE -eq 0 -and $bits -eq '32') {
                return $candidate
            }
        }
    }

    return $null
}

if (-not (Test-Administrator)) {
    throw 'Run PowerShell as Administrator, then execute this script again.'
}

if (-not (Test-Path -LiteralPath $apiDll)) {
    if ($SkipEzhifaInstaller) {
        throw "apiHNS.dll was not found at $apiDll and -SkipEzhifaInstaller was used."
    }
    Write-Host '[1/7] Downloading the official Hua Nan eZhifa installer...'
    Invoke-WebRequest -Uri $ezhifaInstallerUrl -OutFile $ezhifaInstaller

    $signature = Get-AuthenticodeSignature -LiteralPath $ezhifaInstaller
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'SYSJUST CO\., LTD\.') {
        [IO.File]::Delete($ezhifaInstaller)
        throw 'The downloaded eZhifa installer did not have the expected valid SYSJUST signature.'
    }

    Write-Host '[1/7] Starting the verified Hua Nan eZhifa installer...'
    Write-Host 'Keep the default C:\HNSP installation directory. Complete the installer UI.'
    try {
        $process = Start-Process -FilePath $ezhifaInstaller -Wait -PassThru
    } finally {
        [IO.File]::Delete($ezhifaInstaller)
    }
    if ($process.ExitCode -ne 0) {
        throw "The eZhifa installer exited with code $($process.ExitCode)."
    }
}

if (-not (Test-Path -LiteralPath $apiDll)) {
    throw "Installation finished, but apiHNS.dll was not found at $apiDll. Reinstall eZhifa to C:\HNSP."
}

Write-Host '[2/7] Preparing eZhifa API dependencies...'
foreach ($name in @('DaJSON.dll', 'DALog.dll', 'Gzip2.dll')) {
    $source = Join-Path 'C:\HNSP' $name
    $target = Join-Path $apiDirectory $name
    if (Test-Path -LiteralPath $source) {
        $copyRequired = -not (Test-Path -LiteralPath $target)
        if (-not $copyRequired) {
            $copyRequired = (Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $target).Hash
        }
        if ($copyRequired) {
            Copy-Item -LiteralPath $source -Destination $target -Force
        }
    } elseif (-not (Test-Path -LiteralPath $target)) {
        throw "Required eZhifa dependency was not found: $source"
    }
}

$secuComp = Get-ChildItem -LiteralPath $apiDirectory -Filter 'SecuComp.dll' -File -Recurse -ErrorAction SilentlyContinue |
    Select-Object -First 1
if ($secuComp) {
    Copy-Item -LiteralPath $secuComp.FullName -Destination (Join-Path $repoRoot 'SecuComp.dll') -Force
} else {
    Write-Host '[2/7] Current eZhifa uses CADLL\SecuCompHNS.dll; skipping the legacy SecuComp.dll copy.'
}

Write-Host '[3/7] Registering the 32-bit apiHNS COM server...'
$regsvr32 = Join-Path $env:windir 'SysWOW64\regsvr32.exe'
if (-not (Test-Path -LiteralPath $regsvr32)) {
    throw "32-bit regsvr32 was not found: $regsvr32"
}
$register = Start-Process -FilePath $regsvr32 -ArgumentList @('/s', $apiDll) -Wait -PassThru
if ($register.ExitCode -ne 0) {
    throw "apiHNS.dll registration failed with code $($register.ExitCode)."
}

$python = Find-X86Python
if (-not $python) {
    if ($SkipPythonInstaller) {
        throw 'Python 3.10 x86 was not found and -SkipPythonInstaller was used.'
    }
    if (-not (Test-Path -LiteralPath $pythonInstaller)) {
        throw "Missing bundled installer: $pythonInstaller"
    }

    Write-Host '[4/7] Installing Python 3.10.11 x86...'
    $arguments = @(
        '/passive',
        'InstallAllUsers=0',
        'Include_launcher=1',
        'InstallLauncherAllUsers=0',
        'PrependPath=0',
        'Include_test=0'
    )
    $process = Start-Process -FilePath $pythonInstaller -ArgumentList $arguments -Wait -PassThru
    if ($process.ExitCode -ne 0) {
        throw "The Python installer exited with code $($process.ExitCode)."
    }
    $python = Find-X86Python
}

if (-not $python) {
    throw 'Python 3.10 x86 is still unavailable after installation.'
}

$pythonBits = & $python -c "import struct; print(struct.calcsize('P') * 8)"
if ($LASTEXITCODE -ne 0 -or $pythonBits -ne '32') {
    throw "The selected interpreter is not 32-bit: $python"
}

Write-Host "[5/7] Creating the x86 virtual environment with $python ..."
$venvDirectory = Join-Path $repoRoot '.venv'
$venvPython = Join-Path $venvDirectory 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython)) {
    & $python -m venv $venvDirectory
    if ($LASTEXITCODE -ne 0) {
        throw 'Failed to create .venv.'
    }
}

& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    throw 'Failed to upgrade pip.'
}
& $venvPython -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) {
    throw 'Failed to install Python dependencies.'
}

Write-Host '[6/7] Preparing the strongly typed Hua Nan COM bridge...'
$interop = Get-ChildItem -LiteralPath $vendorRoot -Filter 'Interop.DJTRADEOBJLibHNS.dll' -File -Recurse |
    Where-Object {
        $_.FullName -match '[\\/]bin[\\/]x86[\\/]Debug[\\/]' -and
        (Test-Path -LiteralPath (Join-Path $_.Directory.FullName 'ConfigAPI')) -and
        (Test-Path -LiteralPath (Join-Path $_.Directory.FullName 'Config'))
    } |
    Select-Object -First 1
if (-not $interop) {
    throw 'The official x86 Interop.DJTRADEOBJLibHNS.dll was not found under vendor.'
}
if (-not (Test-Path -LiteralPath $bridgeScript)) {
    throw "The COM bridge script is missing: $bridgeScript"
}
New-Item -ItemType Directory -Path $runtimeDirectory -Force | Out-Null
$runtimeInterop = Join-Path $runtimeDirectory 'Interop.DJTRADEOBJLibHNS.dll'
Copy-Item -LiteralPath $interop.FullName -Destination $runtimeInterop -Force
$sampleBin = $interop.Directory.FullName
foreach ($configurationDirectory in @('ConfigAPI', 'Config')) {
    $sourceDirectory = Join-Path $sampleBin $configurationDirectory
    if (-not (Test-Path -LiteralPath $sourceDirectory)) {
        throw "The official sample runtime directory is missing: $sourceDirectory"
    }
    Copy-Item -LiteralPath $sourceDirectory -Destination $runtimeDirectory -Recurse -Force
}
$systemPowerShellDirectory = Join-Path $env:windir 'SysWOW64\WindowsPowerShell\v1.0'
$systemPowerShell = Join-Path $systemPowerShellDirectory 'powershell.exe'
$systemPowerShellConfig = Join-Path $systemPowerShellDirectory 'powershell.exe.config'
if (-not (Test-Path -LiteralPath $systemPowerShell) -or -not (Test-Path -LiteralPath $systemPowerShellConfig)) {
    throw 'The Windows 32-bit PowerShell host is missing.'
}
Copy-Item -LiteralPath $systemPowerShell -Destination (Join-Path $runtimeDirectory 'HuananPowerShellHost.exe') -Force
Copy-Item -LiteralPath $systemPowerShellConfig -Destination (Join-Path $runtimeDirectory 'HuananPowerShellHost.exe.config') -Force

Write-Host '[7/7] Creating local configuration if needed...'
$envFile = Join-Path $repoRoot '.env'
if (-not (Test-Path -LiteralPath $envFile)) {
    Copy-Item -LiteralPath (Join-Path $repoRoot '.env.example') -Destination $envFile
    Write-Host 'Created .env. Add your Hua Nan production credentials before starting the router.'
} else {
    Write-Host 'Existing .env was preserved.'
}

Write-Host ''
Write-Host 'Setup complete. Next:'
Write-Host '  1. Edit .env with your Hua Nan production credentials.'
Write-Host '  2. Run .\scripts\verify.ps1'
Write-Host '  3. Run .\.venv\Scripts\python.exe .\connect.py'
