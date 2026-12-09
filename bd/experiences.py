"""Run the required 10,000-tuple block-size experiment and write CSV results."""
import csv
import os
import random
import time

from .full_scan_disque import FullScanDisque
from .table_disque import TableDisque
from .tuple import Tuple


def executer_experiences(chemin: str = "data/table_experience.bin",
                         sortie_csv: str = "results/performances.csv",
                         nb_tuples: int = 10_000) -> list[dict]:
    random.seed(2026)
    donnees = []
    for _ in range(nb_tuples):
        t = Tuple(4)
        t.att = [random.randrange(100_000) for _ in range(4)]
        donnees.append(t)
    table = TableDisque.depuis_tuples(chemin, donnees, nb_att=4)
    os.makedirs(os.path.dirname(os.path.abspath(sortie_csv)), exist_ok=True)

    resultats = []
    for taille_bloc in (1, 10, 100, 500):
        scan = FullScanDisque(table, tuples_par_bloc=taille_bloc)
        debut = time.perf_counter()
        scan.open()
        lus = 0
        try:
            while scan.next() is not None:
                lus += 1
        finally:
            scan.close()
        duree = time.perf_counter() - debut
        stats = scan.stats()
        attendu = (nb_tuples + taille_bloc - 1) // taille_bloc
        if lus != nb_tuples or stats["tuples_decoded"] != nb_tuples:
            raise AssertionError("Le parcours n'a pas reconstruit tous les tuples")
        if stats["blocs_charges"] != attendu:
            raise AssertionError(f"Nombre de blocs incorrect: {stats['blocs_charges']} != {attendu}")
        resultats.append({
            "tuples_par_bloc": taille_bloc,
            "tuples_parcourus": lus,
            "appels_next": stats["next_calls"],
            "tuples_decodes": stats["tuples_decoded"],
            "blocs_charges": stats["blocs_charges"],
            "temps_secondes": f"{duree:.6f}",
        })

    with open(sortie_csv, "w", newline="", encoding="utf-8") as fichier:
        writer = csv.DictWriter(fichier, fieldnames=list(resultats[0].keys()))
        writer.writeheader()
        writer.writerows(resultats)
    return resultats


if __name__ == "__main__":
    for ligne in executer_experiences():
        print(ligne)
