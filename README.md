# Aix — accessibilité au recyclage

Prototype local au 1er octobre 2026. Le document de cadrage original est conservé sans modification.

## Résultat disponible

- [Carte interactive du verre](outputs/carte_acces_verre.html) : distances estimées sur le réseau piéton, grille de 100 m, bornes par flux activables dans le menu des couches.
- [Aperçu de contrôle](outputs/qa/carte_verre_controle.png).
- [Rapport de première étape](outputs/RAPPORT_ETAPE_01.md).
- [Synthèse calculée](outputs/baseline_summary.json).
- [Données des PAV](data/processed/pav_aix_buffer_2km.csv), également en GeoJSON.
- [Grille de distances](data/processed/glass_grid_100m.csv), également en GeoJSON.

La carte peut être ouverte localement en conservant le dossier `outputs/assets` à côté du HTML. Les bibliothèques et les rues/chemins de fond sont locaux : aucun serveur de tuiles n'est sollicité. Le fond vectoriel donne des repères routiers, pas une certification de leur accessibilité piétonne. Pour servir le dossier :

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory outputs
```

Puis ouvrir `http://127.0.0.1:8765/carte_acces_verre.html`.

## Ce que mesure la carte

Distance aller en mètres du centre d'une cellule au point de verre retenu le plus proche par le réseau. Les premiers et derniers mètres sont des raccordements géométriques au réseau, limités à 50 m chacun et non vérifiés sur le terrain. Les cases grises représentent des calculs indisponibles, pas des habitants sans service.

Ce n'est ni un taux d'accès des habitants, ni un temps de marche observé, ni une estimation de mauvais tri. Les inventaires des autres flux sont affichables, mais leurs distances ne sont pas encore calculées. Les bacs individuels de collecte ne sont pas inventoriés ici.

## Reproduire

Python 3.12, environnement isolé `.venv`. Les versions installées sont figées dans `requirements-lock.txt`.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.venv\Scripts\python.exe scripts/acquire.py
.venv\Scripts\python.exe scripts/acquire_network.py
.venv\Scripts\python.exe scripts/build_baseline.py
.venv\Scripts\python.exe scripts/localize_map.py
.venv\Scripts\python.exe scripts/validate.py
node --check outputs/qa/map_inline.js
```

Les deux acquisitions nécessitent le réseau et refusent d'écraser un instantané existant. Archiver explicitement les fichiers bruts avant tout rafraîchissement, puis réexécuter les acquisitions et tous les calculs. La première acquisition lit uniquement la couche destinée au guide public, en utilisant sa configuration d'accès intégrée ; aucun jeton n'est enregistré dans les fichiers.

`pyproj` a été installé mais son chargement est bloqué par le contrôle d'applications Windows. Le calcul utilise donc une formulation Lambert-93 en Python, vérifiée contre une seconde formulation indépendante utilisant les paramètres EPSG. Aucune protection Windows n'a été modifiée.

## Documentation et limites

- [Méthode et décisions](docs/METHODOLOGIE.md)
- [Dictionnaire des données](docs/DATA_DICTIONARY.md)
- [Sources](docs/SOURCES.md)
- [Données manquantes et prochaines étapes](docs/DATA_GAP_REGISTER.md)
- [Vérifications exécutées](outputs/qa/validation.json)

Les calculs ont été contrôlés et l'aperçu statique inspecté. Le navigateur d'automatisation n'était pas disponible : l'affichage et les interactions du HTML n'ont pas été vérifiés dans un navigateur. Aucun résultat n'a été publié ni envoyé à un tiers.
