"""Exact complexified Fourier/reflection equations over Q(zeta_72).

This is the conditional paired presentation, not a normal-form theorem for
arbitrary spherical categories. Reverse coefficients are algebraic variables
eliminated by (A7); they are never conjugates of optimized coordinates.
Both each displayed linear equation and its coefficient-dual equation are
imposed. The inverse dimension t is an indeterminate in the trace equations.
"""
from itertools import product
import argparse
import json
from pathlib import Path
import time

from cypari2 import Pari
from izumi_experiment import Branch
from norm_obstruction import norm_system


class PhaseUnion:
    """Relations x_i=zeta^e x_j, including exact zero-cycle detection."""
    def __init__(self, size):
        self.parent = list(range(size))
        self.phase = [0]*size
        self.zero = set()

    def find(self, i):
        if self.parent[i] == i:
            return i, 0
        p, a = self.find(self.parent[i])
        self.phase[i] = (self.phase[i]+a) % 72
        self.parent[i] = p
        return p, self.phase[i]

    def join(self, i, j, e):
        a, ai = self.find(i)
        b, bj = self.find(j)
        shift = (e+bj-ai) % 72
        if a == b:
            if shift:
                self.zero.add(a)
            return
        self.parent[a], self.phase[a] = b, shift
        if a in self.zero:
            self.zero.add(b)


