# Aix — première carte d'accessibilité au verre

**1er octobre 2026 · Prototype local · Résultats descriptifs, sans validation terrain.**

## Résultat

La base utilisée par le guide du tri métropolitain a été récupérée, archivée et filtrée sur Aix. Une première carte représente la distance estimée à pied jusqu'au verre, sur une grille de 100 m, en utilisant les rues et chemins OpenStreetMap retenus comme praticables à pied.

[Ouvrir la carte interactive](carte_acces_verre.html) · [Voir l'aperçu de contrôle](qa/carte_verre_controle.png)

**Correctif d'affichage du 1er octobre 2026 :** après signalement d'un fond de carte renvoyant des tuiles « 403 Access blocked », suppression complète des appels au serveur de tuiles OSM. La carte utilise désormais les géométries de rues et chemins de l'instantané local comme fond vectoriel, avec noms au survol. Les distances et les points de collecte n'ont pas changé. Le fond sert de repère : toutes ses voies ne font pas partie du graphe piéton retenu. Aucune tentative de contournement du blocage du serveur n'est utilisée. La vérification interactive dans un navigateur reste indisponible.

## Inventaire mesuré

| Flux dans la commune | Enregistrements de PAV |
|---|---:|
| Verre | 258 |
| Emballages et papiers / Biflux | 253 |
| Biodéchets | 106 |
| Ordures ménagères | 39 |
| Textiles | 14 |

Les 258 enregistrements verre correspondent à **257 coordonnées distinctes**. Deux enregistrements partagent exactement leur position ; cela peut représenter deux conteneurs au même site, pas nécessairement une erreur. Le calcul ne compte cette position qu'une fois.

Une marge de 2 km autour d'Aix ajoute 93 sites verre, soit **350 destinations distinctes**. Sur ces 350 sites, 349 sont raccordés au réseau selon le seuil retenu. Un site situé dans Aix (`pav129531`, adresse source « FABRIK TEMPLIER ») est à 99,6 m du segment retenu le plus proche et reste exclu du routage. Son adresse et ses coordonnées sont conservées dans l'audit.

## Calcul territorial

| État | Centres de cellules |
|---|---:|
| Distance calculée | 10 323 |
| Réseau retenu à plus de 50 m | 7 969 |
| Pas de trajet vers une destination retenue | 467 |
| Total | 18 759 |

Environ **55 % des centres de cellules** ont une distance calculée. Les autres restent gris. Ce résultat ne signifie absolument pas que 45 % des habitants n'ont pas accès au tri. La commune inclut des espaces non résidentiels et le réseau peut être incomplet ou filtré trop sévèrement.

Le modèle estime une **distance aller**, pas un temps de marche ni un aller-retour. Les raccordements directs aux segments sont limités à 50 m, mais leur franchissabilité n'est pas validée. Le plus proche segment peut aussi être une composante isolée alors qu'un autre segment voisin permettrait un trajet : la case reste alors non calculée dans cette version.

Des réserves sont visibles au survol lorsqu'un site extérieur à la marge, ou la borne exclue, pourrait être plus proche. Le fichier `baseline_summary.json` contient les nombres de cellules concernées. Ces indicateurs sont conservateurs et ne mesurent pas la fréquence réelle des erreurs.

## Ce qui a été vérifié

- Concordance de l'appartenance spatiale et du code INSEE pour les PAV retenus : aucun désaccord détecté.
- Identifiants de grille uniques et polygones valides.
- Valeurs manquantes conservées, sans conversion en zéro.
- Toutes les distances réseau calculées sont au moins égales à la distance directe vers le point verre le plus proche.
- Projection Lambert-93 confrontée à une formulation indépendante et vérification aller-retour.
- Intégrité des fichiers bruts par SHA-256.
- Bibliothèques de la carte copiées localement ; absence de jeton dans l'HTML.
- Aperçu statique inspecté ; syntaxe JavaScript vérifiée séparément.

**Contrôle non réalisé :** interactions et rendu de l'HTML dans un navigateur, car aucun navigateur n'est disponible dans l'outil de contrôle de cette session. Ce n'est pas une validation terrain.

## Conclusions permises

La disponibilité des coordonnées et d'un réseau exploitable est désormais démontrée pour un prototype. Il n'est plus nécessaire de recopier manuellement les bornes depuis la carte officielle.

En revanche, la carte ne démontre ni une insuffisance du service municipal, ni l'effet de la distance sur le tri. Les chiffres du verre et des emballages ne prouvent pas une desserte équivalente : capacités, logements desservis et porte-à-porte ne sont pas couverts par cet inventaire.

Le prochain gain analytique est d'ajouter la **population et des origines résidentielles fiables**, puis de vérifier les trajets sur un échantillon. Une carte pondérée par les habitants permettra ensuite de calculer des parts à moins de 250, 500 ou 750 m, en gardant les cas non calculables dans le bilan.

## Livraison et sources

Scripts d'acquisition, calcul et contrôle : `scripts/`. Données brutes et manifests : `data/raw/`. Exports CSV/GeoJSON : `data/processed/`. Méthode, dictionnaire et registre des lacunes : `docs/`.

Sources principales : [guide AMP](https://ampmetropole.fr/mes-demarches/guide-du-tri/), [application géographique](https://data.ampmetropole.fr/pages/guide_du_tri/), [API Communes](https://geo.api.gouv.fr/decoupage-administratif/communes), [OpenStreetMap / Overpass](https://wiki.openstreetmap.org/wiki/Overpass_API).

La licence de la couche compilée du guide n'est pas renseignée. Aucun résultat n'a été publié et aucun service municipal n'a été contacté. Le registre des sources conserve cette incertitude pour la préparation d'une éventuelle diffusion.
