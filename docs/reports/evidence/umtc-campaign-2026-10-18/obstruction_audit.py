"""Independently audit one fixed-partial-F obstruction, not a fusion ring.

Read selected original JSON members without extracting the stopped campaign.
Reconstruct five entire multiplicity contractions; do not import its arithmetic,
constructors, saved equation coefficients, elimination code or success flags.
SymPy owns exact Q(zeta35) arithmetic; Arb only certifies the chosen real signs.
This is a finite receiving experiment, not a second maintained verifier.
"""
import argparse
from dataclasses import dataclass
from functools import cache
from itertools import product
import gzip
import json
from pathlib import Path
import resource
import sys
import tarfile
import time

import sympy as S
from sympy.polys.matrices import DomainMatrix
from flint import acb, ctx, fmpq


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def selected(archive_path, names):
    result = {}
    with tarfile.open(archive_path, "r|gz") as archive:
        for entry in archive:
            if entry.name in names:
                require(entry.isfile() and entry.name not in result, "invalid selected member")
                with archive.extractfile(entry) as stream:
                    if entry.name.endswith(".json.gz"):
                        with gzip.GzipFile(fileobj=stream) as decoded:
                            result[entry.name] = json.load(decoded, object_pairs_hook=unique)
                    else:
                        result[entry.name] = json.load(stream, object_pairs_hook=unique)
                if len(result) == len(names):
                    break
    require(set(result) == set(names), "selected original input is missing")
    return result


class Radicals:
    """Finite sums c_m sqrt(product r_i), with verified positive relations."""
    def __init__(self, records):
        x = S.Symbol("x")
        self.K = S.QQ.alg_field_from_poly(S.Poly(S.cyclotomic_poly(35, x), x), alias="z")
        self.one = {0: self.K.one}
        self.conjugates = [self.K.unit ** (-i) for i in range(24)]
        self.relations = {}
        self.roots = [self.dec(row["radicand"]) for row in records]
        require(len(set(self.roots)) == len(self.roots), "duplicate global radicands")
        for r in self.roots:
            self.positive(r)
        self.indices = {r: i for i, r in enumerate(self.roots)}

    def dec(self, coefficients):
        require(all(isinstance(p, list) and len(p) == 2 and
                    all(type(v) is int for v in p) and p[1] != 0
                    for p in coefficients), "expected rational coefficient pairs")
        return self.K.new([S.QQ(*p) for p in reversed(coefficients)]) * self.K.one

    def enc(self, value):
        return [[int(c.numerator), int(c.denominator)] for c in reversed(value.to_list())]

    def conjugate(self, value):
        return sum((c * self.conjugates[i] for i, c in enumerate(reversed(value.to_list()))),
                   self.K.zero)

    def positive(self, value):
        require(value == self.conjugate(value), "value is not exactly real")
        with ctx.workprec(256):
            z, v = (acb(2) / 35).exp_pi_i(), acb(0)
            for p, q in reversed(self.enc(value)):
                v = v * z + acb(fmpq(p, q))
            require(v.real > 0, "positive real sign not certified")
            return str(v.real)

    @cache
    def square(self, mask):
        require(0 <= mask < (1 << len(self.roots)), "radical index out of range")
        return S.prod((r for i, r in enumerate(self.roots) if mask & (1 << i)),
                      start=self.K.one)

    def ids(self, indices):
        require(len(set(indices)) == len(indices) and
                all(type(i) is int and 0 <= i < len(self.roots) for i in indices),
                "invalid square-free radical coordinates")
        return sum(1 << i for i in indices)

    def relation(self, mask, root):
        require(mask > 0, "empty radical relation")
        self.positive(root)
        require(root * root == self.square(mask), "incorrect radical square relation")
        pivot = mask.bit_length() - 1
        require(pivot not in self.relations, "duplicate relation pivot")
        self.relations[pivot] = mask, root

    def normal(self, value):
        result = {}
        for mask, c in value.items():
            for pivot, (rel, root) in sorted(self.relations.items(), reverse=True):
                if mask & (1 << pivot):
                    c *= self.square(mask & rel) / root
                    mask ^= rel
            result[mask] = result.get(mask, self.K.zero) + c
        return {m: c for m, c in result.items() if c}

    def add(self, a, b):
        out = a.copy()
        for m, c in b.items():
            out[m] = out.get(m, self.K.zero) + c
        return self.normal(out)

    def mul(self, a, b):
        out = {}
        for (m, c), (n, d) in product(a.items(), b.items()):
            out[m ^ n] = out.get(m ^ n, self.K.zero) + c*d*self.square(m & n)
        return self.normal(out)

    def inverse(self, value):
        require(len(value) == 1, "expected a nonzero single radical monomial")
        mask, c = next(iter(value.items()))
        return self.normal({mask: self.K.one / (c*self.square(mask))})

    def nonzero_monomial(self, value):
        """Certify this value, without assuming all radical relations are known."""
        value = self.normal(value)
        require(len(value) == 1, "nonzero proof requires one radical monomial")
        mask, c = next(iter(value.items()))
        return self.positive(c * self.conjugate(c) * self.square(mask))

    def expression(self, records, local_roots=None):
        out = {}
        for term in records:
            v = {0: self.dec(term["coefficient"])}
            for i in term["positive_root_ids"]:
                if local_roots is None:
                    require(type(i) is int and 0 <= i < len(self.roots), "bad radical index")
                    factor = {1 << i: self.K.one}
                else:
                    require(type(i) is int and 0 <= i < len(local_roots), "bad local radical index")
                    r = local_roots[i]
                    factor = self.one if r == self.K.one else {1 << self.indices[r]: self.K.one}
                v = self.mul(v, factor)
            out = self.add(out, v)
        return out


