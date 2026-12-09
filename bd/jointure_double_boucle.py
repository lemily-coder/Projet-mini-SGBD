from typing import Optional

from .operateur import Operateur
from .tuple import Tuple


class JointureDoubleBoucle(Operateur):
    """Equijoin implemented with nested loops and a rewind by reopen()."""

    def __init__(self, op_gauche: Operateur, op_droite: Operateur,
                 colonne_gauche: int, colonne_droite: int):
        if colonne_gauche < 0 or colonne_droite < 0:
            raise ValueError("Les colonnes de jointure doivent être positives")
        self.opg = op_gauche
        self.opd = op_droite
        self.cg = colonne_gauche
        self.cd = colonne_droite
        self.tuple_gauche: Optional[Tuple] = None
        self._opened = False

    def open(self) -> None:
        self.opg.open()
        self.opd.open()
        self.tuple_gauche = None
        self._opened = True

    def next(self) -> Optional[Tuple]:
        if not self._opened:
            raise RuntimeError("JointureDoubleBoucle doit être ouverte avant next()")

        while True:
            if self.tuple_gauche is None:
                self.tuple_gauche = self.opg.next()
                if self.tuple_gauche is None:
                    return None
                if self.cg >= len(self.tuple_gauche.att):
                    raise IndexError("Colonne gauche de jointure hors limites")
                # Restart the inner relation for each new outer tuple.
                self.opd.close()
                self.opd.open()

            while (tuple_droite := self.opd.next()) is not None:
                if self.cd >= len(tuple_droite.att):
                    raise IndexError("Colonne droite de jointure hors limites")
                if self.tuple_gauche.att[self.cg] == tuple_droite.att[self.cd]:
                    resultat = Tuple(len(self.tuple_gauche.att) + len(tuple_droite.att))
                    resultat.att = list(self.tuple_gauche.att) + list(tuple_droite.att)
                    return resultat

            self.tuple_gauche = None

    def close(self) -> None:
        if self._opened:
            self.opg.close()
            self.opd.close()
            self._opened = False
        self.tuple_gauche = None

    def __str__(self) -> str:
        return f"JointureDoubleBoucle({self.opg}, {self.opd}, {self.cg}={self.cd})"
