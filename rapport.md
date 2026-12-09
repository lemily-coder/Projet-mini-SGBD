# Compte-rendu — Mini-SGBD Python

## 1. Objectif et architecture
Le projet complète un moteur de requêtes construit autour de l'interface `Operateur` et du protocole `open()`, `next()`, `close()`. Les opérateurs communiquent par flux de tuples et ne dépendent pas du stockage concret de leur source.

## 2. Opérateurs relationnels
`Projection` consomme les tuples de sa source et construit un tuple contenant les attributs demandés dans l'ordre fourni. Les doublons sont conservés : aucune opération DISTINCT n'est effectuée. `FiltreEgalite` ne transmet que les tuples dont l'attribut ciblé est égal à la constante.

`JointureDoubleBoucle` parcourt la relation gauche et relance le scan droit pour chaque tuple gauche. Elle concatène les attributs gauche puis droite. Pour Ng tuples à gauche et Nd à droite, le nombre de comparaisons est de l'ordre de Ng×Nd.

## 3. Stockage disque
`TableDisque` stocke les attributs comme entiers signés de 4 octets en little-endian. Pour A attributs, la taille d'un tuple est 4A octets et l'offset du tuple i est i×4A. Le nombre d'attributs est fourni comme métadonnée à l'ouverture. `FullScanDisque` lit des groupes de tuples dans un tampon puis les restitue un par un.

## 4. Compteurs et expérience
- `next_calls` compte toutes les demandes du consommateur, y compris celle qui renvoie `None` en fin de flux.
- `tuples_decoded` compte les tuples reconstruits depuis les octets du fichier.
- `blocs_charges` compte les remplissages non vides du tampon de l'opérateur, et non les accès physiques au disque.

Pour N=10 000 tuples et une capacité B, le nombre de blocs attendu est ceil(N/B). Les valeurs attendues sont 10 000, 1 000, 100 et 20 pour B=1, 10, 100 et 500. Exécuter `python -m bd.experiences` pour produire les mesures de la machine dans `results/performances.csv`. Les temps varient selon le système, le cache et la charge ; ils ne doivent pas être interprétés comme des mesures physiques d'E/S.

## 5. Indexation et jointure indexée
`IndexHachage` associe une clé à la liste de numéros de tuples correspondants. Il est construit par un parcours de la table. `JointureIndexee` parcourt la relation externe, sonde l'index pour chaque clé puis relit les tuples internes correspondants. La construction de l'index a un coût qui doit être pris en compte ; l'index est surtout utile lorsqu'il est réutilisé ou évite de nombreux parcours internes.

## 6. Extensions facultatives
- `IndexBPlus` : arbre B+ simplifié avec feuilles chaînées, recherche exacte, intervalle et persistance locale.
- `JointureTriFusion` : tri des deux relations en mémoire puis fusion des groupes de clés égales. Les index ne sont pas indispensables, mais ce prototype matérialise les entrées en mémoire ; il ne réalise pas de tri externe.
- `GestionnaireTampons` : cache partagé de blocs avec remplacement LRU ou FIFO, utilisable par la jointure indexée.
- `choisir_jointure` : règle locale choisissant la jointure indexée si l'index fourni correspond à la colonne interne, sinon la double boucle. Ce n'est pas un optimiseur général ni un estimateur de coût.

## 7. Validation
La suite automatisée est lancée avec `python -m unittest discover -s tests -v`. Elle vérifie les résultats attendus, les doublons, les clés absentes, les tables vides, la réouverture, les erreurs de format, les compteurs, les extensions et la persistance.

## 8. Limites
Le format disque ne gère que les entiers de 4 octets et nécessite de connaître le nombre d'attributs. L'index hash et le B+ tree sont en mémoire (la sauvegarde B+ est un fichier sérialisé local). Le sort-merge trie en mémoire. Le gestionnaire de tampons est une simulation logicielle des blocs et ne contrôle pas le cache du système d'exploitation. L'optimiseur ne traite qu'un cas simple.

## 9. Déclaration de l'assistance IA
Une assistance IA a contribué à la génération/structuration d'une partie du code, à la proposition de tests, au débogage et à la rédaction initiale. Avant remise, les auteurs doivent indiquer précisément les portions générées, celles comprises/modifiées/testées par eux, et la proportion estimée de chaque contribution. Ils doivent pouvoir expliquer les méthodes et résultats présentés.