def contractions(N, row):
    """Source-row entries of the two versus three forward reassociations."""
    a, b, c, d = row["inputs"]
    t = row["output"]
    f, g, u, v, w = row["left_path"]
    ell, k, x, y, z = row["right_path"]
    require(1 <= u <= N[a][b][f] and 1 <= v <= N[f][c][g] and
            1 <= w <= N[g][d][t] and 1 <= x <= N[c][d][ell] and
            1 <= y <= N[b][ell][k] and 1 <= z <= N[a][k][t], "inadmissible path")
    terms = []
    for j in range(1, N[f][ell][t] + 1):
        terms.append((1, ((f, c, d, t, g, ell, v, w, x, j),
                          (a, b, ell, t, f, k, u, j, y, z))))
    for h in range(len(N)):
        for i, j, q in product(range(1, N[b][c][h] + 1),
                               range(1, N[a][h][g] + 1),
                               range(1, N[h][d][k] + 1)):
            terms.append((-1, ((a, b, c, g, f, h, u, v, i, j),
                               (a, h, d, t, g, k, j, w, q, z),
                               (b, c, d, k, h, ell, i, q, x, y))))
    return terms


def equation(Q, terms, F, released=frozenset()):
    out = {}
    for sign, keys in terms:
        coefficient, unknown = {0: sign * Q.K.one}, []
        for key in keys:
            if key not in F or key in released:
                unknown.append(key)  # Omitted F is a free variable, not zero.
            else:
                coefficient = Q.mul(coefficient, F[key])
        monomial = tuple(sorted(unknown))
        out[monomial] = Q.add(out.get(monomial, {}), coefficient)
    return {m: c for m, c in out.items() if c}


def combination(Q, rows, weights):
    out = {}
    for row, weight in zip(rows, weights):
        for monomial, c in row.items():
            out[monomial] = Q.add(out.get(monomial, {}), Q.mul(weight, c))
    return {m: c for m, c in out.items() if c}


def certified_nonconstant_count(Q, row):
    """Count supported nonzero symbolic coefficients, not unreduced expressions."""
    coefficients = [c for monomial, c in row.items() if monomial]
    for c in coefficients:
        Q.nonzero_monomial(c)
    return len(coefficients)


@dataclass
class PartialProblem:
    """Selected original equations and values, not a complete F table."""
    Q: Radicals
    certificate: dict
    contexts: list
    contractions: list
    weights: list
    F: dict
    provenance: dict
    stored_count: int
    N: list


