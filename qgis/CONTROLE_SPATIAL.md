# Contrôle spatial de la reproduction v0.1

Contrôle du 01/10/2026 sur le GeoPackage livré. Les deux PNG ont été inspectés. **Ce n’est ni un contrôle dans QGIS, indisponible, ni une validation terrain.** Aucune coordonnée, restriction ou distance de trajet n’a été modifiée.

## Sélection et observations

Trois statuts examinés au centre (rayon de 2 km autour de 5,4474° E / 43,5298° N) et hors de ce rayon. Au centre, choix de la cellule de chaque statut la plus proche du repère. En périphérie, choix d’un cas extrême : plus grande distance calculée ou plus grand raccordement selon le statut. Deux cas supplémentaires portent les réserves. La sélection vise le diagnostic, pas la représentativité. Identifiants et valeurs complètes : [echantillon.csv](qa/echantillon.csv).

| Cas / centre de cellule | Distance aller | Raccordement | Observation |
|---|---:|---:|---|
| C01 — `897850_6273150` | 471,9 m | 5,5 m | Centre, près de la rue de la Verrerie et du Forum des Cardeurs. Réseau dense visible ; raccordement court, sans preuve de passage effectif. |
| C02 — `898550_6273150` | Non calculée | 55,8 m | Centre. Des voies de service sont visibles plus près, dont la voie OSM 173182920 à environ 23,9 m dans le fond simplifié ; elle porte `access=private` et est rejetée. Le réseau retenu est au-delà de 50 m. Augmenter le seuil masquerait ce choix sans valider l’accès. |
| C03 — `897650_6273750` | Non calculée | 21,0 m | Centre. Le segment retenu appartient à une composante de **5 nœuds et aucune destination verre**. Des voies privées proches sont rejetées. La proximité de rues et de bornes sur la carte ne suffit pas à créer une connexion dans le graphe. |
| C04 — `884050_6267550` | 4 817,7 m | 7,8 m | Périphérie ouest. Chemins retenus, grande distance estimée malgré un raccordement court. Réserve de marge activée ; des destinations extérieures pourraient réduire le résultat. La praticabilité du chemin n’est pas établie. |
| C05 — `892850_6280750` | Non calculée | 562,9 m | Périphérie nord. Grande zone grise entre les lignes retenues. Aucun objet de fond n’intersecte le carré de 200 m autour du centre. Cette lacune du réseau archivé ne prouve pas l’absence de passage physique. |
| C06 — `890850_6270550` | Non calculée | 49,7 m | Périphérie. Raccordement sous le seuil mais composante de **233 nœuds sans destination verre**. Le passage sous 50 m ne garantit donc pas un calcul disponible. |
| C07 — `886350_6263550` | 3 125,9 m | 16,2 m | Bord sud de la commune. Polygones découpés au contour et chemins extérieurs visibles. Réserve de marge conservée ; le trait communal n’est pas une barrière piétonne du modèle. |
| C08 — `891850_6278650` | 1 083,2 m | 32,8 m | Réserve liée à la borne exclue. La distance affichée utilise uniquement les destinations retenues. Une meilleure desserte par la borne écartée reste possible, non démontrée. |

Les composantes ont été calculées **sans les sens de circulation**, sur les extrémités des segments physiques. L’absence de toute destination dans cette composante suffit à expliquer les deux cas sans trajet ; cela n’est pas une validation générale des distances ou du graphe orienté. Les 342 destinations de la composante principale ne sont pas les 349 destinations totales : d’autres composantes contiennent des bornes.

## Borne `pav129531`

La borne reste à sa position source. Son raccordement au réseau retenu mesure **99,5769157568 m**, au-delà du seuil de 50 m. Elle est représentée par une étoile magenta et un raccordement distinct, et demeure exclue des destinations. Le trait de connexion est géométrique ; il ne décrit pas un itinéraire autorisé. **215 cellules** conservent la réserve selon laquelle cette borne pourrait améliorer leur résultat. Rien ici ne justifie de déplacer la borne ou de la raccorder automatiquement.

## Fidélité et points d’attention

- Les 8 436 valeurs indisponibles restent grises et `NULL`. Les 7 969 dépassements de raccordement et les 467 absences de trajet sont inspectables séparément.
- Les classes utilisent la distance non arrondie. Dix cellules seraient mal classées en utilisant la valeur arrondie de présentation ; leurs identifiants sont listés dans [build_summary.json](qa/build_summary.json).
- Le fond de voies est simplifié pour le repérage ; ses distances peuvent différer légèrement du réseau exact. Les distances de raccordement proviennent du réseau exact.
- Les petites portions du contour sans centre de grille restent sans polygone : la couverture visuelle n’a pas été comblée.
- Aucun lissage, seuil modifié, ajout de connexion ou correction arbitraire. Les observations appellent une vérification des accès et de l’inventaire avant toute version méthodologique améliorée.

Preuves calculées : [spatial_diagnostics.json](qa/spatial_diagnostics.json). Illustration : [controle_spatial.png](controle_spatial.png). Dans QGIS, les couches « Échantillon de contrôle spatial » et « Raccordements des cas de contrôle » permettent de retrouver ces cas ; leur manipulation reste à tester nativement.
