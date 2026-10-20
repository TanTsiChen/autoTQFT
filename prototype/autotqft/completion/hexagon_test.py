"""Independent path-matrix and adverse controls for optional hexagon tools."""

from itertools import product
import unittest

import sympy as S

from autotqft.completion import hexagon as H


def fusion_data(group_order, multiplicity):
    labels = [*range(group_order), "x"]
    n = {(a,b,(a+b)%group_order):1
         for a,b in product(range(group_order), repeat=2)}
    n.update({(a,"x","x"):1 for a in range(group_order)})
    n.update({("x",a,"x"):1 for a in range(group_order)})
    n.update({("x","x",a):1 for a in range(group_order)})
    n["x","x","x"] = multiplicity
    return labels, n


def path_matrices(labels, n):
    """Unrelated dense path-space construction; no generator/table lookup."""
    def left(a,b,c,d):
        return [(e,i,j) for e in labels for i in range(1,n.get((a,b,e),0)+1)
                for j in range(1,n.get((e,c,d),0)+1)]

    def right(a,b,c,d):
        return [(f,i,j) for f in labels for i in range(1,n.get((b,c,f),0)+1)
                for j in range(1,n.get((a,f,d),0)+1)]

    # Intentionally incoherent, nonzero F. Do not merely compare zeros.
    associators = {}
    for ordinal, key in enumerate(product(labels, repeat=4), 1):
        rows, cols = left(*key), right(*key)
        associators[key] = S.Matrix(len(rows), len(cols),
            lambda i,j: S.Rational((ordinal+3*i-2*j)%13-6, 2+(i+j)%3))
    braidings = {}
    for ordinal, (key, size) in enumerate(n.items(), 1):
        lower = S.eye(size)
        upper = S.diag(*(ordinal+i+2 for i in range(size)))
        for i in range(size):
            for j in range(i+1, size):
                upper[i,j] = ordinal+i+2*j
                lower[j,i] = i+j+1
        braidings[key] = lower*upper
    return left, right, associators, braidings


def composed_residual(a,b,c,d, left, right, f, braid):
    """Compose the three elementary maps along each hexagon path."""
    source, first = left(c,a,b,d), left(a,c,b,d)
    second, target = right(a,c,b,d), right(a,b,c,d)
    middle, last = right(c,a,b,d), left(a,b,c,d)
    cross_left = S.Matrix(len(source), len(first), lambda i,j:
        braid(c,a,source[i][0])[source[i][1]-1,first[j][1]-1]
        if (source[i][0],source[i][2]) == (first[j][0],first[j][2]) else 0)
    cross_right = S.Matrix(len(second), len(target), lambda i,j:
        braid(c,b,second[i][0])[second[i][1]-1,target[j][1]-1]
        if (second[i][0],second[i][2]) == (target[j][0],target[j][2]) else 0)
    cross_outer = S.Matrix(len(middle), len(last), lambda i,j:
        braid(c,middle[i][0],d)[middle[i][2]-1,last[j][2]-1]
        if middle[i][:2] == last[j][:2] else 0)
    return (cross_left*f[a,c,b,d]*cross_right
            - f[c,a,b,d]*cross_outer*f[a,b,c,d])


