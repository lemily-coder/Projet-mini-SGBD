import os
import struct
import tempfile
import unittest

from bd import (Tuple, TableMemoire, FullScanTableMemoire, FiltreEgalite,
                Projection, JointureDoubleBoucle, TableDisque, FullScanDisque,
                IndexHachage, JointureIndexee)


def relation(rows, nb_att=None):
    if nb_att is None:
        nb_att = len(rows[0]) if rows else 1
    table = TableMemoire(nb_att)
    for row in rows:
        t = Tuple(nb_att)
        t.att = list(row)
        table.valeurs.append(t)
    return table


def collect(op):
    op.open()
    try:
        out = []
        while True:
            t = op.next()
            if t is None:
                break
            out.append(list(t.att))
        return out
    finally:
        op.close()


class TestRequiredEdgeCases(unittest.TestCase):
    def test_filter_matching_absent_and_empty(self):
        src = relation([[1, 10], [2, 20], [2, 30], [3, 40]])
        self.assertEqual(collect(FiltreEgalite(FullScanTableMemoire(src), 0, 2)),
                         [[2, 20], [2, 30]])
        self.assertEqual(collect(FiltreEgalite(FullScanTableMemoire(src), 0, 99)), [])
        empty = relation([], nb_att=2)
        self.assertEqual(collect(FiltreEgalite(FullScanTableMemoire(empty), 0, 1)), [])

    def test_projection_reopen(self):
        src = relation([[1, 2], [3, 4]])
        op = Projection(FullScanTableMemoire(src), [1])
        self.assertEqual(collect(op), [[2], [4]])
        self.assertEqual(collect(op), [[2], [4]])

    def test_nested_loop_both_empty_and_left_empty(self):
        empty = relation([], nb_att=2)
        right = relation([[1, 10]])
        self.assertEqual(collect(JointureDoubleBoucle(
            FullScanTableMemoire(empty), FullScanTableMemoire(right), 0, 0)), [])
        self.assertEqual(collect(JointureDoubleBoucle(
            FullScanTableMemoire(right), FullScanTableMemoire(empty), 0, 0)), [])

    def test_disk_offsets_and_single_tuple(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'one.bin')
            table = TableDisque.depuis_tuples(path, [Tuple(2)], nb_att=2)
            self.assertEqual(os.path.getsize(path), 8)
            self.assertEqual(table.offset(0), 0)
            with self.assertRaises(IndexError):
                table.offset(1)
            self.assertEqual(collect(FullScanDisque(table, 8)), [[0, 0]])

    def test_disk_reopen_and_block_partial_tail(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'rows.bin')
            rows = [[i, -i] for i in range(11)]
            mem = relation(rows)
            table = TableDisque.depuis_tuples(path, mem.valeurs)
            scan = FullScanDisque(table, 4)
            self.assertEqual(collect(scan), rows)
            stats = scan.stats()
            self.assertEqual(stats['blocs_charges'], 3)
            self.assertEqual(collect(scan), rows)

    def test_invalid_disk_metadata_and_partial_tuple_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'bad.bin')
            with open(path, 'wb') as f:
                f.write(b'12345')
            with self.assertRaises(ValueError):
                TableDisque(path, 2)
            with self.assertRaises(ValueError):
                TableDisque(path, 0)

    def test_disk_write_rejects_wrong_tuple_width(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'rows.bin')
            table = TableDisque(path, 2, creer=True)
            wrong = Tuple(1)
            with self.assertRaises(ValueError):
                table.ecrire_tuples([wrong])

    def test_hash_index_invalid_column_and_empty_table(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'empty.bin')
            empty = TableDisque.depuis_tuples(path, [], nb_att=2)
            self.assertEqual(len(IndexHachage(empty, 1)), 0)
            with self.assertRaises(IndexError):
                IndexHachage(empty, 2)

    def test_indexed_join_repeated_outer_keys_and_empty_outer(self):
        with tempfile.TemporaryDirectory() as d:
            inner = relation([[5, 50], [5, 51], [8, 80]])
            table = TableDisque.depuis_tuples(os.path.join(d, 'inner.bin'), inner.valeurs)
            index = IndexHachage(table, 0)
            outer = relation([[5, 1], [5, 2], [9, 3]])
            expected = [[5, 1, 5, 50], [5, 1, 5, 51],
                        [5, 2, 5, 50], [5, 2, 5, 51]]
            self.assertEqual(collect(JointureIndexee(FullScanTableMemoire(outer), index, 0)), expected)
            empty = relation([], nb_att=2)
            self.assertEqual(collect(JointureIndexee(FullScanTableMemoire(empty), index, 0)), [])

    def test_next_before_open_is_rejected_by_disk_scan(self):
        with tempfile.TemporaryDirectory() as d:
            table = TableDisque.depuis_tuples(os.path.join(d, 'empty.bin'), [], nb_att=1)
            scan = FullScanDisque(table)
            with self.assertRaises(RuntimeError):
                scan.next()


if __name__ == '__main__':
    unittest.main(verbosity=2)
