# -*- mode: python ; coding: utf-8 -*-
# Configuration PyInstaller pour empaqueter Capycalypse en exécutable Windows (sans console)
from pathlib import Path

ROOT = Path(SPECPATH).parent

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    # Embarque tout le dossier assets/ (images, sons, musique) dans l'application
    datas=[(str(ROOT / "assets"), "assets")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "unittest"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Capycalypse",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,                                    # Pas de fenêtre terminal noire derrière le jeu
    icon=str(ROOT / "packaging" / "msix_assets" / "capycalypse.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="Capycalypse",
)
