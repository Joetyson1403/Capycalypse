# packaging/build_onefile.ps1
# Construit un UNIQUE fichier autonome dist\Capycalypse.exe (sans dossier _internal),
# idéal pour partager directement sur Teams ou dans une GitHub Release.
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

python -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installation de PyInstaller..." -ForegroundColor Yellow
    python -m pip install pyinstaller
}

Write-Host "Construction d'un unique fichier dist\Capycalypse.exe..." -ForegroundColor Cyan
python -m PyInstaller --clean --noconfirm --onefile --windowed `
    --name Capycalypse `
    --icon "packaging\msix_assets\capycalypse.ico" `
    --add-data "assets;assets" `
    --exclude-module pytest `
    main.py

Write-Host "Terminé ! Tu peux partager directement ce seul fichier : .\dist\Capycalypse.exe" -ForegroundColor Green