class HexagonTest(unittest.TestCase):
    def test_both_orientations_against_independent_matrix_composition(self):
        checked = nonzero = reversed_distinct = 0
        for order, multiplicity in ((1,1), (3,2), (2,3)):
            labels, n = fusion_data(order, multiplicity)
            left, right, f, r = path_matrices(labels, n)
            tables = {"F":{}, "R":{}, "R_inverse":{}}
            for key,matrix in f.items():
                for i,(e,al,be) in enumerate(left(*key)):
                    for j,(g,ga,de) in enumerate(right(*key)):
                        tables["F"][key+(e,g,al,be,ga,de)] = matrix[i,j]
            inverses = {key:block.inv() for key,block in r.items()}
            for name, blocks in (("R", r), ("R_inverse", inverses)):
                for key,block in blocks.items():
                    for i,j in product(range(block.rows), range(block.cols)):
                        tables[name][key+(i+1,j+1)] = block[i,j]
            for a,b,c,d in product(labels, repeat=4):
                coords = list(H.hexagon_coordinates(
                    labels,n,inputs=(a,b,c),outputs=(d,)))
                expected_coords = [(a,b,c,d,e,g,al,be,ga,de)
                    for e,al,be in left(c,a,b,d) for g,ga,de in right(a,b,c,d)]
                self.assertEqual(coords, expected_coords)
                for inverse in (False, True):
                    braid = (lambda x,y,z: inverses[y,x,z]) if inverse else (
                             lambda x,y,z: r[x,y,z])
                    expected = composed_residual(a,b,c,d,left,right,f,braid)
                    actual = [sum(sign*S.prod(tables[name][key] for name,key in terms)
                        for sign,terms in H.hexagon_terms(labels,n,coord,inverse=inverse))
                        for coord in coords]
                    self.assertEqual(actual, list(expected))
                    checked += len(actual)
                    nonzero += sum(value != 0 for value in actual)
                    if inverse:
                        wrong = composed_residual(a,b,c,d,left,right,f,
                                                  lambda x,y,z: inverses[x,y,z])
                        reversed_distinct += expected != wrong
        self.assertEqual(checked, 836)
        self.assertGreater(nonzero, checked//2)
        self.assertGreater(reversed_distinct, 0)

    def test_sparse_dense_selection_and_order(self):
        labels, n = fusion_data(2,3)
        dense = {key:n.get(key,0) for key in product(labels,repeat=3)}
        full = list(H.hexagon_coordinates(labels,n))
        self.assertEqual(full,list(H.hexagon_coordinates(labels,dict(reversed(list(dense.items()))))))
        for inputs in ((0,"x","x"), ("x",)*3):
            for outputs in ([], labels, list(reversed(labels))):
                expected = [c for out in outputs for c in full if c[:3] == inputs and c[3] == out]
                selected = list(H.hexagon_coordinates(labels,n,inputs=inputs,outputs=outputs))
                self.assertEqual(selected,expected)
                for c in selected:
                    for inverse in (False,True):
                        self.assertEqual(list(H.hexagon_terms(labels,n,c,inverse=inverse)),
                                         list(H.hexagon_terms(labels,dense,c,inverse=inverse)))

    def test_invalid_domain_not_empty_success(self):
        for labels,n,selection in (
                ([],{},{}), ([0,0],{},{}), ([0],{(0,0,0):True},{}),
                ([0],{(0,0,0):-1},{}), ([0],{(0,0,1):1},{}),
                ([0],{(0,0):1},{}), ([0,1],{(0,1,1):1},{}),
                ([0],{},{"inputs":(0,0)}), ([0],{},{"inputs":(0,0,1)}),
                ([0],{},{"outputs":(0,0)}), ([0],{},{"outputs":(1,)})):
            with self.subTest(labels=labels,n=n,selection=selection):
                with self.assertRaises(ValueError):
                    list(H.hexagon_coordinates(labels,n,**selection))

    def test_unknowns_and_inverse_matrix_entries_remain_explicit(self):
        n = {(0,0,0):1}
        coord, = H.hexagon_coordinates([0],n)
        terms = list(H.hexagon_terms([0],n,coord,inverse=True))
        self.assertEqual([name for _,row in terms for name,_ in row],
                         ["R_inverse","F","R_inverse","F","R_inverse","F"])
        with self.assertRaises(KeyError):
            for _,row in terms:
                for _,key in row:
                    {}[key]
        with self.assertRaises(ValueError):
            list(H.hexagon_terms([0],n,coord,inverse="false"))


if __name__ == "__main__":
    unittest.main()
