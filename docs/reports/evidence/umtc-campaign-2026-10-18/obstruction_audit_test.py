"""Finite arithmetic/indexing controls for the independent obstruction audit.

Run with prototype and ../generator-pentagon-2026-10-19 on PYTHONPATH.
The existing binary-tree implementation supplies a different contraction
description; its rational deliberately incoherent inputs are not categories.
"""
from itertools import product
import gzip
import io
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest

from matrix_controls import Trees
from autotqft.verification.category_test import field_a4
from autotqft.completion import pentagon as PENTAGON
from obstruction_audit import (
    Radicals, certified_nonconstant_count, combination, contractions, equation,
    selected,
)


class Controls(unittest.TestCase):
    def test_plain_and_nested_compressed_selected_inputs(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "original.tar.gz"
            with tarfile.open(path, "w:gz") as archive:
                for name, data in (("input.json", b'{"x":1}'),
                                   ("input.json.gz", gzip.compress(b'{"x":2}')),
                                   ("duplicate.json.gz", gzip.compress(b'{"x":1,"x":2}'))):
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    archive.addfile(info, io.BytesIO(data))
            self.assertEqual(selected(path, ["input.json", "input.json.gz"]),
                             {"input.json": {"x":1}, "input.json.gz": {"x":2}})
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                selected(path, ["duplicate.json.gz"])
            with self.assertRaisesRegex(ValueError, "missing"):
                selected(path, ["absent.json"])

    def test_exact_radicals_and_positive_relations(self):
        q = Radicals([dict(radicand=[[2, 1]]), dict(radicand=[[8, 1]])])
        q.relation(3, q.K.convert(4))
        two, eight = {1: q.K.one}, {2: q.K.one}
        self.assertEqual(q.normal(eight), q.mul({0: q.K.convert(2)}, two))
        self.assertEqual(q.mul(eight, q.inverse(eight)), q.one)
        self.assertEqual(q.mul(two, eight), {0: q.K.convert(4)})
        self.assertEqual(q.add(eight, {1: q.K.convert(-2)}), {})

    def test_false_radical_relation(self):
        q = Radicals([dict(radicand=[[2, 1]]), dict(radicand=[[8, 1]])])
        with self.assertRaisesRegex(ValueError, "square relation"):
            q.relation(3, q.K.convert(3))
        with self.assertRaisesRegex(ValueError, "positive real"):
            q.relation(3, q.K.convert(-4))
        self.assertFalse(q.relations)

    def test_nonzero_dependency_requires_value_evidence(self):
        q = Radicals([dict(radicand=[[2, 1]]), dict(radicand=[[8, 1]])])
        key = tuple(range(10))
        # sqrt(8) - 2 sqrt(2) is zero in the declared positive embedding.
        # With its relation omitted, a nonempty symbolic remainder is not proof.
        self.assertEqual(q.roots[1], 4 * q.roots[0])
        unproved = {2: q.K.one, 1: q.K.convert(-2)}
        row = combination(q, [{(key,): unproved}], [q.one])
        self.assertTrue(any(row))
        with self.assertRaisesRegex(ValueError, "one radical monomial"):
            certified_nonconstant_count(q, row)
        q.relation(3, q.K.convert(4))
        row = combination(q, [{(key,): unproved}], [q.one])
        self.assertEqual(certified_nonconstant_count(q, row), 0)
        self.assertEqual(row, {})

    def test_nonzero_monomial_and_constant_scope(self):
        q = Radicals([dict(radicand=[[2, 1]])])
        key = tuple(range(10))
        # A genuinely complex coefficient uses its conjugate, not its square.
        value = {1: q.K.unit - q.K.one}
        self.assertEqual(certified_nonconstant_count(q, {(key,): value}), 1)
        self.assertEqual(certified_nonconstant_count(q, {(): value}), 0)
        for zero in ({}, {0: q.K.zero}):
            with self.assertRaisesRegex(ValueError, "one radical monomial"):
                q.nonzero_monomial(zero)

    def test_exactness_and_missing_coordinates(self):
        q = Radicals([])
        with self.assertRaisesRegex(ValueError, "rational"):
            q.dec([[0.5, 1]])
        key = tuple(range(10))
        terms = [(1, (key, key))]
        self.assertEqual(equation(q, terms, {}), {(key, key): q.one})
        self.assertEqual(equation(q, terms, {key: {}}), {})
        self.assertEqual(equation(q, terms, {key: q.one}, {key}), {(key, key): q.one})

    def test_every_multiplicity_two_entry_against_tree_rotations(self):
        _, spec = field_a4()
        # Independently chosen rational F values break coherence. Comparing only
        # a coherent input would allow an incorrect identically-zero formula.
        for i, key in enumerate(sorted(spec["F"])):
            spec["F"][key] = {"rat": [i % 17 - 8, 7]}
        calc, q = Trees(spec), Radicals([])
        labels = calc.labels
        index = {label: i for i, label in enumerate(labels)}
        N = [[[calc.n(a, b, c) for c in labels] for b in labels] for a in labels]
        sparse = {(a,b,c): N[a][b][c] for a,b,c in product(range(len(labels)), repeat=3)}
        F, count, nonzero = {}, 0, 0
        for a, b, c, d, out in product(labels, repeat=5):
            source, target = (((a, b), c), d), (a, (b, (c, d)))
            L, R = calc.states(source, out), calc.states(target, out)
            if not L:
                continue
            short = calc.path([source, ((a, b), (c, d)), target], out)
            long = calc.path([source, ((a, (b, c)), d), (a, ((b, c), d)), target], out)
            expected = short.sub(long).to_list()
            for i, left in enumerate(L):
                for j, right in enumerate(R):
                    row = dict(inputs=[index[v] for v in (a, b, c, d)], output=index[out],
                               left_path=[index[left[2][2][0]], index[left[2][0]],
                                          left[2][2][1], left[2][1], left[1]],
                               right_path=[index[right[3][3][0]], index[right[3][0]],
                                           right[3][3][1], right[3][1], right[1]])
                    terms = contractions(N, row)
                    f,g,u,v,w = row["left_path"]
                    ell,k,x,y,z = row["right_path"]
                    coordinate = (*row["inputs"], row["output"], f,g,k,ell,u,v,w,x,y,z)
                    self.assertEqual(list(PENTAGON.pentagon_terms(
                        list(range(len(labels))), sparse, coordinate)), terms)
                    for _, keys in terms:
                        for key in keys:
                            if key not in F:
                                value = calc.f(*(labels[x] for x in key[:6]), *key[6:])
                                constant = q.dec(q.enc(value))
                                F[key] = {0: constant} if constant else {}
                    actual = equation(q, terms, F)
                    want = q.dec(q.enc(expected[i][j]))
                    self.assertEqual(actual, {(): {0: want}} if want else {})
                    count += 1
                    nonzero += bool(want)
        self.assertEqual(count, 1846)
        self.assertGreater(nonzero, 0)
        print(f"tree-reference comparisons={count}, nonzero residues={nonzero}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
