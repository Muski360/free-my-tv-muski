# Build, sign, install and launch Bastos TV on Samsung Tizen.
param(
    [string]$TvAddress = '192.168.15.6:26101',
    [string]$Profile = 'BastosTV'
)

$ErrorActionPreference = 'Stop'
$env:TIZEN_STUDIO = Join-Path $env:USERPROFILE '.tizen-extension-platform\server\sdktools\data'
$env:Path = "$env:TIZEN_STUDIO\tools\ide\bin;$env:TIZEN_STUDIO\tools;$env:Path"
$AppId = 'BastosTV01.BastosTV'
$Package = 'BastosTV-tizen.wgt'

function Invoke-Step {
    param([string]$Command, [string[]]$Arguments, [string]$FailureMessage)
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$FailureMessage (exit code $LASTEXITCODE)."
    }
}

Push-Location $PSScriptRoot
try {
    $Tizen = (Get-Command tizen -ErrorAction Stop).Source
    $Sdb = (Get-Command sdb -ErrorAction Stop).Source
    $Python = (Get-Command python -ErrorAction Stop).Source
    if (-not (Test-Path 'tizen/build.py')) { throw 'Place deploy.ps1 in the project root.' }
    if (-not (Test-Path 'config.properties')) { throw 'Missing config.properties. Configure your personal settings before deploying.' }

    Write-Host '[1/4] Connecting to the TV...' -ForegroundColor Cyan
    $devicePattern = '^' + [regex]::Escape($TvAddress) + '\s+device(?:\s|$)'
    $devices = & $Sdb devices
    if ($LASTEXITCODE -ne 0) { throw 'Could not list SDB devices.' }
    if (-not ($devices -match $devicePattern)) {
        Invoke-Step $Sdb @('connect', $TvAddress) 'Could not connect to the TV'
        $devices = & $Sdb devices
        if ($LASTEXITCODE -ne 0 -or -not ($devices -match $devicePattern)) {
            throw 'TV is not connected. Check Developer Mode, network and TV power.'
        }
    }
    Write-Host "Connected: $TvAddress"

    Write-Host '[2/4] Building and signing Bastos TV...' -ForegroundColor Cyan
    Invoke-Step $Python @('tizen/build.py', '--sign', $Profile) 'Build or signing failed'
    if (-not (Test-Path $Package)) { throw 'Signed package not found.' }
    $signatures = & $Python -m zipfile -l $Package
    if ($LASTEXITCODE -ne 0 -or -not ($signatures -match '^author-signature\.xml\s') -or -not ($signatures -match '^signature1\.xml\s')) {
        throw 'Package signature files are missing.'
    }

    Write-Host '[3/4] Installing the update...' -ForegroundColor Cyan
    $installOutput = & $Tizen install -s $TvAddress -n $Package -- .
    $installCode = $LASTEXITCODE
    $installOutput | ForEach-Object { Write-Host $_ }
    if ($installCode -ne 0 -or ($installOutput -match '(?i)install(?:ation)?\s+failed|check certificate error|failed to install')) {
        throw 'Installation failed. The existing application was not uninstalled by this script.'
    }

    Write-Host '[4/4] Launching Bastos TV...' -ForegroundColor Cyan
    Invoke-Step $Tizen @('run', '-s', $TvAddress, '-p', $AppId) 'Could not launch Bastos TV'
    Write-Host 'Deployment completed.' -ForegroundColor Green
} catch {
    Write-Host "Deployment stopped: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
} finally {
    Pop-Location
}
