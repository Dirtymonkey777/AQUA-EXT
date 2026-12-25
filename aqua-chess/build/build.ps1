# Builds dist\AquaChess\AquaChess.exe and dist\AquaChess-windows.zip.
# Usage: powershell -ExecutionPolicy Bypass -File build\build.ps1 [-Python <python.exe>]
# Without -Python, a virtual environment is created in .venv from Python 3.12.
param([string]$Python)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

function Invoke-Checked([string]$Exe, [string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed with exit code $LASTEXITCODE" }
}

if (-not $Python) {
    $Python = Join-Path $root ".venv\Scripts\python.exe"
    if (-not (Test-Path $Python)) { Invoke-Checked "py" @("-3.12", "-m", "venv", ".venv") }
    Invoke-Checked $Python @("-m", "pip", "install", "-r", "requirements-dev.txt")
}
if (-not (Test-Path "engines\stockfish-windows-x86-64.exe")) {
    & "$PSScriptRoot\get_stockfish.ps1" -Dest (Join-Path $root "engines") -Tag "sf_17.1"
}

Invoke-Checked $Python @("-m", "pytest", "-q", "tests")
Invoke-Checked $Python @("-m", "PyInstaller", "--noconfirm", "--clean", "--log-level", "WARN",
                         "--distpath", "dist", "--workpath", "build\work", "build\AquaChess.spec")

$app = Join-Path $root "dist\AquaChess"
Copy-Item "engines" $app -Recurse -Force
Copy-Item "LICENSE", "LICENSES" $app -Recurse -Force

$check = Start-Process "$app\AquaChess.exe" "--selfcheck" -Wait -PassThru
Get-Content "$env:APPDATA\AquaChessStudy\selfcheck.txt"
if ($check.ExitCode -ne 0) { throw "The packaged program failed its self-check" }

Compress-Archive -Path $app -DestinationPath "dist\AquaChess-windows.zip" -Force
Write-Host "Done: dist\AquaChess-windows.zip"
