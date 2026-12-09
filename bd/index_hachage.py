from collections import defaultdict
from typing import DefaultDict, Iterable

from .table_disque import TableDisque


class IndexHachage:
    """In-memory hash index: attribute value -> tuple numbers in disk table."""

    def __init__(self, table: TableDisque, attribut: int):
        if not 0 <= attribut < table.nb_att:
            raise IndexError("Attribut indexé hors limites")
        self.table = table
        self.attribut = attribut
        self.index: DefaultDict[int, list[int]] = defaultdict(list)
        self.construire()

    def construire(self) -> None:
        self.index.clear()
        # One sequential pass over the relation; tuple numbers are stable positions.
        from .full_scan_disque import FullScanDisque
        scan = FullScanDisque(self.table, tuples_par_bloc=128)
        scan.open()
        numero = 0
        try:
            while (tuple_ := scan.next()) is not None:
                self.index[tuple_.att[self.attribut]].append(numero)
                numero += 1
        finally:
            scan.close()

    def rechercher(self, valeur: int) -> list[int]:
        return list(self.index.get(valeur, []))

    def __len__(self) -> int:
        return len(self.index)
