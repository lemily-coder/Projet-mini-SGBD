import os
import struct
from typing import Iterable, Optional

from .tuple import Tuple


class TableDisque:
    """Fixed-width binary table: each attribute is a signed 4-byte integer.

    The number of attributes is supplied as metadata. Tuple i starts at
    byte offset i * nb_att * 4. Encoding is little-endian for portability.
    """

    TAILLE_ENTIER = 4

    def __init__(self, chemin: str, nb_att: int, creer: bool = False):
        if nb_att <= 0:
            raise ValueError("Une table disque doit avoir au moins un attribut")
        self.chemin = os.fspath(chemin)
        self.nb_att = nb_att
        if creer:
            os.makedirs(os.path.dirname(os.path.abspath(self.chemin)), exist_ok=True)
            open(self.chemin, "wb").close()
        if not os.path.exists(self.chemin):
            raise FileNotFoundError(self.chemin)
        taille = os.path.getsize(self.chemin)
        taille_tuple = self.nb_att * self.TAILLE_ENTIER
        if taille % taille_tuple:
            raise ValueError("Le fichier ne contient pas un nombre entier de tuples")
        self.nb_tuples = taille // taille_tuple
        self._format = "<" + "i" * self.nb_att

    @classmethod
    def depuis_tuples(cls, chemin: str, tuples: Iterable[Tuple], nb_att: Optional[int] = None):
        tuples = list(tuples)
        if nb_att is None:
            if not tuples:
                raise ValueError("nb_att est requis pour créer une table vide")
            nb_att = len(tuples[0].att)
        table = cls(chemin, nb_att, creer=True)
        with open(table.chemin, "wb") as fichier:
            for tuple_ in tuples:
                if len(tuple_.att) != nb_att:
                    raise ValueError("Tous les tuples doivent avoir le même nombre d'attributs")
                fichier.write(struct.pack(table._format, *tuple_.att))
        table.nb_tuples = len(tuples)
        return table

    @property
    def taille_tuple(self) -> int:
        return self.nb_att * self.TAILLE_ENTIER

    def offset(self, numero_tuple: int) -> int:
        if not 0 <= numero_tuple < self.nb_tuples:
            raise IndexError("Numéro de tuple hors limites")
        return numero_tuple * self.taille_tuple

    def lire_tuple(self, numero_tuple: int) -> Tuple:
        with open(self.chemin, "rb") as fichier:
            fichier.seek(self.offset(numero_tuple))
            donnees = fichier.read(self.taille_tuple)
        if len(donnees) != self.taille_tuple:
            raise IOError("Lecture incomplète du tuple")
        resultat = Tuple(self.nb_att)
        resultat.att = list(struct.unpack(self._format, donnees))
        return resultat

    def ecrire_tuples(self, tuples: Iterable[Tuple]) -> None:
        count = 0
        with open(self.chemin, "wb") as fichier:
            for tuple_ in tuples:
                if len(tuple_.att) != self.nb_att:
                    raise ValueError("Nombre d'attributs incorrect")
                fichier.write(struct.pack(self._format, *tuple_.att))
                count += 1
        self.nb_tuples = count

    def __str__(self) -> str:
        return f"TableDisque({self.chemin}, {self.nb_tuples} tuples, {self.nb_att} attributs)"
