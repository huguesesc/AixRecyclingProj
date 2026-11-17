# Aix — reproduction du prototype d’accès au verre dans QGIS

Livraison du **1er octobre 2026**. Le paquet reprend les données et les résultats de la méthode v0.1. Il améliore leur consultation dans un SIG, **pas leur précision scientifique**. Aucun seuil, accès, point de collecte ou trajet n’a été corrigé.

**État au 11 octobre 2026 :** projet finalisé, enregistré, rouvert et rendu avec QGIS 4.2.3. Les 21 couches sont valides, leurs effectifs sont contrôlés avec le fournisseur natif et le CRS est EPSG:2154. La capture fournie par l’utilisateur confirme également son ouverture dans QGIS Desktop. Les erreurs initiales de DLL sont historiques ; aucune protection Windows n’a été modifiée par les scripts.

La présentation est améliorée : commune entière au démarrage, longues décorations superposées désactivées, mise en page native avec légende [aperçu](apercu_baseline_legende.png). Les données v0.1 et les classes restent inchangées. La version démographique est un projet **distinct**, expliqué dans [v02/README_QGIS_V02.md](v02/README_QGIS_V02.md).

## Ouvrir et déplacer le paquet

1. Placer `aix_recycling_access.qgz` et `aix_recycling_access.gpkg` **dans le même dossier**, puis ouvrir le QGZ dans QGIS. Le QGS décompressé fourni est une copie lisible du même projet ; il n’est pas nécessaire à l’ouverture du QGZ.
2. Garder au minimum ces deux fichiers ensemble lors d’un déplacement. Toutes les sources sont relatives : `./aix_recycling_access.gpkg|layername=…`. Aucune tuile, clé API ou connexion réseau n’est nécessaire.
3. La vue initiale couvre la commune. Les signets de projet **Commune entière** et **Centre d’Aix** sont définis. Le CRS du projet et des 11 tables spatiales est **RGF93 / Lambert-93, EPSG:2154**, unité mètre.
4. Les couches sont configurées en lecture seule. Utiliser **Identifier les entités** et la table attributaire pour consulter les données ; les infobulles sont configurées ; leur interaction manuelle reste à vérifier.

Les PNG [aperçu principal](apercu_accessibilite.png) et [contrôle spatial](controle_spatial.png) sont consultables sans QGIS. Ils sont produits avec Matplotlib **depuis le GeoPackage livré**. Ils ne prouvent pas que le projet QGIS se rend correctement.

## Couches à afficher

| Groupe | Contenu et usage |
|---|---|
| territoire | Limite communale visible ; marge de recherche de 2 km désactivée initialement. |
| réseau et repères | Rues et chemins locaux visibles en gris fin. Activer les segments de calcul pour inspecter le support du routage ; activer les voies rejetées pour examiner le filtrage. |
| collecte par flux | Verre visible ; emballages/papiers, biodéchets, OM et textile activables séparément, avec couleurs et formes distinctes. Les fiches couvrent Aix **et la marge de 2 km**. Filtrer `inside_aix = 1` pour les seuls points de la commune. |
| accessibilité au verre | Conserver ensemble la distance calculée et le calcul indisponible gris. Déplier la couche des distances pour voir les sept classes. |
| contrôle qualité | Deux causes d’absence de calcul, deux réserves, borne exclue et raccordement, huit cas de contrôle et leurs raccordements, centres de grille. Les couches de réserve sont des contours, à superposer aux résultats. |

Le réseau de calcul contient **318 941 segments physiques**, reconstruits avec les règles exactes de `scripts/build_baseline.py`, les restrictions aux nœuds et les sens `oneway:foot`. Les champs `node_a`, `node_b`, `allow_ab`, `allow_ba`, `osm_way_ids` conservent la traçabilité. Ce support géométrique ne contient pas tous les nœuds virtuels de raccordement ni les 660 160 arcs orientés du graphe final : **ce n’est pas un export prêt à relancer Dijkstra tel quel**.

Les **49 142 voies de repère** réutilisent les coordonnées arrondies et la simplification du fond HTML local. Elles incluent des voies impropres au routage piéton : leur présence sur la carte ne prouve pas l’accès. `way_predicate = 1` valide seulement le filtre appliqué à la voie ; certains segments peuvent encore être exclus par les restrictions aux nœuds. Les 5 177 voies affichables rejetées ne couvrent pas les objets `area=yes`, constructions ou projets absents de ce fond.

