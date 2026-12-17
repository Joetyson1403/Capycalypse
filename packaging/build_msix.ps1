# packaging/build_msix.ps1
# Assemble le paquet dist\Capycalypse.msix prêt à être déposé sur Microsoft Partner Center.
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$ExeDir = Join-Path $Root "dist\Capycalypse"
if (-not (Test-Path (Join-Path $ExeDir "Capycalypse.exe"))) {
    Write-Host "Exécutable introuvable : lancement de build_exe.ps1 d'abord..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "build_exe.ps1")
}

# Recherche de MakeAppx.exe dans le Windows SDK
$MakeAppx = Get-ChildItem -Path "${env:ProgramFiles(x86)}\Windows Kits\10\bin" -Filter "makeappx.exe" -Recurse -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -match "\\x64\\" } |
    Sort-Object FullName -Descending |
    Select-Object -First 1

if (-not $MakeAppx) {
    Write-Error "MakeAppx.exe introuvable. Installe le 'Windows 10/11 SDK' (ou utilise MSIX Packaging Tool depuis le Microsoft Store)."
}

# Préparation du dossier de staging MSIX
$Stage = Join-Path $Root "dist\msix_stage"
if (Test-Path $Stage) { Remove-Item -Recurse -Force $Stage }
New-Item -ItemType Directory -Path (Join-Path $Stage "app") | Out-Null
New-Item -ItemType Directory -Path (Join-Path $Stage "Assets") | Out-Null

Copy-Item -Recurse -Force (Join-Path $ExeDir "*") (Join-Path $Stage "app")
Copy-Item -Force (Join-Path $PSScriptRoot "AppxManifest.xml") (Join-Path $Stage "AppxManifest.xml")
Copy-Item -Force (Join-Path $PSScriptRoot "msix_assets\*.png") (Join-Path $Stage "Assets")

$OutMsix = Join-Path $Root "dist\Capycalypse.msix"
Write-Host "Création du paquet $OutMsix..." -ForegroundColor Cyan
& $MakeAppx.FullName pack /d $Stage /p $OutMsix /o

Write-Host "Paquet MSIX prêt : $OutMsix" -ForegroundColor Green
Write-Host "Note : Microsoft signe automatiquement le .msix lors de la soumission sur Partner Center." -ForegroundColor Gray
