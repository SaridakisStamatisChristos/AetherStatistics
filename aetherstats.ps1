$ErrorActionPreference = 'Stop'
$EnvironmentPath = if ($env:AETHERSTATS_ENV) { $env:AETHERSTATS_ENV } else { Join-Path $PSScriptRoot '.venv' }
$TargetPython = Join-Path $EnvironmentPath 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $TargetPython)) { throw 'Environment missing. Run install.ps1 or set AETHERSTATS_ENV.' }
& $TargetPython -m aetherstats @args
exit $LASTEXITCODE
