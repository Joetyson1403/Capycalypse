# tests/test_save.py
from capycalypse.logic.save import SaveManager


def test_fichier_absent_donne_zero(tmp_path):
    save = SaveManager(tmp_path / "save.json")
    assert save.data["best_score"] == 0


def test_nouveau_record_est_sauvegarde(tmp_path):
    path = tmp_path / "save.json"
    assert SaveManager(path).submit_score(120) is True
    assert SaveManager(path).data["best_score"] == 120  # relu depuis le fichier


def test_score_plus_bas_n_est_pas_un_record(tmp_path):
    save = SaveManager(tmp_path / "save.json")
    save.submit_score(120)
    assert save.submit_score(50) is False


def test_fichier_abime(tmp_path):
    path = tmp_path / "save.json"
    path.write_text("pas du json", encoding="utf-8")
    assert SaveManager(path).data["best_score"] == 0
