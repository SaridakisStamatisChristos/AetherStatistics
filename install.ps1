param([string]$Wheelhouse = '', [string]$PythonExe = 'python', [string]$EnvironmentPath = "$PSScriptRoot\.venv", [switch]$Dev)
$ErrorActionPreference = 'Stop'
function Invoke-Checked([string]$Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE): $Executable" }
}
Invoke-Checked $PythonExe @('-c', 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11 or 3.12 required"')
if (-not (Test-Path -LiteralPath "$EnvironmentPath\Scripts\python.exe")) {
    Invoke-Checked $PythonExe @('-m', 'venv', $EnvironmentPath)
}
$TargetPython = Join-Path $EnvironmentPath 'Scripts\python.exe'
$LockName = if ($Dev) { 'requirements-dev.lock' } else { 'requirements.lock' }
$PipArguments = @('-m','pip','install','--only-binary=:all:','--require-hashes','-r',(Join-Path $PSScriptRoot $LockName))
if ($Wheelhouse) { $PipArguments += @('--no-index','--find-links',$Wheelhouse) }
Invoke-Checked $TargetPython $PipArguments
if ($Dev) {
    Invoke-Checked $TargetPython @('-m','pip','install','--no-deps','--no-build-isolation','-e',$PSScriptRoot)
} else {
    $WheelLocation = if ($Wheelhouse) { $Wheelhouse } else { Join-Path $PSScriptRoot 'dist' }
    $Wheels = @(Get-ChildItem -LiteralPath $WheelLocation -Filter 'aetherstatistics-*.whl')
    if ($Wheels.Count -ne 1) { throw 'Expected one built AetherStatistics wheel in dist or -Wheelhouse. Use -Dev for source development.' }
    Invoke-Checked $TargetPython @('-m','pip','install','--no-deps',$Wheels[0].FullName)
}
Invoke-Checked $TargetPython @('-m','aetherstats','doctor','--json')
Write-Host "Installed environment: $EnvironmentPath. Projects are stored separately and preserved."
