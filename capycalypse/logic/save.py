# capycalypse/logic/save.py
import copy
import json
from pathlib import Path

from capycalypse.paths import default_save_path

DEFAULT_DATA = {
    "best_score": 0,
    "coins": 0,
    "skins": ["classic"],        # skins débloqués (T44)
    "current_skin": "classic",   # skin porté par le capybara (T44)
}


class SaveManager:
    """Gère la lecture et la sauvegarde du meilleur score, des pièces et des skins en JSON."""

    def __init__(self, path=None):
        self.path = Path(path) if path is not None else default_save_path()
        self.data = self.load()

    def load(self):
        # deepcopy : copie aussi la liste « skins », sinon toutes les sauvegardes partageraient la même
        default = copy.deepcopy(DEFAULT_DATA)
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default
        if not isinstance(data, dict):
            return default
        return {**default, **data}  # complète les clés manquantes

    def save(self):
        # Crée le dossier parent si nécessaire (ex. %LOCALAPPDATA%/Capycalypse sur le Microsoft Store)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    def submit_score(self, score):
        """Enregistre un score. Renvoie True si c'est un nouveau record."""
        if score > self.data["best_score"]:
            self.data["best_score"] = score
            self.save()
            return True
        return False

    def buy(self, skin, price):
        """Achète un skin. Renvoie True si l'achat est fait, False s'il est impossible (T44)."""
        if skin in self.data["skins"]:            # déjà débloqué : on ne paie pas deux fois
            return False
        if self.data["coins"] < price:            # pas assez de pièces
            return False
        self.data["coins"] -= price
        self.data["skins"].append(skin)
        self.save()
        return True

    def select_skin(self, skin):
        """Porte un skin déjà débloqué. Renvoie False s'il ne l'est pas (T44)."""
        if skin not in self.data["skins"]:
            return False
        self.data["current_skin"] = skin
        self.save()
        return True

