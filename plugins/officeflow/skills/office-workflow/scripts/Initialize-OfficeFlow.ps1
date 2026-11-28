# SPDX-License-Identifier: Apache-2.0
[CmdletBinding()]
param(
    [switch] $CheckOnly,
    [switch] $Install,
    [string] $Python,
    [string] $Tessdata,
    [string] $StateDirectory = (Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'OfficeFlow\1')
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'OfficeFlow requires Windows.' }
if ($CheckOnly -and $Install) { throw 'Choose -CheckOnly or -Install.' }
if (-not $StateDirectory) { throw 'A writable user state directory is required for installation.' }
$StateDirectory = [IO.Path]::GetFullPath($StateDirectory)
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)

$managedPython = Join-Path $StateDirectory 'venv\Scripts\python.exe'
$managedCli = Join-Path $StateDirectory 'bin\officecli.exe'
$managedTessdata = Join-Path $StateDirectory 'tessdata'
$architecture = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
$cliHashes = @{
    AMD64 = '7d0872af30e0b2aa827f4e2eb0761b8852044a1385c8579f9717db8a8b91c357'
    ARM64 = 'cf772e11e8c53324b415dcd72bb0eae137f1e8a8fe2776e3a38e583789a02d53'
}
$modelHashes = [ordered]@{
    eng = '7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2'
    chi_sim = 'a5fcb6f0db1e1d6d8522f39db4e848f05984669172e584e8d76b6b3141e1f730'
}
$requirementFiles = 'requirements.txt', 'requirements-ocr.txt'
$moduleNames = @{pypdf='pypdf';pillow='PIL';pypdfium2='pypdfium2';reportlab='reportlab';pymupdf='pymupdf'}
$requirements = [ordered]@{}
foreach ($file in $requirementFiles) {
    foreach ($line in [IO.File]::ReadAllLines((Join-Path $PSScriptRoot $file))) {
        if ($line -match '^([a-zA-Z0-9-]+)==[0-9.]+$') {
            $requirements[$moduleNames[$Matches[1]]] = $line
        }
    }
}

function Find-Executable([string] $Name) {
    $command = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($command) { return $command.Source }
}

function Find-Python {
    $ErrorActionPreference = 'Continue'
    $candidates = @()
    if ($Python) { $candidates += $Python }
    $candidates += $managedPython
    $candidates += Find-Executable 'python.exe'
    foreach ($registry in 'HKCU:\Software\Python\PythonCore','HKLM:\Software\Python\PythonCore') {
        foreach ($entry in Get-ChildItem -LiteralPath $registry -ErrorAction SilentlyContinue | Sort-Object PSChildName -Descending) {
            $key = Get-Item -LiteralPath (Join-Path $entry.PSPath 'InstallPath') -ErrorAction SilentlyContinue
            if ($key) { $candidates += $key.GetValue('ExecutablePath') }
        }
    }
    foreach ($candidate in $candidates | Select-Object -Unique) {
        if (-not $candidate -or $candidate -match '\\WindowsApps\\python\.exe$') { continue }
        $executable = Find-Executable $candidate
        if (-not $executable) { continue }
        & $executable -I -c 'import sys; raise SystemExit(not ((3,11) <= sys.version_info[:2] and sys.maxsize > 2**32))' 2>$null
        if ($LASTEXITCODE -eq 0) { return $executable }
    }
}

function Find-OfficeCli {
    if (Test-Path -LiteralPath $managedCli -PathType Leaf) { return $managedCli }
    return (Find-Executable 'officecli.exe')
}

function Find-Tessdata {
    $systemData = Join-Path $env:ProgramFiles 'Tesseract-OCR\tessdata'
    $bestCount = -1
    $best = $managedTessdata
    foreach ($path in @($Tessdata, $env:TESSDATA_PREFIX, $managedTessdata, $systemData) | Select-Object -Unique) {
        if (-not $path) { continue }
        $count = 0
        foreach ($code in $modelHashes.Keys) {
            if (Test-Path -LiteralPath (Join-Path $path "$code.traineddata") -PathType Leaf) { $count++ }
        }
        if ($count -gt $bestCount) { $best = $path; $bestCount = $count }
    }
    return [IO.Path]::GetFullPath($best)
}

