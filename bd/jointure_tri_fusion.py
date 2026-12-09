"""Equijoin sort-merge: materialise and sort both inputs, then merge equal-key groups."""
from .operateur import Operateur
from .tuple import Tuple

class JointureTriFusion(Operateur):
    def __init__(self, gauche: Operateur, droite: Operateur, colonne_gauche: int, colonne_droite: int):
        if min(colonne_gauche, colonne_droite) < 0: raise ValueError('Colonnes invalides')
        self.gauche, self.droite = gauche, droite
        self.cg, self.cd = colonne_gauche, colonne_droite
        self.resultats, self.pos = [], 0
    @staticmethod
    def _lire(op):
        op.open(); out=[]
        try:
            while (t:=op.next()) is not None: out.append(list(t.att))
        finally: op.close()
        return out
    def open(self):
        g, d = self._lire(self.gauche), self._lire(self.droite)
        if any(self.cg >= len(x) for x in g) or any(self.cd >= len(x) for x in d): raise IndexError('Colonne de jointure hors limites')
        g.sort(key=lambda x:x[self.cg]); d.sort(key=lambda x:x[self.cd])
        self.resultats=[]; i=j=0
        while i<len(g) and j<len(d):
            a,b=g[i][self.cg],d[j][self.cd]
            if a<b: i+=1
            elif a>b: j+=1
            else:
                i2=i
                while i2<len(g) and g[i2][self.cg]==a: i2+=1
                j2=j
                while j2<len(d) and d[j2][self.cd]==b: j2+=1
                for x in g[i:i2]:
                    for y in d[j:j2]: self.resultats.append(x+y)
                i,j=i2,j2
        self.pos=0
    def next(self):
        if self.pos>=len(self.resultats): return None
        t=Tuple(len(self.resultats[self.pos])); t.att=self.resultats[self.pos]; self.pos+=1; return t
    def close(self): self.resultats=[]; self.pos=0
