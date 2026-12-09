from typing import Optional

from .index_hachage import IndexHachage
from .operateur import Operateur
from .tuple import Tuple


class JointureIndexee(Operateur):
    """Index nested-loop join: stream outer tuples, probe inner hash index."""

    def __init__(self, source_externe: Operateur, index_interne: IndexHachage,
                 colonne_externe: int, gestionnaire_tampons=None):
        if colonne_externe < 0:
            raise ValueError("Colonne externe invalide")
        self.source = source_externe
        self.index = index_interne
        self.colonne = colonne_externe
        self.gestionnaire_tampons = gestionnaire_tampons
        self._courant: Optional[Tuple] = None
        self._positions: list[int] = []
        self._index_position = 0
        self._opened = False
        self.tuples_lus_index = 0

    def open(self) -> None:
        self.source.open()
        self._courant = None
        self._positions = []
        self._index_position = 0
        self.tuples_lus_index = 0
        self._opened = True

    def next(self) -> Optional[Tuple]:
        if not self._opened:
            raise RuntimeError("JointureIndexee doit être ouverte avant next()")
        while True:
            if self._courant is not None and self._index_position < len(self._positions):
                numero = self._positions[self._index_position]
                self._index_position += 1
                interne = (self.gestionnaire_tampons.lire_tuple(self.index.table, numero)
                           if self.gestionnaire_tampons is not None
                           else self.index.table.lire_tuple(numero))
                self.tuples_lus_index += 1
                resultat = Tuple(len(self._courant.att) + len(interne.att))
                resultat.att = list(self._courant.att) + list(interne.att)
                return resultat

            self._courant = self.source.next()
            if self._courant is None:
                return None
            if self.colonne >= len(self._courant.att):
                raise IndexError("Colonne externe hors limites")
            cle = self._courant.att[self.colonne]
            self._positions = self.index.rechercher(cle)
            self._index_position = 0

    def close(self) -> None:
        if self._opened:
            self.source.close()
        self._opened = False
        self._courant = None
        self._positions = []

    def __str__(self) -> str:
        return f"JointureIndexee({self.source}, attribut={self.colonne})"
