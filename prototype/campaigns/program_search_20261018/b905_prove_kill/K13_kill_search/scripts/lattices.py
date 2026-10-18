"""Positive lattice models and exact row-coordinate lift equations."""
from dataclasses import dataclass
from math import lcm
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp
from algebra import bits, pack, rank, nullspace, affine_solve, quadratic_index


def row_hnf(M, determinant_multiple=None):
    den = lcm(*[int(x.q) for x in M])
    Z = sp.Matrix([[int(x * den) for x in row] for row in M.tolist()])
    return hermite_normal_form(Z.T, D=determinant_multiple).T / den


def integer_kernel(M):
    """Full integer column kernel, with unimodular Smith certificate."""
    if M.rows == 0 or not any(M):
        return sp.eye(M.cols)
    den = lcm(*[int(x.q) for x in M])
    dm = DomainMatrix.from_Matrix(M * den).convert_to(sp.ZZ)
    D, S, T = smith_normal_decomp(dm)
    D, S, T = [x.to_Matrix() for x in (D, S, T)]
    r = sum(D[i, i] != 0 for i in range(min(D.shape)))
    U = T[:, r:]
    assert M * U == sp.zeros(M.rows, U.cols)
    return U


@dataclass
class Lattice:
    name: str
    B: sp.Matrix  # rows in ambient Euclidean coordinates
    scale: sp.Rational = sp.Rational(1)

    def __post_init__(self):
        self.n = self.B.rows
        self.Binv = self.B.inv()
        self.G = self.scale * self.B * self.B.T
        assert all(x.q == 1 for x in self.G)
        assert all(self.G[i, i] % 2 == 0 for i in range(self.n))
        assert self.G.det() == 1
        self.C = sp.Matrix(self.n, self.n, lambda i, j:
                           self.G[i, j] if i > j else self.G[i, i] / 2 if i == j else 0)
        self._cocycle_cache = {}
        self._fixed_cache = {}
        self._sign_cache = {}

    def sign(self, mask):
        if mask in self._sign_cache:
            return self._sign_cache[mask]
        signs = sp.diag(*[-1 if mask >> i & 1 else 1 for i in range(self.n)])
        S = self.B * signs * self.Binv
        assert all(x.q == 1 for x in S), (self.name, "nonintegral sign", mask)
        assert S * self.G * S.T == self.G
        self._sign_cache[mask] = S
        return S

    def permutation(self, perm):
        A = sp.zeros(self.n)
        for i, j in enumerate(perm):
            A[i, j] = 1
        S = self.B * A * self.Binv
        if any(x.q != 1 for x in S):
            return None
        assert S * self.G * S.T == self.G
        return S

    def fixed_rows(self, S):
        key = tuple(S)
        if key not in self._fixed_cache:
            self._fixed_cache[key] = integer_kernel((S - sp.eye(self.n)).T).T
        return self._fixed_cache[key]

    def fixed_binary(self, generators):
        equations = []
        for S in generators:
            M = S - sp.eye(self.n)
            equations += [pack(M[:, j]) for j in range(self.n)]
        return nullspace(equations, self.n)

    def cocycle_rows(self, S):
        key = tuple(S)
        if key in self._cocycle_cache:
            return self._cocycle_cache[key]
        D = self.C - S * self.C * S.T
        out = [sum((int(D[i, j]) & 1) << j for j in range(i + 1, self.n))
               for i in range(self.n)]
        self._cocycle_cache[key] = out
        return out

    def F(self, S, row):
        D = self.cocycle_rows(S)
        x = pack(row)
        return sum(((x >> i) & 1) * ((D[i] & x).bit_count() & 1)
                   for i in range(self.n)) & 1

    def phase_system(self, generators, traces=True, standard=False, certificate_data=False):
        """Canonical -I included separately; all other phases are signs.

        This is exhaustive for images containing scalar negation after
        torus conjugation. Generators supplied here omit scalar negation.
        """
        n, b = self.n, len(generators)
        I = sp.eye(n)
        eq = []
        Fs = [self.cocycle_rows(S) for S in generators]
        def f(i, row):
            x = pack(row)
            return sum(((x >> k) & 1) * ((Fs[i][k] & x).bit_count() & 1)
                       for k in range(n)) & 1
        for i, S in enumerate(generators):
            assert S * S == I
            for k in range(n):
                eq.append((pack((I + S)[k, :]) << (i * n), f(i, S[k, :])))
            for j in range(i):
                T = generators[j]
                assert S * T == T * S
                for k in range(n):
                    row = (pack((I + T)[k, :]) << (i * n)) ^ (pack((I + S)[k, :]) << (j * n))
                    eq.append((row, f(i, T[k, :]) ^ f(j, S[k, :])))
            if standard:
                U = self.fixed_rows(S)
                for k in range(U.rows):
                    eq.append((pack(U[k, :]) << (i * n), f(i, U[k, :])))
        sol = affine_solve(eq, n * b, certificate=traces)
        sol["variable_count"] = n * b
        sol["equation_count"] = len(eq)
        if not sol["consistent"]:
            rows = sol["contradiction_rows"]
            sol["contradiction"] = [[str(eq[i][0]), eq[i][1]] for i in rows]
        else:
            fdim = len(self.fixed_binary(generators))
            sol["fixed_torus_dimension"] = fdim
            if not standard:
                sol["section_quotient_dimension"] = sol["dimension"] - fdim * b
            sol["generator_phases"] = [bits((sol["particular"] >> (i * n)), n) for i in range(b)]
        if certificate_data:
            sol['equations'] = [[str(row), rhs] for row, rhs in eq]
        else:
            sol.pop("kernel", None)
        return sol

    def type_numerator(self, S, t, fixed=None):
        U = self.fixed_rows(S) if fixed is None else fixed
        if not U.rows:
            return sp.Rational(self.n)
        H = U * self.G * U.T
        char = sp.Matrix([(sum(int(U[j, k]) * t[k] for k in range(self.n))
                          + self.F(S, U[j, :])) & 1 for j in range(U.rows)])
        return self.n - U.rows + 2 * (char.T * H.inv() * char)[0]

    def serialize(self):
        return {"name": self.name, "n": self.n, "scale": str(self.scale),
                "B": [[str(v) for v in row] for row in self.B.tolist()],
                "G": [[int(v) for v in row] for row in self.G.tolist()]}


