from typing import Optional, Sequence

from .operateur import Operateur
from .tuple import Tuple


class Projection(Operateur):
    """Keep selected attributes from each tuple produced by a source operator.

    Attribute indexes are zero-based. The requested order is preserved and
    duplicate tuples are deliberately not removed (this is not DISTINCT).
    """

    def __init__(self, source: Operateur, attributs: Sequence[int]):
        if not attributs:
            raise ValueError("La projection doit conserver au moins un attribut")
        if any(not isinstance(i, int) or i < 0 for i in attributs):
            raise ValueError("Les indices d'attribut doivent être des entiers positifs")
        self.source = source
        self.attributs = tuple(attributs)

    def open(self) -> None:
        self.source.open()

    def next(self) -> Optional[Tuple]:
        original = self.source.next()
        if original is None:
            return None
        if any(i >= len(original.att) for i in self.attributs):
            raise IndexError("Indice d'attribut hors limites dans Projection")
        result = Tuple(len(self.attributs))
        result.att = [original.att[i] for i in self.attributs]
        return result

    def close(self) -> None:
        self.source.close()

    def __str__(self) -> str:
        return f"Projection({self.source}, {list(self.attributs)})"
