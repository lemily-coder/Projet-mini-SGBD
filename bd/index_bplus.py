"""Small in-memory B+ tree (linked leaves) with optional pickle persistence."""
import bisect, pickle, os

class _Leaf:
    def __init__(self): self.keys=[]; self.values=[]; self.next=None
class IndexBPlus:
    def __init__(self, table=None, attribut=0, ordre=16):
        if ordre < 3: raise ValueError('ordre doit être >= 3')
        self.table, self.attribut, self.ordre = table, attribut, ordre
        self.racine=_Leaf(); self.premiere_feuille=self.racine
        if table is not None:
            if not 0 <= attribut < table.nb_att: raise IndexError('Attribut hors limites')
            from .full_scan_disque import FullScanDisque
            scan=FullScanDisque(table, 128); scan.open(); i=0
            try:
                while (t:=scan.next()) is not None: self.inserer(t.att[attribut], i); i+=1
            finally: scan.close()
    def inserer(self, cle, position):
        leaf=self.racine
        while not isinstance(leaf,_Leaf): leaf=leaf.enfants[bisect.bisect_right(leaf.separateurs,cle)]
        i=bisect.bisect_left(leaf.keys,cle)
        if i<len(leaf.keys) and leaf.keys[i]==cle: leaf.values[i].append(position)
        else: leaf.keys.insert(i,cle); leaf.values.insert(i,[position])
        if len(leaf.keys)>self.ordre: self._split(leaf)
    def _split(self, leaf):
        mid=len(leaf.keys)//2; right=_Leaf(); right.keys=leaf.keys[mid:]; right.values=leaf.values[mid:]
        leaf.keys=leaf.keys[:mid]; leaf.values=leaf.values[:mid]; right.next=leaf.next; leaf.next=right
        sep=right.keys[0]
        if leaf is self.racine:
            root=type('Internal',(),{})(); root.separateurs=[sep]; root.enfants=[leaf,right]; self.racine=root
        else: # Parent discovery is intentionally handled by rebuild from leaves.
            self._rebuild_internal()
    def _rebuild_internal(self):
        leaves=[]; x=self.premiere_feuille
        while x: leaves.append(x); x=x.next
        if len(leaves)==1: self.racine=leaves[0]; return
        nodes=leaves
        while len(nodes)>1:
            new=[]
            for k in range(0,len(nodes),self.ordre+1):
                group=nodes[k:k+self.ordre+1]
                if len(group)==1: new.append(group[0]); continue
                n=type('Internal',(),{})(); n.enfants=group; n.separateurs=[self._first_key(z) for z in group[1:]]; new.append(n)
            nodes=new
        self.racine=nodes[0]
    def _first_key(self,node):
        while not isinstance(node,_Leaf): node=node.enfants[0]
        return node.keys[0]
    def rechercher(self, cle):
        node=self.racine
        while not isinstance(node,_Leaf): node=node.enfants[bisect.bisect_right(node.separateurs,cle)]
        i=bisect.bisect_left(node.keys,cle)
        return list(node.values[i]) if i<len(node.keys) and node.keys[i]==cle else []
    def intervalle(self, minimum=None, maximum=None):
        out=[]; leaf=self.premiere_feuille
        while leaf:
            for k,v in zip(leaf.keys,leaf.values):
                if (minimum is None or k>=minimum) and (maximum is None or k<=maximum): out.extend((k,p) for p in v)
            leaf=leaf.next
        return out
    def sauvegarder(self, chemin):
        with open(chemin,'wb') as f: pickle.dump({'ordre':self.ordre,'attribut':self.attribut,'table_chemin':getattr(self.table,'chemin',None),'nb_att':getattr(self.table,'nb_att',None),'entrees':self.intervalle()},f)
    @classmethod
    def charger(cls, chemin, table=None):
        with open(chemin,'rb') as f: d=pickle.load(f)
        if table is None and d['table_chemin'] and os.path.exists(d['table_chemin']):
            from .table_disque import TableDisque
            table=TableDisque(d['table_chemin'],d['nb_att'])
        obj=cls(None,d['attribut'],d['ordre']); obj.table=table
        for k,p in d['entrees']: obj.inserer(k,p)
        return obj
