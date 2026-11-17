# Registre des sources — extraction du 1er octobre 2026

| Source | Usage | Fichier archivé | Réserve |
|---|---|---|---|
| [Guide officiel AMP](https://ampmetropole.fr/mes-demarches/guide-du-tri/) et [application intégrée](https://data.ampmetropole.fr/pages/guide_du_tri/) | Découverte de la couche réellement utilisée | Configuration lue, jeton non archivé | La page contient sa configuration d'accès publique |
| Couche `mdmp-2-0-compilation-de-l-ensemble-des-poi`, [métadonnées API](https://data.ampmetropole.fr/api/explore/v2.1/catalog/datasets/mdmp-2-0-compilation-de-l-ensemble-des-poi) | Coordonnées, flux, adresses des PAV | `poi_all.json`, `poi_metadata.json` | Accès direct sans configuration du guide susceptible d'échouer ; licence non renseignée |
| [API Découpage administratif, Aix](https://geo.api.gouv.fr/communes/13001?geometry=contour&format=geojson) | Contour communal, code INSEE | `aix_boundary.geojson` | Millésime géométrique non fourni dans cette réponse |
| [OpenStreetMap via Overpass](https://overpass-api.de/api/interpreter) | Voies et nœuds du réseau | `osm_network.json`, `osm_query.overpassql`, `osm_manifest.json` | ODbL ; accès piéton dépendant de la complétude des tags |
| Mémo local `2026_2.3_07_r3flexe_flyer_memo-tri-appli_web.pdf` | Vérification de la séparation verre / emballages-papiers | Fichier utilisateur conservé | Mentions d'édition juillet 2026 ; ce n'est pas un inventaire géographique |

## Fraîcheur des PAV

Le traitement du jeu est daté du 1er octobre 2026, mais les fiches ont des dates de mise à jour distinctes, dont beaucoup au 22 décembre 2025. **Traitement quotidien ne signifie pas contrôle quotidien de chaque borne.** Aucun champ inspecté ne certifie son état de fonctionnement à l'instant de l'extraction.

## Accès et réutilisation

Le guide destiné au public emploie une clé intégrée pour lire la couche compilée. Le script ne l'utilise que pour cette couche et ne l'enregistre pas. La référence `mdmp-2-0-point-dapport-volontaire-mamp` est ici aussi une valeur de catégorie ; son échec en accès direct ne prouve pas l'absence des PAV.

Les champs `license` et `license_url` de la couche compilée sont vides ; les métadonnées comportent la mention « Accès restreint groupe fermé - Publié ». Ces éléments ne suffisent pas à déterminer les droits de republication. Le résultat reste local ; clarification nécessaire avant diffusion publique du jeu ou de la carte. La clé n'est jamais intégrée à l'HTML.

Les réponses brutes sont conservées sans correction. Les exports nettoyés sont séparés. Aucun appel à un service de routage externe ne transmet les origines de calcul : le routage est entièrement local.
