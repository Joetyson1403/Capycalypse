# capycalypse/paths.py
"""Gestion des chemins compatible mode développement ET exécutable compilé (PyInstaller / Microsoft Store)."""
import os
import sys
from pathlib import Path

APP_NAME = "Capycalypse"


def is_frozen():
    """Retourne True quand le jeu tourne depuis un exécutable compilé (PyInstaller / MSIX)."""
    return bool(getattr(sys, "frozen", False))


def resource_root():
    """Dossier racine où se trouvent les ressources (assets/).
    En exécutable PyInstaller, sys._MEIPASS pointe vers le dossier embarqué."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def assets_dir():
    """Chemin absolu du dossier assets/."""
    return resource_root() / "assets"


def default_save_path():
    """Chemin du fichier de sauvegarde JSON.
    - En exécutable (ex. Microsoft Store) : dossier utilisateur inscriptible (%LOCALAPPDATA%/Capycalypse/save.json),
      car le dossier d'installation WindowsApps est en lecture seule.
    - En développement : save.json à la racine du projet."""
    if is_frozen():
        if sys.platform == "win32":
            base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        else:
            base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        return base / APP_NAME / "save.json"
    return Path("save.json")
