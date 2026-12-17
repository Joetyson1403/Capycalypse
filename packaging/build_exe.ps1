# packaging/build_exe.ps1
# Construit l'exécutable Windows autonome dist\Capycalypse\Capycalypse.exe avec PyInstaller.
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

# Vérifie que PyInstaller est installé (l'installe automatiquement si absent)
python -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installation de PyInstaller..." -ForegroundColor Yellow
    python -m pip install pyinstaller
}

Write-Host "Construction de dist\Capycalypse\Capycalypse.exe..." -ForegroundColor Cyan
python -m PyInstaller --clean --noconfirm packaging\capycalypse.spec

Write-Host "Terminé ! Tu peux tester en lançant : .\dist\Capycalypse\Capycalypse.exe" -ForegroundColor Green