function Get-SetupReport {
    $pythonPath = Find-Python
    $cliPath = Find-OfficeCli
    $dataPath = Find-Tessdata
    $moduleReport = $null
    $apps = [ordered]@{}
    foreach ($app in 'Word','Excel','PowerPoint') {
        $apps[$app] = [bool]([type]::GetTypeFromProgID("$app.Application"))
    }
    if ($pythonPath) {
        $moduleReport = & $pythonPath (Join-Path $PSScriptRoot 'officeflow_environment.py') --tessdata $dataPath | ConvertFrom-Json
        if ($LASTEXITCODE -ne 0) { throw 'The Python dependency probe failed. Try another interpreter with -Python.' }
    }
    $missingLibraries = @(
        foreach ($module in $requirements.Keys) {
            if (-not $moduleReport -or -not $moduleReport.python_packages.PSObject.Properties[$module].Value.available) {
                $requirements[$module]
            }
        }
    )
    $missingModels = @(
        foreach ($code in $modelHashes.Keys) {
            if (-not (Test-Path -LiteralPath (Join-Path $dataPath "$code.traineddata") -PathType Leaf)) { $code }
        }
    )
    $installActions = @(
        if (-not $cliPath) { 'Download verified OfficeCLI v1.0.161 for Windows from the upstream GitHub release.' }
        if (-not $pythonPath) { 'Use WinGet to install Python 3.14 for the current user, accepting the WinGet source and Python package terms.' }
        if ($missingLibraries.Count) { "Install missing Python wheels into the OfficeFlow virtual environment from PyPI: $($missingLibraries -join ', ')." }
        if ($missingModels.Count) { "Install missing Tesseract OCR models from the upstream tessdata_fast release: $($missingModels -join ', ')." }
    )
    [pscustomobject][ordered]@{
        officecli = $(if ($cliPath) { [string]$cliPath } else { $null })
        python = $(if ($pythonPath) { [string]$pythonPath } else { $null })
        tessdata = $dataPath
        ocr_engine_available = [bool]($moduleReport -and $moduleReport.python_packages.pymupdf.available)
        windows_script_host = [bool](Test-Path -LiteralPath (Join-Path $env:SystemRoot 'System32\cscript.exe') -PathType Leaf)
        office_com_registered = $apps
        state_directory = $StateDirectory
        missing_libraries = $missingLibraries
        missing_models = $missingModels
        proposed_actions = $installActions
    }
}

function Save-VerifiedFile([string] $Uri, [string] $Hash, [string] $Target) {
    if (Test-Path -LiteralPath $Target) { return }
    $folder = Split-Path -Parent $Target
    [IO.Directory]::CreateDirectory($folder) | Out-Null
    $temporary = Join-Path $folder ('.download-' + [guid]::NewGuid().ToString('N'))
    try {
        Invoke-WebRequest -UseBasicParsing -TimeoutSec 120 -Uri $Uri -OutFile $temporary
        if ((Get-FileHash -LiteralPath $temporary -Algorithm SHA256).Hash -ne $Hash) {
            throw "SHA-256 verification failed for $Uri."
        }
        [IO.File]::Move($temporary, $Target)
    }
    finally {
        if ([IO.File]::Exists($temporary)) { [IO.File]::Delete($temporary) }
    }
}

$report = Get-SetupReport
if ($CheckOnly -or -not $report.proposed_actions.Count) {
    $report | ConvertTo-Json -Depth 5
    return
}
if (-not $Install) {
    $report | ConvertTo-Json -Depth 5 | Out-Host
    if ((Read-Host 'Install the dependencies in this plan? Type YES to proceed') -cne 'YES') { return }
}

