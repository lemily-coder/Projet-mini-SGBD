"""Shared block cache for disk tuples; supports LRU and FIFO eviction."""
from collections import OrderedDict
class GestionnaireTampons:
    def __init__(self, capacite=8, politique='LRU', taille_bloc=64):
        if capacite<1 or taille_bloc<1: raise ValueError('capacite et taille_bloc doivent être positifs')
        politique=politique.upper()
        if politique not in ('LRU','FIFO'): raise ValueError('Politique attendue: LRU ou FIFO')
        self.capacite,self.politique,self.taille_bloc=capacite,politique,taille_bloc
        self.cache=OrderedDict(); self.hits=0; self.misses=0; self.evictions=0
    def lire_tuple(self, table, numero):
        table.offset(numero); bloc=numero//self.taille_bloc; cle=(table.chemin,table.nb_att,bloc)
        if cle in self.cache:
            self.hits+=1
            if self.politique=='LRU': self.cache.move_to_end(cle)
        else:
            self.misses+=1; debut=bloc*self.taille_bloc; fin=min(debut+self.taille_bloc,table.nb_tuples)
            tuples=[table.lire_tuple(i) for i in range(debut,fin)]
            if len(self.cache)>=self.capacite: self.cache.popitem(last=False); self.evictions+=1
            self.cache[cle]=tuples
        return self.cache[cle][numero%self.taille_bloc]
    def stats(self): return {'hits':self.hits,'misses':self.misses,'evictions':self.evictions,'pages_en_cache':len(self.cache)}
    def vider(self): self.cache.clear()
