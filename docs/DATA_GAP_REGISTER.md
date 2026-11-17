# Données manquantes et prochaines étapes

| Priorité | Lacune | Conséquence | Prochaine action |
|---|---|---|---|
| P0 | Validation terrain des PAV et des raccordements | Carte encore expérimentale | Vérifier un échantillon incluant centre, périphérie, coordonnées partagées, distances élevées et `pav129531` |
| P0 | Population spatialisée | Impossible de chiffrer les habitants bien ou mal desservis | Acquérir un carroyage INSEE et ses métadonnées ; conserver millésime, valeurs masquées/imputées et méthode de pondération |
| P0 | Entrées des bâtiments / origines résidentielles | Une grille surfacique inclut champs, forêts, bâtiments et propriétés privées | Ajouter des origines résidentielles ; ne pas déduire les habitants des surfaces bâties sans méthode explicite |
| P1 | Complétude de l'inventaire municipal | Bornes absentes/déplacées possibles | Comparer les zones connues et obtenir une confirmation du périmètre auprès du service compétent, sans contact automatique |
| P1 | Réseau et restrictions d'accès | Faux raccordements / faux détours possibles | Examiner les trajets extrêmes, passages privés, portes, traversées et zones piétonnes ; tester les seuils de raccordement |
| P1 | Droits de réutilisation de la couche compilée | Publication publique non préparée | Chercher une version explicitement ouverte ou clarifier la licence |
| P1 | Collecte des emballages en porte-à-porte et bacs résidentiels | Distance aux PAV jaunes seule non représentative du service | Documenter secteurs, modalités et équipement des logements avant interprétation comparative |
| P1 | Ordures résiduelles : inventaire incomplet | Impossible de mesurer la friction relative verre moins résiduel | Ne pas utiliser les 39 points OM comme inventaire de tous les accès aux déchets résiduels |
| P2 | Capacité, remplissage, pannes, horaires et accessibilité PMR | Proximité physique ≠ accessibilité pratique | Ajouter les informations opérationnelles si disponibles |
| P2 | Réponse comportementale locale et tonnages | Aucune estimation causale de mauvais tri | Revue de littérature puis recherche de tonnages et variations historiques |

## Prochain jalon recommandé

Passer de la grille de territoire à une **carte d'accessibilité des habitants**, avec pondération démographique documentée, puis calculer parts à moins de 250/500/750 m. Ces seuils seront descriptifs. Conserver une catégorie population dont l'accès n'est pas calculable au lieu de l'exclure silencieusement du dénominateur.

Le prototype actuel ne permet ni d'affirmer que les biodéchets sont mieux desservis, ni de déduire des tonnes de verre perdues, ni de recommander de nouveaux emplacements de bornes.