## Couleurs et valeurs

La carte est une **surface de distances aller estimées**, comprenant les raccordements aux deux extrémités. Il n’y a ni densité de points, ni lissage, ni conversion en temps.

| Intervalle exact en mètres | Couleur | Cellules |
|---|---|---:|
| [0, 100[ | Jaune pâle `#ffffcc` | 278 |
| [100, 250[ | Vert clair `#c7e9b4` | 1 016 |
| [250, 500[ | Vert d’eau `#7fcdbb` | 1 487 |
| [500, 750[ | Turquoise `#41b6c4` | 1 088 |
| [750, 1 000[ | Bleu clair `#1d91c0` | 1 078 |
| [1 000, 2 000[ | Bleu `#225ea8` | 2 955 |
| ≥ 2 000 | Bleu foncé `#0c2c84` | 2 421 |
| Non calculé | Gris `#b8b8b8` | 8 436 |

Les couleurs reposent sur `class_code`, vérifié contre les classes originales et la distance complète `network_m`. **Ne pas reclasser `distance_m`**, qui est arrondi : cela changerait la classe de dix cellules proches d’un seuil. Les valeurs manquantes sont des `NULL`, jamais zéro ni une distance élevée.

La grille a un pas de 100 m, avec 18 759 centres retenus. Les polygones sont découpés au contour communal ; les petites portions de frontière sans centre retenu peuvent rester hors grille. Le pas n’est pas une garantie de précision géographique ou comportementale.

## Champs à consulter

| Couche / champs | Sens |
|---|---|
| `grille_verre` / `grid_id` | Identifiant original du centre, repris dans le CSV source. |
| `network_m`, `distance_m` | Distance non arrondie en mètres / présentation arrondie ; `NULL` si indisponible. |
| `aerial_exact_m`, `aerial_m` | Distance directe de référence, complète / arrondie. Ce ne sont pas des trajets praticables. |
| `snap_m` | Distance géométrique au segment retenu le plus proche, pas une validation du passage. |
| `status` | `ok` ; `snap_over_50m` ; `no_route_to_retained_glass`. |
| `boundary_uncertain` | 1 : une destination ou un détour hors marge pourrait améliorer le résultat. |
| `omitted_site_uncertain` | 1 : une borne exclue pourrait être plus proche selon une borne inférieure géométrique. |
| `reserve`, `classe`, `color` | Libellés et couleur du prototype conservés. |
| `collecte` / `id`, `stream`, `address`, `source_date` | Identité, flux, adresse et date de fiche AMP conservés ; une date de fiche ne certifie pas une vérification terrain. |
| `sites_verre` / `member_ids`, `containers` | Regroupement des coordonnées exactement identiques pour le routage, sans suppression des fiches de collecte originales. |
| `sites_verre` / `routing_included` | 1 si raccordement ≤ 50 m ; la borne `pav129531` est exclue à 99,5769 m. |

## Contrôles exécutés

Résultats détaillés : [validation.json](qa/validation.json), [build_summary.json](qa/build_summary.json), [inventaire des couches](layer_inventory.json), [diagnostic spatial](CONTROLE_SPATIAL.md).

- 258 fiches verre et 257 coordonnées distinctes dans Aix ; 350 sites distincts avec la marge ; 349 retenus pour le routage, dont 256 dans Aix.
- 18 759 cellules, dont **10 323 calculées, 7 969 trop éloignées du réseau et 467 sans trajet** ; 893 réserves de marge et 215 réserves liées à une borne exclue.
- Comparaison exhaustive des valeurs, statuts, classes, réserves et géométries de grille avec le CSV et le GeoJSON d’origine. Identifiants, dates, flux et coordonnées des 839 fiches de collecte comparés à la source.
- Géométries valides et non vides, CRS et effectifs des 11 tables, intégrité SQLite et références GeoPackage. Projection de contrôle GDAL comparée à la formule du prototype : écart maximal inférieur à 0,000001 m sur les quatre points testés. Le précédent libellé « 12 tables » était une erreur documentaire ; le validateur calcule désormais ce nombre.
- Reconstruction des raccordements des 350 sites et huit cellules : écart maximal inférieur à 0,000001 m avec les valeurs archivées. Aucune distance de trajet recalculée ou remplacée.
- Archive QGZ/XML, chemins relatifs, tables et filtres, classes et signets contrôlés structurellement. **Copie réelle du couple QGZ/GeoPackage dans un autre dossier**, puis ouverture de toutes ses sources avec GDAL. Aucun fournisseur de tuiles.
- 42 fichiers originaux inchangés, contrôlés par SHA-256. Aucun retéléchargement des données ; prototype conservé.
- Inspection des deux PNG ; contrôle de huit cas et de la borne exclue. Cette sélection diagnostique n’est pas un échantillon statistiquement représentatif.

**Recette actualisée le 11 octobre :** validation complète Fiona/SQLite/GDAL réexécutée avec succès ; 42 fichiers originaux inchangés. Le projet enregistré par PyQGIS est rouvert nativement : 21 couches valides, effectifs et filtres conformes, CRS et deux signets vérifiés. Voir [validation.json](qa/validation.json) et [recette native des deux versions](v02/qa/native_validation.json). Les rapports de blocage du début de journée sont conservés à titre historique.

Une mise en page native « Baseline v0.1 — export » est stockée dans le projet. Son PNG final a été inspecté, ainsi que les trois exports v0.2. Les interactions détaillées des infobulles et des outils de mise en page n’ont pas été exercées manuellement. **La validation terrain reste non exécutée.** Les neuf vérifications préparées sont dans [le guide terrain](v02/FIELD_GUIDE.md).

## Sources et limites

Sources archivées le **01/10/2026** : couche compilée utilisée par le [guide du tri AMP](https://ampmetropole.fr/mes-demarches/guide-du-tri/), contour [API Découpage administratif, commune INSEE 13001](https://geo.api.gouv.fr/communes/13001?geometry=contour&format=geojson), réseau OpenStreetMap via Overpass (état de base 09:06:03 UTC). Les manifestes et empreintes restent dans `../data/raw/` ; une copie des références est dans [provenance.json](provenance.json). La page [Propreté d’Aix](https://www.aixenprovence.fr/Proprete) est une source de contexte, pas l’inventaire géolocalisé utilisé.

© contributeurs OpenStreetMap, licence ODbL pour les données OSM. **Licence de la couche compilée AMP à clarifier : paquet destiné au travail local, non publié.** Ne pas déduire de l’accès public de la carte un droit de redistribution de toute la couche compilée.

Les distances sont expérimentales : inventaire de bornes et raccordements non validés sur le terrain, restrictions conditionnelles non modélisées, pas de pente, d’horaires, de sécurité piétonne ou de PMR. Les restrictions OSM retenues peuvent couper des passages réellement utilisables, et les raccordements autorisés géométriquement peuvent traverser un obstacle. Les réserves sont des alertes, pas des preuves d’erreur ; leur absence ne certifie pas un trajet.

**Aucune pondération démographique.** Les 55 % de centres calculables ne représentent pas 55 % des habitants. Les points OM ne constituent pas un inventaire exhaustif du service résiduel. Le nombre de bornes ne permet pas, seul, de comparer la desserte des flux. Aucun tonnage ni comportement de tri n’est estimé.

## Reconstruire

La consultation nécessite les deux fichiers GIS conservés ensemble. La reconstruction nécessite le dépôt et ses archives. Depuis la racine, dans PowerShell :

```powershell
$env:PYTHONIOENCODING = 'utf-8'
.venv\Scripts\python.exe -B qgis/build_package.py
$env:QT_QPA_PLATFORM = 'windows'
& 'C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat' -B qgis/finalize_native.py
& 'C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat' -B scripts/v02/build_qgis.py --baseline-only
.venv\Scripts\python.exe -B qgis/validate_package.py
& 'C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat' -B qgis/native_check.py
```

`write_project.py` produit un brouillon XML. **`finalize_native.py` est nécessaire** pour finaliser la sérialisation QGIS, les filtres et le CRS ; ne pas livrer seulement le brouillon. Le constructeur natif avec `--baseline-only` améliore uniquement la présentation du projet baseline et exporte sa légende. Les scripts originaux de calcul restent inchangés. La reconstruction v0.2 est documentée séparément dans [son README](v02/README_QGIS_V02.md).
