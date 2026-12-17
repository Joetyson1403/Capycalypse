# tests/test_packaging.py : vérifie les chemins PyInstaller/MSIX et les ressources Microsoft Store
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

from pathlib import Path

import pygame

from capycalypse import paths
from capycalypse.logic.save import SaveManager


def test_chemins_en_mode_developpement():
    assert paths.is_frozen() is False
    assert paths.assets_dir().is_dir()
    assert paths.default_save_path() == Path("save.json")


def test_chemins_en_mode_executable_store(monkeypatch, tmp_path):
    # Simule un exécutable compilé PyInstaller / MSIX
    monkeypatch.setattr(paths.sys, "frozen", True, raising=False)
    monkeypatch.setattr(paths.sys, "_MEIPASS", str(tmp_path), raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "LocalAppData"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "LocalAppData"))

    assert paths.is_frozen() is True
    assert paths.resource_root() == tmp_path
    assert paths.assets_dir() == tmp_path / "assets"

    save_path = paths.default_save_path()
    assert save_path.name == "save.json"
    assert save_path.parent.name == "Capycalypse"

    # SaveManager doit créer le dossier parent automatiquement sans planter
    manager = SaveManager(save_path)
    assert manager.submit_score(500) is True
    assert save_path.is_file()


def test_icones_et_manifest_microsoft_store_presents():
    root = Path(__file__).resolve().parent.parent
    msix_dir = root / "packaging" / "msix_assets"

    assert (root / "packaging" / "capycalypse.spec").is_file()
    assert (root / "packaging" / "AppxManifest.xml").is_file()
    assert (root / "packaging" / "build_exe.ps1").is_file()
    assert (root / "packaging" / "build_msix.ps1").is_file()
    assert (msix_dir / "capycalypse.ico").is_file()

    expected_sizes = {
        "StoreLogo.png": (50, 50),
        "Square44x44Logo.png": (44, 44),
        "Square150x150Logo.png": (150, 150),
        "Wide310x150Logo.png": (310, 150),
        "SplashScreen.png": (620, 300),
    }
    pygame.init()
    for filename, expected in expected_sizes.items():
        img_path = msix_dir / filename
        assert img_path.is_file()
        assert pygame.image.load(img_path).get_size() == expected
