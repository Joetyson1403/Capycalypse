# Publier Capycalypse sur le Microsoft Store

Ce guide explique comment compiler Capycalypse en exécutable Windows (`.exe`), l'empaqueter en `.msix` et le soumettre gratuitement sur le **Microsoft Store**.

---

## 1. Créer un compte développeur gratuit
1. Rends-toi sur https://storedeveloper.microsoft.com et connecte-toi avec un compte Microsoft personnel.
2. Choisis **Individual developer (gratuit — 0 CHF)** et valide ton identité.
3. Dans **Microsoft Partner Center**, réserve le nom de l'application **Capycalypse**.
4. Dans **Gestion des produits → Identité du produit**, récupère les valeurs exactes :
   - `Package/Identity/Name`
   - `Package/Identity/Publisher` (commence par `CN=...`)
   - `Package/Properties/PublisherDisplayName`

---

## 2. Mettre à jour le manifeste MSIX
Ouvre `packaging/AppxManifest.xml` et remplace `Name`, `Publisher` et `PublisherDisplayName` par les valeurs fournies par Partner Center.

---

## 3. Construire l'exécutable Windows (`.exe`)
Dans PowerShell à la racine du projet :

```powershell
.\packaging\build_exe.ps1
```

Cela crée `dist\Capycalypse\Capycalypse.exe` avec Python, Pygame et tous les fichiers `assets/` embarqués.
- Lance `.\dist\Capycalypse\Capycalypse.exe` pour vérifier que le jeu démarre sans fenêtre de terminal, que les sons/images fonctionnent et que le record se sauvegarde bien dans `%LOCALAPPDATA%\Capycalypse\save.json`.

---

## 4. Construire le paquet `.msix`
Si tu as le **Windows 10/11 SDK** installé :

```powershell
.\packaging\build_msix.ps1
```

Le fichier final est généré dans `dist\Capycalypse.msix`.  
*(Tu n'as pas besoin de signer le `.msix` pour le Microsoft Store : Microsoft applique sa propre signature officielle lors de la validation.)*

---

## 5. Soumettre sur Microsoft Partner Center
1. Crée une nouvelle soumission pour **Capycalypse**.
2. Téléverse `dist\Capycalypse.msix` dans la section **Packages**.
3. Complète le questionnaire de classification par âge **IARC** (gratuit, ~2 minutes).
4. Ajoute la description, les captures d'écran (`docs/media/screen_*.png` et `docs/media/banner.png`) et le lien vers la politique de confidentialité (`docs/PRIVACY.md` sur GitHub).
5. Soumets pour certification (généralement validé en 1 à 3 jours ouvrés).
