"""Demonstration des opérateurs mémoire, disque, index et jointures."""
import os
import tempfile

from .filtre_egalite import FiltreEgalite
from .full_scan_table_memoire import FullScanTableMemoire
from .full_scan_disque import FullScanDisque
from .index_hachage import IndexHachage
from .jointure_double_boucle import JointureDoubleBoucle
from .jointure_indexee import JointureIndexee
from .projection import Projection
from .table_disque import TableDisque
from .table_memoire import TableMemoire
from .tuple import Tuple


def afficher(requete, limite=None):
    requete.open()
    compteur = 0
    try:
        while (resultat := requete.next()) is not None:
            print(resultat)
            compteur += 1
            if limite is not None and compteur >= limite:
                break
    finally:
        requete.close()
    print(f"({compteur} tuple(s) affiché(s))")


def main() -> None:
    print("=== 1. Filtrage et projection en mémoire ===")
    table = TableMemoire(4)
    table.randomize(20)
    scan = FullScanTableMemoire(table)
    filtre = FiltreEgalite(scan, 0, 5)
    projection = Projection(filtre, [0, 2])
    afficher(projection)

    print("\n=== 2. Jointure par double boucle ===")
    gauche = TableMemoire(2)
    gauche.valeurs = [Tuple(2) for _ in range(3)]
    for t, valeurs in zip(gauche.valeurs, ([1, 10], [2, 20], [2, 21])):
        t.att = list(valeurs)
    droite = TableMemoire(2)
    droite.valeurs = [Tuple(2) for _ in range(3)]
    for t, valeurs in zip(droite.valeurs, ([2, 200], [1, 100], [3, 300])):
        t.att = list(valeurs)
    jointure = JointureDoubleBoucle(FullScanTableMemoire(gauche), FullScanTableMemoire(droite), 0, 0)
    afficher(jointure)

    print("\n=== 3. Stockage disque, scan par blocs et index ===")
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "table.bin")
        table_disque = TableDisque.depuis_tuples(chemin, droite.valeurs, nb_att=2)
        scan_disque = FullScanDisque(table_disque, tuples_par_bloc=2)
        afficher(scan_disque)
        print("Compteurs du scan:", scan_disque.stats())

        index = IndexHachage(table_disque, attribut=0)
        print("Positions pour la clé 2:", index.rechercher(2))
        externe = FullScanTableMemoire(gauche)
        jointure_indexee = JointureIndexee(externe, index, colonne_externe=0)
        afficher(jointure_indexee)


if __name__ == "__main__":
    main()
