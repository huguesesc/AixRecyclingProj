# Méthode v0.1 — 1er octobre 2026

## Périmètre et unité

Commune d'Aix-en-Provence, code INSEE **13001** (à ne pas confondre avec le code postal marseillais 13001). Contour téléchargé via API Découpage administratif. Le filtrage final est spatial ; le code INSEE sert de contrôle croisé.

PAV conservés dans la commune et une marge de 2 km. Réseau téléchargé sur le rectangle englobant cette marge. La limite communale décrit environ 187,575 km² dans la projection utilisée. Une grille régulière Lambert-93 de 100 m est ancrée sur les multiples de 100 m ; les centres à l'intérieur du contour sont retenus. Les polygones affichés sont découpés à la limite communale. Certaines très petites portions de frontière sans centre de cellule peuvent donc être omises.

100 m est un choix de prototype pour toute la commune. Il ne garantit pas une précision de 100 m sur l'accessibilité réelle. Une grille de 25–50 m et des origines aux entrées des bâtiments seront préférables pour le centre.

## Inventaire

La couche compilée du guide du tri contient plusieurs catégories. Seule `parametre0 = mdmp-2-0-point-dapport-volontaire-mamp` entre dans l'inventaire PAV. Les flux viennent de `parametre1` ; ils ne sont pas déduits des noms de rues.

Les enregistrements de conteneurs sont conservés. Pour le verre, les coordonnées exactement identiques sont regroupées comme une seule destination de calcul. Cela ne démontre pas qu'il s'agit de doublons administratifs : plusieurs conteneurs peuvent partager un emplacement. Les points proches mais non identiques ne sont pas fusionnés arbitrairement.

## Réseau et distances

1. Nœuds et voies OpenStreetMap archivés via Overpass. Les intersections sont celles des nœuds OSM partagés : aucune connexion automatique entre deux lignes qui se croisent, notamment sur un pont.
2. Exclusion des autoroutes, voies rapides, constructions, accès explicitement privés/interdits, surfaces piétonnes `area=yes` sans chemin linéaire exploitable et pistes cyclables sans autorisation piétonne explicite. Ce filtrage est conservateur et peut retirer des liaisons réellement praticables.
3. Les sens uniques automobiles ne sont pas imposés aux piétons ; `oneway:foot` est pris en compte. Les accès explicitement interdits sur les nœuds sont également exclus. Les horaires et restrictions conditionnelles ne sont pas modélisés ; leur présence est comptée.
4. Projection en Lambert-93. Longueurs horizontales en mètres ; pas de correction de pente ni de conversion en minutes.
5. Raccordement au segment retenu le plus proche. Projection orthogonale et découpage du segment au point projeté : le calcul ne force pas un détour jusqu'au nœud OSM existant le plus proche. Distance maximale de raccordement : 50 m, tant pour les cellules que pour les bornes.
6. Graphe orienté inversé, super-source vers les bornes, algorithme de Dijkstra. Le poids inclut les deux raccordements. Chaque cellule utilise la destination minimisant la distance sur ce graphe.
7. Si le centre est trop éloigné du réseau ou sans chemin vers une borne retenue : valeur manquante, jamais zéro. Une borne de verre, `pav129531`, est exclue du routage car son raccordement mesure environ 99,6 m.

## Ce qui reste approximatif

- Les raccordements de moins de 50 m peuvent traverser une clôture, un bâtiment ou un côté inaccessible de la rue. Une connexion courte n'est pas une preuve de passage possible.
- Certaines rues ordinaires sont présumées praticables à pied en l'absence d'interdiction OSM ; cela ne prouve pas l'existence d'un trottoir sûr.
- Les barrières sans interdiction d'accès explicite, les horaires, marches, fermetures temporaires, pentes et besoins PMR ne sont pas évalués.
- Une marge finie peut manquer une meilleure destination ou un détour extérieur. Les cellules dont la distance calculée dépasse la distance géométrique à la limite de la marge portent une réserve. Cette réserve est un signal conservateur, pas une preuve d'erreur.
- Une réserve supplémentaire signale les cellules où la borne non raccordée pourrait, selon la borne inférieure géométrique, être plus proche.
- L'absence d'une réserve spécifique ne certifie pas le trajet.

## Lecture et seuils

Classes : <100, 100–250, 250–500, 500–750, 750–1 000, 1 000–2 000, ≥2 000 m. Ce sont des classes de visualisation, **pas des seuils démontrés de renoncement au tri**. Aucun lissage ne comble les zones non calculées.

Les statistiques de distance sont des statistiques de **centres de cellules calculables**. Elles ne décrivent pas les habitants, les logements ou les ménages. Ne pas convertir leur répartition en proportion de population.

## Vérification

Contrôle des identifiants, concordance géométrie/code INSEE, projection Lambert-93 par formule indépendante et aller-retour, validité des polygones, maintien des valeurs manquantes, distance réseau supérieure ou égale à la distance directe, présence des bibliothèques locales, intégrité SHA-256 des sources et syntaxe JavaScript. Aperçu statique inspecté. Aucune validation de terrain, aucun contrôle des interactions dans un navigateur disponible.

Références techniques : [API Communes](https://geo.api.gouv.fr/decoupage-administratif/communes), [Overpass QL](https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL), [accès piéton OSM](https://wiki.openstreetmap.org/wiki/Key:foot), [projection Lambert conique conforme — PROJ](https://proj.org/en/stable/operations/projections/lcc.html), [paramètres EPSG:2154](https://epsg.io/2154).
