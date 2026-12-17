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


# --- Boutique de skins (T44) ---

def test_acheter_un_skin_retire_les_pieces_et_reste_apres_relance(tmp_path):
    # Préparer
    path = tmp_path / "save.json"
    save = SaveManager(path)
    save.data["coins"] = 120

    # Agir
    assert save.buy("gold", 100) is True

    # Vérifier : on relit le fichier, comme si on relançait le jeu
    reloaded = SaveManager(path)
    assert reloaded.data["coins"] == 20
    assert "gold" in reloaded.data["skins"]


def test_achat_refuse_sans_assez_de_pieces(tmp_path):
    save = SaveManager(tmp_path / "save.json")
    save.data["coins"] = 99
    assert save.buy("gold", 100) is False
    assert save.data["coins"] == 99
    assert "gold" not in save.data["skins"]


def test_on_ne_paie_pas_deux_fois_le_meme_skin(tmp_path):
    save = SaveManager(tmp_path / "save.json")
    save.data["coins"] = 300
    save.buy("gold", 100)
    assert save.buy("gold", 100) is False
    assert save.data["coins"] == 200


def test_on_porte_seulement_un_skin_debloque(tmp_path):
    path = tmp_path / "save.json"
    save = SaveManager(path)
    assert save.select_skin("robot") is False
    assert save.data["current_skin"] == "classic"

    save.data["coins"] = 500
    save.buy("robot", 500)
    assert save.select_skin("robot") is True
    assert SaveManager(path).data["current_skin"] == "robot"


def test_deux_sauvegardes_ne_partagent_pas_leurs_skins(tmp_path):
    # Sans copy.deepcopy, acheter un skin modifierait aussi DEFAULT_DATA
    first = SaveManager(tmp_path / "a.json")
    first.data["coins"] = 100
    first.buy("gold", 100)
    assert SaveManager(tmp_path / "b.json").data["skins"] == ["classic"]


def test_une_ancienne_sauvegarde_recoit_le_skin_classique(tmp_path):
    # Une sauvegarde d'avant la boutique n'a ni « skins » ni « current_skin »
    path = tmp_path / "save.json"
    path.write_text('{"best_score": 300, "coins": 42}', encoding="utf-8")
    save = SaveManager(path)
    assert save.data["coins"] == 42
    assert save.data["skins"] == ["classic"]
    assert save.data["current_skin"] == "classic"