class ExactLinear:
    def __init__(self):
        self.p = Pari()
        self.p.allocatemem(512_000_000, silent=True)
        self.z = self.p("Mod(x,polcyclo(72))")
        self.zpow = [self.z**j for j in range(72)]
        self.sqrt6 = (self.z**9+self.z**-9)*(self.z**6+self.z**-6)
        assert self.sqrt6**2 == 6
        self.cache = {}

    def phases(self, br):
        assert br.n in (3, 6)
        n = br.n
        sqrtn = self.sqrt6 if n == 6 else self.z**6+self.z**-6
        a = ([(-6*br.bicharacter*g*g+36*br.refinement*g) % 72 for g in range(n)]
             if n == 6 else [(-24*(br.bicharacter*2 % 3)*g*g) % 72 for g in range(n)])
        chi = [[(72//n)*g*q % 72 for q in br.charges] for g in range(n)]
        c = []
        for r in range(br.k):
            gauss = sum(self.zpow[(a[g]+chi[g][r]) % 72] for g in range(n))/sqrtn
            j = next(j for j in range(-11, 13) if gauss == self.zpow[(3*j) % 72])
            c.append((-j+24*br.roots[r]) % 72)
        assert all(c[br.pairing[r]] == c[r] for r in range(br.k))
        return a, chi, c

    @staticmethod
    def sign(v):
        return 0 if v == 1 else 36

    def orbit(self, br, orbit, phases):
        n, k, bar, eps = br.n, br.k, br.pairing, br.signs
        sqrtn = self.sqrt6 if n == 6 else self.z**6+self.z**-6
        a, chi, c = phases
        nodes = [(g, *q) for g in range(n) for q in orbit]
        ids = {node: i for i, node in enumerate(nodes)}
        union = PhaseUnion(len(nodes))

        def rev(node):
            g, r, s, t, u = node
            return ((-g) % n, t, bar[s], r, bar[u]), (
                self.sign(eps[s]*eps[u])+a[g]+chi[g][u]) % 72

        for i, node in enumerate(nodes):
            g, r, s, t, u = node
            # A9 and A7=A8; all phases here are exact powers of zeta_72.
            D = (g, bar[t], bar[u], bar[r], bar[s])
            e9 = (self.sign(eps[r]*eps[s]*eps[t]*eps[u])+c[t]-c[r]
                  -chi[g][r]-chi[g][s]) % 72
            union.join(i, ids[D], e9)
            P, e7 = rev(node)
            Q = ((-g) % n, bar[r], u, bar[t], s)
            e8 = (self.sign(eps[t]*eps[r])+c[r]-c[t]+a[g]+chi[g][r]) % 72
            union.join(ids[P], ids[Q], e8-e7)
            # Coefficient-dual A9, A8, and A7, after eliminating check b.
            PD, eD = rev(D)
            union.join(ids[P], ids[PD], -e9+eD-e7)
            PQ, eQ = rev(Q)
            union.join(i, ids[PQ], -e8+eQ)
            PP, eP = rev(P)
            union.join(i, ids[PP], -e7+eP)
        for i in range(len(nodes)):
            union.find(i)
        roots = sorted({union.find(i)[0] for i in range(len(nodes))}-union.zero)
        col = {r: j for j, r in enumerate(roots)}

        def add(row, node, factor):
            root, e = union.find(ids[node])
            if root in union.zero:
                return
            j = col[root]
            row[j] = row.get(j, 0)+factor*self.zpow[e]
            if row[j] == 0:
                del row[j]

        rows = []
        for node in nodes:
            g, r, s, t, u = node
            F = (g, s, bar[t], bar[r], u)
            e1 = (self.sign(br.epsilon*eps[r]*eps[t])+c[u]+a[g]+chi[g][u]) % 72
            row, dual = {}, {}
            for h in range(n):
                N = (h, r, s, t, u)
                beta = (72//n)*br.bicharacter*g*h % 72
                add(row, N, self.zpow[beta])
                RN, en = rev(N)
                add(dual, RN, self.zpow[(en-beta) % 72])
            add(row, F, -sqrtn*self.zpow[e1])
            RF, ef = rev(F)
            add(dual, RF, -sqrtn*self.zpow[(ef-e1) % 72])
            rows.extend([row, dual])
        # Repeated equivalent orbits are frequent (especially repeated phases).
        key = (len(roots), tuple(tuple((j, str(v)) for j, v in sorted(row.items())) for row in rows))
        if key not in self.cache:
            M = self.p.matrix(len(rows), len(roots),
                              [row.get(j, 0) for row in rows for j in range(len(roots))])
            K = M.matker()
            assert M*K == self.p.matrix(len(rows), K.ncols())
            self.cache[key] = K
        K = self.cache[key]
        values = {}
        for node in nodes:
            root, e = union.find(ids[node])
            values[node] = ([0]*K.ncols() if root in union.zero else
                            [self.zpow[e]*K[col[root], j] for j in range(K.ncols())])
        return values, K.ncols()

    def run(self, br, keep=False):
        phases = self.phases(br)
        _, _, orbits = norm_system(br)
        components, dim = [], 0
        lookup = {}
        for orbit in orbits:
            values, size = self.orbit(br, orbit, phases)
            for node, vals in values.items():
                lookup[node] = (dim, vals)
            components.append((values, size))
            dim += size
        a, chi, c = phases
        trace_rows, rhs = [], []
        for dual in (False, True):
            for kind in (0, 1):
                for i, j in product(range(br.k), repeat=2):
                    row = [self.p(0)]*dim
                    for x in range(br.k):
                        node = (0, x, i, x, j) if kind == 0 else (0, i, x, j, x)
                        factor = 1
                        if dual:
                            g, r, s, t, u = node
                            factor = br.signs[s]*br.signs[u]
                            node = (0, t, br.pairing[s], r, br.pairing[u])
                        offset, vals = lookup.get(node, (0, []))
                        for v, val in enumerate(vals):
                            row[offset+v] += factor*val
                    trace_rows.append(row)
                    rhs.append(-int(i == j))
        T = self.p.matrix(len(rhs), dim, [v for row in trace_rows for v in row])
        aug = self.p.matrix(len(rhs), dim+1,
                            [v for row, b in zip(trace_rows, rhs) for v in row+[-b]])
        K = aug.matker()
        assert aug*K == self.p.matrix(len(rhs), K.ncols())
        affine_column = next((j for j in range(K.ncols()) if K[dim, j] != 0), None)
        result = {"homogeneous_dimension": dim, "field": "Q(zeta_72)",
                  "phase_exponents_mod_72": c, "exact": True}
        if affine_column is None:
            # Dual certificate y*T=0, y*rhs=1. Exact and independently verifiable.
            Y = T.mattranspose().matker()
            y = next([Y[i, j] for i in range(len(rhs))] for j in range(Y.ncols())
                     if sum(Y[i, j]*rhs[i] for i in range(len(rhs))) != 0)
            norm = sum(y[i]*rhs[i] for i in range(len(rhs)))
            y = [v/norm for v in y]
            assert all(sum(y[i]*T[i, j] for i in range(len(rhs))) == 0 for j in range(dim))
            result.update(status="excluded_linear", trace_dual=[str(v.lift()) for v in y])
        else:
            particular = [K[i, affine_column]/K[dim, affine_column] for i in range(dim)]
            assert all(sum(T[i, j]*particular[j] for j in range(dim)) == rhs[i] for i in range(len(rhs)))
            result.update(status="survives_linear", affine_dimension=K.ncols()-1)
            if keep:
                result["particular_coordinates_at_t_1"] = [str(v.lift()) for v in particular]
                self.last_model = (lookup, particular, T.matker(), phases)
        if keep:
            result["basis_nodes"] = {
                ",".join(map(str,node)): [[offset+j, str(v.lift())] for j,v in enumerate(vals) if v != 0]
                for node,(offset, vals) in lookup.items() if any(v != 0 for v in vals)}
            result["trace_matrix"] = [[str(v.lift()) for v in row] for row in trace_rows]
            result["trace_rhs_at_t_1"] = rhs
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--save-bases", action="store_true")
    args = parser.parse_args()
    out = Path("results/associator_6_4")
    manifest = json.loads((out/"paired_branches.json").read_text())
    engine, start = ExactLinear(), time.monotonic()
    done = 0
    with (out/"linear_exact.jsonl").open("w") as f:
        for row in manifest:
            if not args.all and row["integrated_status"].startswith("excluded"):
                continue
            data = row["data"]
            for name in ("charges", "roots", "pairing", "signs"):
                data[name] = tuple(data[name])
            br = Branch(**data)
            record = {"id": br.label(), **engine.run(br, keep=args.save_bases)}
            f.write(json.dumps(record)+"\n")
            f.flush()
            done += 1
            if done % 10 == 0 or done == 1:
                print(json.dumps({"done": done, "seconds": time.monotonic()-start,
                                  "last": br.label(), "result": record["status"],
                                  "dim": record["homogeneous_dimension"]}), flush=True)
            if args.limit and done >= args.limit:
                break


if __name__ == "__main__":
    main()
