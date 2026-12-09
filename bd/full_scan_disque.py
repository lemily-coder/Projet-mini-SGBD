import struct
import time
from typing import Optional

from .operateur import Operateur
from .table_disque import TableDisque
from .tuple import Tuple


class FullScanDisque(Operateur):
    """Sequential disk scan with a configurable tuple buffer.

    Counters describe this operator's logical work, not physical OS disk I/O.
    next_calls includes calls returning None at end-of-stream.
    tuples_decoded increases when a tuple is reconstructed from file bytes.
    blocs_charges increases once for each non-empty buffer refill.
    """

    def __init__(self, table: TableDisque, tuples_par_bloc: int = 1):
        if tuples_par_bloc <= 0:
            raise ValueError("La taille du bloc doit être strictement positive")
        self.table = table
        self.tuples_par_bloc = tuples_par_bloc
        self.next_calls = 0
        self.tuples_decoded = 0
        self.blocs_charges = 0
        self._fichier = None
        self._position = 0
        self._tampon: list[Tuple] = []
        self._index_tampon = 0
        self._format = "<" + "i" * table.nb_att

    def open(self) -> None:
        self.close()
        self._fichier = open(self.table.chemin, "rb")
        self._position = 0
        self._tampon = []
        self._index_tampon = 0
        self.next_calls = 0
        self.tuples_decoded = 0
        self.blocs_charges = 0

    def _charger_bloc(self) -> bool:
        if self._position >= self.table.nb_tuples:
            return False
        nombre = min(self.tuples_par_bloc, self.table.nb_tuples - self._position)
        taille = nombre * self.table.taille_tuple
        donnees = self._fichier.read(taille)
        if len(donnees) != taille:
            raise IOError("Lecture incomplète d'un bloc")
        self._tampon = []
        for i in range(nombre):
            debut = i * self.table.taille_tuple
            valeurs = struct.unpack(self._format, donnees[debut:debut + self.table.taille_tuple])
            tuple_ = Tuple(self.table.nb_att)
            tuple_.att = list(valeurs)
            self._tampon.append(tuple_)
        self._position += nombre
        self._index_tampon = 0
        self.tuples_decoded += nombre
        self.blocs_charges += 1
        return True

    def next(self) -> Optional[Tuple]:
        if self._fichier is None:
            raise RuntimeError("FullScanDisque doit être ouvert avant next()")
        self.next_calls += 1
        if self._index_tampon >= len(self._tampon):
            if not self._charger_bloc():
                return None
        resultat = self._tampon[self._index_tampon]
        self._index_tampon += 1
        return resultat

    def close(self) -> None:
        if self._fichier is not None:
            self._fichier.close()
            self._fichier = None
        self._tampon = []
        self._index_tampon = 0

    def stats(self) -> dict:
        return {
            "next_calls": self.next_calls,
            "tuples_decoded": self.tuples_decoded,
            "blocs_charges": self.blocs_charges,
        }

    def __str__(self) -> str:
        return f"FullScanDisque({self.table}, {self.tuples_par_bloc} tuples/bloc)"
