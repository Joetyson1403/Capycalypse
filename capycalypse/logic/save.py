# capycalypse/logic/save.py
import json
from pathlib import Path

DEFAULT_DATA = {"best_score": 0, "coins": 0}


class SaveManager:
    """Gère la lecture et la sauvegarde du meilleur score et des pièces en JSON."""

    def __init__(self, path="save.json"):
        self.path = Path(path)
        self.data = self.load()

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return dict(DEFAULT_DATA)
        if not isinstance(data, dict):
            return dict(DEFAULT_DATA)
        return {**DEFAULT_DATA, **data}  # complète les clés manquantes

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    def submit_score(self, score):
        """Enregistre un score. Renvoie True si c'est un nouveau record."""
        if score > self.data["best_score"]:
            self.data["best_score"] = score
            self.save()
            return True
        return False
