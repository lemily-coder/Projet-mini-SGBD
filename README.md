# Mini-SGBD Python — opérateurs, stockage, indexation

Projet Python fondé sur le sujet « Projet mini-SGBD — Des opérateurs relationnels aux accès disque indexés ».

## Prérequis
- Python 3.10 ou plus récent (aucune dépendance externe pour le moteur et les tests).
- Se placer dans le dossier `bd_py` après extraction de l'archive.

## Commandes PowerShell (Windows)
```powershell
# 1) Se placer dans le dossier du projet
cd .\bd_py

# 2) Lancer tous les tests automatisés
python -m unittest discover -s tests -v

# 3) Lancer la démonstration des opérateurs
python -m bd.main1

# 4) Refaire l'expérience des blocs (10 000 tuples)
python -m bd.experiences
```

Les tests doivent terminer par `OK`. Les expériences réécrivent `results/performances.csv` et créent `data/table_experience.bin`.

## Fonctionnalités obligatoires
1. `Projection` : projection d'attributs dans l'ordre demandé, doublons conservés.
2. `JointureDoubleBoucle` : équi-jointure gauche × droite, clés répétées prises en charge.
3. `TableDisque` et `FullScanDisque` : stockage binaire à largeur fixe et lecture séquentielle.
4. Tampon configurable et compteurs `next_calls`, `tuples_decoded`, `blocs_charges`.
5. `IndexHachage` : valeur d'attribut vers toutes les positions de tuples.
6. `JointureIndexee` : jointure par recherche dans l'index.

Format disque : entier signé sur 4 octets, little-endian. Pour A attributs, un tuple occupe `4*A` octets et le tuple numéro i commence à `i*4*A`. Le nombre d'attributs est fourni lors de l'ouverture de `TableDisque`.

## Extensions facultatives incluses
- `IndexBPlus` : arbre B+ en mémoire avec feuilles chaînées, recherche exacte, recherche par intervalle, sauvegarde et rechargement (`sauvegarder`, `charger`). La persistance utilise `pickle` : ne charger que des fichiers d'index de confiance.
- `JointureTriFusion` : jointure sort-merge. Pour rester simple, les deux flux sont matérialisés en mémoire et triés avant la fusion ; ce n'est pas un tri externe disque.
- `GestionnaireTampons` : cache de blocs partagé avec éviction LRU ou FIFO. Il peut être passé à `JointureIndexee` via `gestionnaire_tampons=`.
- `choisir_jointure` : optimiseur de règle limité à une jointure et à un index hash fourni. Il choisit l'indexation si l'attribut interne correspond, sinon la double boucle. Il ne parcourt pas un arbre arbitraire d'opérateurs et ne calcule pas de coût statistique.

## Utilisation rapide des extensions
```python
from bd import IndexBPlus, GestionnaireTampons, JointureTriFusion, choisir_jointure

# index B+ sur la colonne 0 d'une TableDisque
index_bplus = IndexBPlus(table_disque, attribut=0, ordre=16)
index_bplus.sauvegarder("data/index_bplus.pkl")
index_recharge = IndexBPlus.charger("data/index_bplus.pkl", table_disque)

# cache partagé pour les lectures indexées
cache = GestionnaireTampons(capacite=8, politique="LRU", taille_bloc=64)
# JointureIndexee(source_externe, index_hash, colonne_externe=0, gestionnaire_tampons=cache)

# optimiseur simple
plan = choisir_jointure(source_gauche, source_droite, 0, 0, index_droite=index_hash)
```

## Tests et périmètre
La suite couvre les opérateurs, les cas vides, doublons, clés absentes, réouverture, fichiers tronqués, tailles de blocs, jointure sort-merge, B+ tree et persistance, politiques de cache et choix de plan. Les compteurs de blocs représentent les rechargements logiques du tampon de `FullScanDisque`, pas les accès physiques réels du disque : le système d'exploitation peut mettre les données en cache.

## Utilisation d'une IA — à déclarer et adapter honnêtement
Une assistance IA a été utilisée pour proposer/écrire une partie du code, concevoir des tests, corriger des erreurs et rédiger une première version de la documentation. Les étudiants doivent relire, exécuter, comprendre et adapter le code, puis préciser dans leur compte-rendu la part réellement produite avec assistance et celle réalisée/validée par eux-mêmes. Ne présentez pas le code généré comme un travail entièrement personnel.
