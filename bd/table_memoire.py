import random

from .tuple import Tuple


class TableMemoire:

    nb_tables = 0  # compteur partagé (équivalent du champ static Java)

    def __init__(self, nb_att: int):
        self.nb_att = nb_att
        self.valeurs: list[Tuple] = []
        self.name = f"Table {TableMemoire.nb_tables}"
        TableMemoire.nb_tables += 1

    def randomize(self, nb_lignes: int) -> None:
        for _ in range(nb_lignes):
            t = Tuple(self.nb_att)
            for j in range(self.nb_att):
                t.att[j] = random.randrange(10)  # entier dans [0, 9]
            self.valeurs.append(t)

    def __str__(self) -> str:
        return self.name