$lock = [Threading.Mutex]::new($false, 'Local\OfficeFlow-1-DependencySetup')
$acquired = $false
try {
    try {
        $acquired = $lock.WaitOne(0)
    }
    catch [Threading.AbandonedMutexException] { $acquired = $true }
    if (-not $acquired) { throw 'Another OfficeFlow initialization is running. Retry when it finishes.' }
    $report = Get-SetupReport
    if (-not $report.officecli) {
        try {
            if (-not $cliHashes.ContainsKey($architecture)) { throw 'Automatic OfficeCLI setup supports x64 and ARM64 Windows.' }
            $suffix = if ($architecture -eq 'ARM64') { 'arm64' } else { 'x64' }
            Save-VerifiedFile "https://github.com/iOfficeAI/OfficeCLI/releases/download/v1.0.161/officecli-win-$suffix.exe" $cliHashes[$architecture] $managedCli
        }
        catch { Write-Warning "OfficeCLI setup: $($_.Exception.Message)" }
    }
    if (-not $report.python) {
        try {
            $winget = Find-Executable 'winget.exe'
            if (-not $winget) { throw 'Install Microsoft App Installer or a supported x64 Python from python.org.' }
            & $winget install --id Python.Python.3.14 --exact --source winget --scope user --no-upgrade --silent --disable-interactivity --accept-source-agreements --accept-package-agreements | Out-Host
            if ($LASTEXITCODE -ne 0) { throw "WinGet exited with code $LASTEXITCODE." }
        }
        catch { Write-Warning "Python setup: $($_.Exception.Message)" }
    }
    $report = Get-SetupReport
    if ($report.python -and $report.missing_libraries.Count) {
        try {
            if (-not (Test-Path -LiteralPath $managedPython -PathType Leaf)) {
                & $report.python -m venv --system-site-packages (Join-Path $StateDirectory 'venv') | Out-Host
                if ($LASTEXITCODE -ne 0) { throw 'Could not create the OfficeFlow virtual environment.' }
            }
            $selected = $Python
            try {
                $Python = $managedPython
                $report = Get-SetupReport
            }
            finally { $Python = $selected }
            if ($report.missing_libraries.Count) {
                $packages = $report.missing_libraries
                $pipConfig = $env:PIP_CONFIG_FILE
                try {
                    $env:PIP_CONFIG_FILE = 'NUL'
                    & $managedPython -m pip --isolated --disable-pip-version-check install --index-url https://pypi.org/simple --only-binary ':all:' --no-input --no-cache-dir --timeout 30 --retries 2 --upgrade $packages | Out-Host
                    if ($LASTEXITCODE -ne 0) { throw 'PyPI installation failed. Review the package errors above.' }
                }
                finally { $env:PIP_CONFIG_FILE = $pipConfig }
            }
            $Python = $managedPython
        }
        catch { Write-Warning "PDF/OCR library setup: $($_.Exception.Message)" }
    }
    if ($report.missing_models.Count) {
        foreach ($code in $modelHashes.Keys) {
            try {
                $file = "$code.traineddata"
                $target = Join-Path $managedTessdata $file
                $existing = Join-Path $report.tessdata $file
                if ((Test-Path -LiteralPath $existing -PathType Leaf) -and -not (Test-Path -LiteralPath $target)) {
                    [IO.Directory]::CreateDirectory($managedTessdata) | Out-Null
                    [IO.File]::Copy($existing, $target, $false)
                }
                else {
                    Save-VerifiedFile "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/$file" $modelHashes[$code] $target
                }
            }
            catch { Write-Warning "OCR model setup: $($_.Exception.Message)" }
        }
    }
    $report = Get-SetupReport
    $report | ConvertTo-Json -Depth 5
    if ($report.proposed_actions.Count) { exit 1 }
}
finally {
    if ($acquired) { $lock.ReleaseMutex() }
    $lock.Dispose()
}

