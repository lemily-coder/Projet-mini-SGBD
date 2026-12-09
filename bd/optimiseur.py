"""Tiny rule-based join planner: use an available index, otherwise nested loops."""
from .jointure_indexee import JointureIndexee
from .jointure_double_boucle import JointureDoubleBoucle

def choisir_jointure(source_gauche, source_droite, colonne_gauche, colonne_droite, index_droite=None):
    if index_droite is not None and index_droite.attribut==colonne_droite:
        return JointureIndexee(source_gauche,index_droite,colonne_gauche)
    return JointureDoubleBoucle(source_gauche,source_droite,colonne_gauche,colonne_droite)
