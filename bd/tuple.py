class Tuple:

    def __init__(self, nb_att: int):
        self.att = [0] * nb_att

    def __str__(self) -> str:
        return "".join(f"A{i} : {v} " for i, v in enumerate(self.att))
