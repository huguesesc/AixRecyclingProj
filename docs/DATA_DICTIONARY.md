# Dictionnaire v0.1

## PAV — CSV et GeoJSON

Un enregistrement par identifiant source et flux, dans Aix ou à moins de 2 km de sa limite.

| Champ | Définition |
|---|---|
| id | Identifiant du conteneur/POI source ; pas un identifiant de ménage |
| stream | Flux déclaré : Verre, Biflux, Biodechets, OM, Textile, etc. |
| lon, lat | Coordonnées géographiques de la source, degrés |
| x, y | Coordonnées projetées Lambert-93, mètres, dans le CSV |
| address, commune | Adresse et commune déclarées, non corrigées manuellement |
| source_date | Champ `datemaj` de la fiche ; pas une date de contrôle terrain certifiée |
| inside_aix | Inclusion géométrique dans le contour de la commune |
| declared_aix | Présence du code INSEE 13001 dans la source |

## Audit des sites verre

| Champ additionnel | Définition |
|---|---|
| member_ids | Identifiants partageant exactement les mêmes coordonnées |
| containers | Nombre d'enregistrements regroupés à ces coordonnées |
| snap_m | Distance géométrique de raccordement au segment piéton retenu le plus proche |

## Grille verre 100 m

| Champ | Définition |
|---|---|
| grid_id | Identifiant formé des coordonnées du centre, sur grille ancrée Lambert-93 |
| x, y, lon, lat | Coordonnées du centre |
| snap_m | Longueur du raccordement direct au segment retenu le plus proche |
| aerial_m | Distance directe au site verre le plus proche, y compris les sites non raccordés |
| network_m | Distance minimale via le réseau et ses raccordements ; vide si non calculable |
| status | `ok`, `snap_over_50m`, `no_route_to_retained_glass` |
| boundary_uncertain | Un point hors marge ne peut être écarté comme meilleure destination |
| omitted_site_uncertain | La borne exclue du routage pourrait être une meilleure destination |

Dans le GeoJSON cartographique, `distance_m` et `aerial_m` sont arrondis au mètre ; `classe`, `color` et `reserve` sont des attributs d'affichage. Les CSV conservent les valeurs non arrondies. Le champ de couleur ne constitue pas un indicateur de qualité de service.

## Provenance

`data/raw/source_manifest.json` et `data/raw/osm_manifest.json` conservent URL sans jeton, horodatage UTC et SHA-256. `poi_metadata.json` conserve les métadonnées du jeu. Le code et les paramètres du calcul sont dans `scripts/`.
