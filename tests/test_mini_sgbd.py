import os
import tempfile
import unittest

from bd import (Tuple, TableMemoire, FullScanTableMemoire, FiltreEgalite,
                Projection, JointureDoubleBoucle, TableDisque, FullScanDisque,
                IndexHachage, JointureIndexee)


def relation(lignes):
    table = TableMemoire(len(lignes[0]) if lignes else 1)
    table.valeurs = []
    for ligne in lignes:
        t = Tuple(len(ligne))
        t.att = list(ligne)
        table.valeurs.append(t)
    return table


def collecter(op):
    op.open()
    try:
        resultat = []
        while (t := op.next()) is not None:
            resultat.append(t.att)
        return resultat
    finally:
        op.close()


class TestMiniSGBD(unittest.TestCase):
    def test_projection_order_and_duplicates(self):
        t = relation([[10, 20, 30], [10, 20, 30], [40, 50, 60]])
        op = Projection(FullScanTableMemoire(t), [2, 0])
        self.assertEqual(collecter(op), [[30, 10], [30, 10], [60, 40]])

    def test_projection_empty_source(self):
        t = relation([])
        self.assertEqual(collecter(Projection(FullScanTableMemoire(t), [0])), [])

    def test_nested_loop_join_duplicates_and_unmatched(self):
        g = relation([[1, 10], [2, 20], [2, 21], [9, 90]])
        d = relation([[2, 200], [1, 100], [2, 201], [3, 300]])
        actual = collecter(JointureDoubleBoucle(FullScanTableMemoire(g), FullScanTableMemoire(d), 0, 0))
        self.assertEqual(actual, [[1, 10, 1, 100], [2, 20, 2, 200],
                                  [2, 20, 2, 201], [2, 21, 2, 200], [2, 21, 2, 201]])

    def test_nested_loop_empty_relation(self):
        g = relation([[1, 2]])
        d = relation([])
        self.assertEqual(collecter(JointureDoubleBoucle(FullScanTableMemoire(g), FullScanTableMemoire(d), 0, 0)), [])

    def test_disk_round_trip_and_empty_file(self):
        with tempfile.TemporaryDirectory() as dossier:
            path = os.path.join(dossier, "data.bin")
            lignes = [[-1, 2], [3, 4], [5, 6]]
            source = relation(lignes)
            table = TableDisque.depuis_tuples(path, source.valeurs)
            self.assertEqual(collecter(FullScanDisque(table, 2)), lignes)
            empty = TableDisque.depuis_tuples(os.path.join(dossier, "empty.bin"), [], nb_att=2)
            self.assertEqual(collecter(FullScanDisque(empty, 3)), [])

    def test_block_counters(self):
        with tempfile.TemporaryDirectory() as dossier:
            source = relation([[i, i * 2] for i in range(23)])
            table = TableDisque.depuis_tuples(os.path.join(dossier, "t.bin"), source.valeurs)
            for size, expected in ((1, 23), (10, 3), (100, 1), (500, 1)):
                scan = FullScanDisque(table, size)
                self.assertEqual(len(collecter(scan)), 23)
                stats = scan.stats()
                self.assertEqual(stats["tuples_decoded"], 23)
                self.assertEqual(stats["blocs_charges"], expected)
                self.assertEqual(stats["next_calls"], 24)  # includes end-of-stream request

    def test_hash_index_repeated_and_absent_keys(self):
        with tempfile.TemporaryDirectory() as dossier:
            source = relation([[12, 1], [8, 2], [12, 3], [15, 4], [12, 5]])
            table = TableDisque.depuis_tuples(os.path.join(dossier, "t.bin"), source.valeurs)
            index = IndexHachage(table, 0)
            self.assertEqual(index.rechercher(12), [0, 2, 4])
            self.assertEqual(index.rechercher(99), [])

    def test_indexed_join(self):
        with tempfile.TemporaryDirectory() as dossier:
            interne = relation([[2, 200], [1, 100], [2, 201]])
            table = TableDisque.depuis_tuples(os.path.join(dossier, "inner.bin"), interne.valeurs)
            index = IndexHachage(table, 0)
            externe = relation([[1, 10], [2, 20], [9, 90]])
            actual = collecter(JointureIndexee(FullScanTableMemoire(externe), index, 0))
            self.assertEqual(actual, [[1, 10, 1, 100], [2, 20, 2, 200], [2, 20, 2, 201]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