def load_problem(archive_root):
    """Stream the same eight originals and check their exact shared context."""
    prefix = "work/rank11-relative-phase-repair-v2/data/"
    sources = [prefix + f"rank11-{s}.json" for s in (
        "common-unitary-gauge-pilot-v1", "common-unitary-gauge-remaining-v1",
        "repaired-mixed-extension-v1", "repaired-mixed-rotation-v1")]
    cert_name = "data/rank11-mixed-pentagon-linear-obstruction-v3.json"
    rows_name = "data/rank11-mixed-pentagon-repaired-linear-v2.json"
    originals = selected(archive_root / "member-14.tar.gz", sources + [cert_name, rows_name])
    extra = selected(archive_root / "member-13.tar.gz", ["data/rank11-cyclotomic-descent-v2.json"])
    extra = next(iter(extra.values()))
    N = next(iter(selected(archive_root / "member-19.tar.gz",
                          ["data/nrw-rank11-13-1-v1.json"]).values()))["N"]
    print("selected originals read; no archive extraction", file=sys.stderr, flush=True)
    n = len(N)
    require(n == 11 and all(len(p) == n and all(len(r) == n for r in p) for p in N), "N shape")
    require(all(type(v) is int and v >= 0 for p in N for r in p for v in r), "N coefficients")
    # This local proof uses a single unit convention, verified from N itself.
    require(all(N[0][a][b] == N[a][0][b] == int(a == b) for a, b in product(range(n), repeat=2)),
            "unit is not 0")
    require(all(sum(N[a][b][e]*N[e][c][d] for e in range(n)) ==
                sum(N[b][c][e]*N[a][e][d] for e in range(n))
                for a, b, c, d in product(range(n), repeat=4)), "N is not associative")
    cert = originals[cert_name]
    Q = Radicals(cert["positive_roots"])
    require([Q.dec(r["radicand"]) for r in extra["positive_roots"]] == Q.roots,
            "extra relations refer to different radicals")
    rotation = originals[sources[-1]]
    for rel in rotation["additional_positive_radical_relations"]:
        Q.relation(Q.ids(rel["positive_root_ids"]), Q.dec(rel["equals_base_field"]))
    for rel in extra["additional_positive_root_relations"]:
        Q.relation(int(rel["radical_mask"]), Q.dec(rel["equals_base_field"]))
    selected_rows, weights, contexts = [], [], []
    for term in cert["inconsistency"]["equation_combination"]:
        i = term["index"]
        raw = originals[rows_name]["linear_equations"][i]
        context = {k: raw[k] for k in ("inputs", "output", "left_path", "right_path")}
        contexts.append(dict(index=i, **context))
        selected_rows.append(contractions(N, context))
        scale = {Q.ids(cert["row_scales"][i]): Q.K.one}
        weights.append(Q.mul({0: Q.dec(term["coefficient"])}, Q.inverse(scale)))
    needed = {key for row in selected_rows for _, keys in row for key in keys}
    F, provenance = {}, {}
    stored_count = 0
    for source in sources:
        raw = originals[source]
        roots = [Q.dec(r["radicand"]) for r in raw["positive_roots"]]
        for block in raw["F_blocks"]:
            a, b, c = block["inputs"]
            d = block["output"]
            L, R, matrix = block["left_paths"], block["right_paths"], block["F"]
            require(len(matrix) == len(L) and all(len(r) == len(R) for r in matrix), "F shape")
            stored_count += len(L)*len(R)
            for i, (e, al, be) in enumerate(L):
                for j, (f, ga, de) in enumerate(R):
                    key = a, b, c, d, e, f, al+1, be+1, ga+1, de+1
                    if key in needed:
                        require(key not in F, "duplicate selected F coordinate")
                        F[key] = Q.expression(matrix[i][j], roots)
                        provenance[key] = source
    for key in needed:
        a, b, c, d, e, f, al, be, ga, de = key
        require(1 <= al <= N[a][b][e] and 1 <= be <= N[e][c][d] and
                1 <= ga <= N[b][c][f] and 1 <= de <= N[a][f][d], "inadmissible F coordinate")
        if 0 in (a, b, c):
            unit = ((e == b and f == d and be == ga) if a == 0 else
                    (e == a and f == c and be == de) if b == 0 else
                    (e == d and f == b and al == de))
            value = {0: Q.K.one} if unit else {}
            require(key not in F or F[key] == value, "contradictory supplied unit F")
            F[key] = value
    return PartialProblem(Q, cert, contexts, selected_rows, weights, F,
                          provenance, stored_count, N)


