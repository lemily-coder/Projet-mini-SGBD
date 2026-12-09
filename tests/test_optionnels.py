import os, tempfile, unittest
from bd import *

def rel(rows):
    t=TableMemoire(len(rows[0]) if rows else 1); t.valeurs=[]
    for row in rows:
        x=Tuple(len(row)); x.att=list(row); t.valeurs.append(x)
    return t

def collect(op):
    op.open(); out=[]
    try:
        while (x:=op.next()) is not None: out.append(x.att)
    finally: op.close()
    return out

class OptionalTests(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
 def disk(self, rows): return TableDisque.depuis_tuples(os.path.join(self.tmp.name,'t.bin'),rel(rows).valeurs,nb_att=len(rows[0]) if rows else 2)
 def test_sort_merge_matches_nested_loop_multikey(self):
  g=rel([[2,20],[1,10],[2,21],[9,90]]); d=rel([[2,200],[1,100],[2,201],[3,300]])
  expected=collect(JointureDoubleBoucle(FullScanTableMemoire(g),FullScanTableMemoire(d),0,0))
  actual=collect(JointureTriFusion(FullScanTableMemoire(g),FullScanTableMemoire(d),0,0))
  self.assertCountEqual([tuple(x) for x in actual],[tuple(x) for x in expected])
 def test_bplus_repeated_range_and_persistence(self):
  tab=self.disk([[12,1],[8,2],[12,3],[15,4],[12,5],[9,6]])
  idx=IndexBPlus(tab,0,ordre=3)
  self.assertEqual(idx.rechercher(12),[0,2,4]); self.assertEqual(idx.rechercher(99),[])
  self.assertEqual(idx.intervalle(9,12),[(9,5),(12,0),(12,2),(12,4)])
  path=os.path.join(self.tmp.name,'idx.pkl'); idx.sauvegarder(path)
  loaded=IndexBPlus.charger(path,tab); self.assertEqual(loaded.rechercher(12),[0,2,4])
 def test_bplus_many_keys_inserted_in_reverse(self):
  idx=IndexBPlus(None,0,ordre=4)
  for i in range(250,-1,-1): idx.inserer(i,i*2)
  for i in range(251): self.assertEqual(idx.rechercher(i),[i*2])
  self.assertEqual(len(idx.intervalle(40,60)),21)
 def test_buffer_manager_lru_and_fifo(self):
  tab=self.disk([[i,i] for i in range(12)])
  cache=GestionnaireTampons(2,'LRU',2)
  cache.lire_tuple(tab,0); cache.lire_tuple(tab,1); cache.lire_tuple(tab,0)
  cache.lire_tuple(tab,4); cache.lire_tuple(tab,0); cache.lire_tuple(tab,8)
  self.assertEqual(cache.stats()['hits'],3); self.assertEqual(cache.stats()['evictions'],1)
  fifo=GestionnaireTampons(1,'FIFO',2); fifo.lire_tuple(tab,0); fifo.lire_tuple(tab,2)
  self.assertEqual(fifo.stats()['misses'],2)
 def test_index_join_uses_shared_buffer(self):
  tab=self.disk([[1,100],[2,200],[2,201]])
  idx=IndexHachage(tab,0); cache=GestionnaireTampons(2,'LRU',2)
  outer=rel([[2,20],[2,21]])
  out=collect(JointureIndexee(FullScanTableMemoire(outer),idx,0,cache))
  self.assertEqual(len(out),4); self.assertGreater(cache.stats()['hits'],0)
 def test_optimizer_selects_index_or_nested_loop(self):
  tab=self.disk([[1,10],[2,20]]); idx=IndexHachage(tab,0)
  outer=FullScanTableMemoire(rel([[2,200]])); inner=FullScanTableMemoire(rel([[2,20]]))
  self.assertIsInstance(choisir_jointure(outer,inner,0,0,idx),JointureIndexee)
  self.assertIsInstance(choisir_jointure(outer,inner,0,0,None),JointureDoubleBoucle)

if __name__=='__main__': unittest.main(verbosity=2)