def construction_a(name, code, n):
    M = sp.Matrix([bits(x, n) for x in code]).col_join(2 * sp.eye(n))
    return Lattice(name, row_hnf(M), sp.Rational(1, 2))


def bw(m=5):
    n = 1 << m
    B = sp.Matrix(n, n, lambda i, j: 2 ** ((m - int(i).bit_count() + 1) // 2)
                  if int(j) & int(i) == int(j) else 0)
    return Lattice(f"BW{n}", B, sp.Rational(1, 2 ** ((m + 1) // 2)))


def droot(n):
    return row_hnf(sp.Matrix([[int(j == i) - int(j == n - 1) for j in range(n)]
                             for i in range(n - 1)] + [[2 * int(j == n - 1) for j in range(n)]]))


def d_graph(name, sizes, adjacency):
    """D_(4m) graph glue; spinor representatives s,t of norm n/4."""
    J = sp.diag(*[droot(n) for n in sizes])
    offsets = [sum(sizes[:i]) for i in range(len(sizes))]
    glue = []
    for i in range(len(sizes)):
        row = [sp.Rational(0)] * sum(sizes)
        for j, n in enumerate(sizes):
            a, b = int(adjacency[i][j]), int(i == j)
            for k in range(n):
                row[offsets[j] + k] = sp.Rational(a + (b if k else -b), 2)
        glue.append(row)
    # The numerator lattice contains 2J, whose determinant is 2^(c+h).
    # Modular HNF prevents coefficient explosion on dense graph designs.
    return Lattice(name, row_hnf(J.col_join(sp.Matrix(glue)),
                                 determinant_multiple=2**(sum(sizes)+len(sizes))))


def even_neighbor(L, residue):
    """Exact Kneser 2-neighbour for a nonzero singular residue of L/2L."""
    n = L.n
    v = sp.Matrix(1, n, bits(residue, n))
    norm = (v * L.G * v.T)[0]
    assert norm % 4 == 0
    pair = v * L.G
    j = next(j for j in range(n) if pair[j] % 2)
    if norm % 8:
        v[j] += 2
    assert (v * L.G * v.T)[0] % 8 == 0
    M = sp.eye(n)
    for i in range(n):
        if i != j and pair[i] % 2:
            M[i, j] = -1
    M[j, j] = 2
    N = row_hnf(M.col_join(v / 2))
    return Lattice(L.name + f"_neighbor_{residue:x}", N * L.B, L.scale), N