def audit(archive_root):
    started = time.monotonic()
    problem = load_problem(archive_root)
    Q, cert, contexts = problem.Q, problem.certificate, problem.contexts
    selected_rows, weights = problem.contractions, problem.weights
    F, provenance, stored_count = problem.F, problem.provenance, problem.stored_count
    rows = [equation(Q, terms, F) for terms in selected_rows]
    require(all(len(m) <= 1 for row in rows for m in row), "selected equations are not linear")
    unknowns = sorted({m[0] for row in rows for m in row if m})
    combined = combination(Q, rows, weights)
    require(set(combined) == {()}, "certificate does not eliminate every unknown")
    residual = combined[()]
    wanted = Q.expression(cert["inconsistency"]["residual"])
    # The actual producer's RHS convention is the opposite of LHS minus RHS.
    require(not Q.add(residual, wanted) and len(residual) == 1, "wrong residual sign or shape")
    mask, coefficient = next(iter(residual.items()))
    norm = coefficient * Q.conjugate(coefficient) * Q.square(mask)
    require(norm == Q.dec(cert["inconsistency"]["squared_norm"]), "wrong squared norm")
    interval = Q.positive(norm)
    print("all five contractions independently reconstructed; exact nonzero residual", file=sys.stderr, flush=True)

    # Normalize the four unknowns by the residual radical and the five rows by
    # their recorded nonzero scales. The resulting 5x4 system is entirely in K.
    def base(value):
        require(not value or set(value) == {0}, "normalization did not descend to K")
        return value.get(0, Q.K.zero)
    A, b = [], []
    for row, context in zip(rows, contexts):
        inverse_scale = Q.inverse({Q.ids(cert["row_scales"][context["index"]]): Q.K.one})
        A.append([base(Q.mul(inverse_scale, row.get((u,), {}))) for u in unknowns])
        b.append(-base(Q.mul(Q.mul(inverse_scale, row.get((), {})), Q.inverse({mask: Q.K.one}))))
    def rank(matrix):
        return len(DomainMatrix(matrix, (len(matrix), len(matrix[0])), Q.K).rref()[1])
    augmented = [r + [c] for r, c in zip(A, b)]
    require(len(rows) == 5 and len(unknowns) == 4 and rank(A) == 4 and rank(augmented) == 5,
            "expected exact inconsistent 5x4 system")
    deletion_ranks = []
    for i in range(5):
        r = rank([row for j, row in enumerate(A) if j != i])
        s = rank([row for j, row in enumerate(augmented) if j != i])
        require(r == s == 4, "a four-equation subset is not consistent")
        deletion_ranks.append([r, s])

    # Adverse witnesses must not inherit the archived Boolean verdict.
    controls = []
    for i in range(5):
        changed = weights.copy()
        changed[i] = Q.add(changed[i], Q.one)
        require(certified_nonconstant_count(Q, combination(Q, rows, changed)),
                "altered weight still cancels")
        controls.append(f"altered_weight_{i}")
    fixed = sorted(provenance)
    essential, release_coefficients = [], 0
    for key in fixed:
        released = [equation(Q, terms, F, frozenset([key])) for terms in selected_rows]
        count = certified_nonconstant_count(Q, combination(Q, released, weights))
        if count:
            essential.append(key)
            release_coefficients += count
    require(essential, "certificate has no fixed-F dependence")
    controls.append("fixed_F_release_exposes_unknowns")
    for label, action in (
        ("negative_radical_branch", lambda: Q.positive(-Q.roots[0])),
        ("inexact_coefficient", lambda: Q.dec([[0.5, 1]])),
        ("wrong_radical_square", lambda: Q.relation(1, Q.K.one)),
    ):
        try:
            action()
        except ValueError:
            controls.append(label)
        else:
            raise AssertionError(f"accepted {label}")
    return dict(scope="fixed early partial F only; not later tables or fusion-ring nonexistence",
                independent_equation_and_field_implementation=True,
                source_F_coordinates=stored_count, selected_contraction_terms=[len(t) for t in selected_rows],
                fixed_F_coordinates=len(fixed), normalized_unit_coordinates=len(F)-len(fixed),
                selected_equations=contexts, unknown_coordinates=unknowns,
                coefficient_rank=4, augmented_rank=5, delete_one_ranks=deletion_ranks,
                radical_relations_verified=len(Q.relations), positive_radicands_verified=len(Q.roots),
                fixed_F_support=[dict(coordinate=k, source=provenance[k]) for k in fixed],
                single_coordinate_release_breaks_this_certificate=essential,
                certified_nonzero_release_coefficients=release_coefficients,
                squared_norm=Q.enc(norm), squared_norm_positive_interval=interval,
                controls=controls, complete_category=False, ring_nonexistence=False,
                later_partial_tables_checked=False, novelty_claim=False,
                seconds=time.monotonic()-started,
                maxrss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.archives)
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("fixed_F_support", "single_coordinate_release_breaks_this_certificate",
                                   "squared_norm", "selected_equations")}, indent=2))


if __name__ == "__main__":
    main()
