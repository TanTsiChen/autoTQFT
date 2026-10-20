"""Independent round-9 replay; no round-9 producer is imported.

Uses low-pivot row reduction, reconstructs integrality equations before
compression, and checks all saved lift contradictions/complete solutions.
The cubic example is checked with inverse fixed-lattice Grams rather than
the producer's ambient norms.  None of these results closes D9.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import ast
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
N = 40
ONE = (1 << N)-1


def pack(values):
    result = 0
    for i, value in enumerate(values):
        if int(value) % 2:
            result |= 1 << i
    return result


def lowbasis(values):
    pivots = {}
    for value in values:
        while value:
            pivot = value & -value
            if pivot not in pivots:
                pivots[pivot] = value
                break
            value ^= pivots[pivot]
    return [pivots[p] for p in sorted(pivots)]


def rank(values):
    return len(lowbasis(values))


def kernel(values, dimension):
    rows = lowbasis(values)
    pivots = [(row & -row).bit_length()-1 for row in rows]
    result = []
    for i in range(dimension):
        if i in pivots:
            continue
        word = 1 << i
        for row, pivot in reversed(list(zip(rows, pivots))):
            if (row & word).bit_count() % 2:
                word ^= 1 << pivot
        result.append(word)
    return result


def words(basis):
    result = [0]
    for row in basis:
        result += [x ^ row for x in result]
    return result


def same_space(a, b):
    assert rank(a) == rank(b) == rank(a + b)


def check_affine(equations, dimension, particular, homogeneous):
    # Augmented rank and dimension, independent of the producer's pivot order.
    rows = lowbasis(row for row, _ in equations)
    augmented = lowbasis(row | (rhs << dimension) for row, rhs in equations)
    assert len(rows) == len(augmented)
    assert all((row & particular).bit_count() % 2 == rhs for row, rhs in equations)
    assert rank(homogeneous) == len(homogeneous) == dimension-len(rows)
    assert all((row & v).bit_count() % 2 == 0 for row in rows for v in homogeneous)
    return len(rows)


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    old = json.loads((ROOT/"results/round6_bw40_d9.json").read_text())
    frame_data = json.loads((ROOT/"results/round8_d9_frame.json").read_text())
    classes = ast.literal_eval((ROOT/"results/round8_d9_gl5_elementary.gapdata").read_text())
    sections = json.loads((ROOT/"results/round9_d9_sections.json").read_text())
    full_images = json.loads((ROOT/"results/round9_d9_full_images.json").read_text())
    cubic = json.loads((ROOT/"results/round9_d9_quadratic_scope.json").read_text())
    b = sp.Matrix(old["neighbour_basis"])
    frame = sp.Matrix(old["frame_basis"])
    a = b*frame.inv()
    q = a.inv()
    z = np.array((4*a).tolist(), dtype=np.int64)
    qi = np.array(q.tolist(), dtype=np.int64)
    gram_exact = b*b.T/8
    gram = np.array(gram_exact.tolist(), dtype=np.int64)
    c = np.tril(gram, -1) + np.diag(np.diag(gram)//2)
    sign_kernel = frame_data["sign_kernel_basis"]
    labels = frame_data["coordinate_labels_F2_5"]
    locations = {labels[i]: i for i in range(32)}
    identity = tuple(range(N))

    @lru_cache(maxsize=512)
    def integrality(permutation):
        right = qi[list(permutation), :]
        constant = z@right
        assert np.all(constant % 2 == 0)
        return [(sum(int(z[i, k]*right[k, j]) % 2 << k for k in range(N)),
                 int(constant[i, j]//2) % 2) for i in range(N) for j in range(N)]

    checked_sections = 0
    for index, rec in enumerate(sections["records"]):
        h, _, _, _, generators = classes[index]
        assert rec["class_index"] == index and rec["permutation_rank"] == h
        expected = [[locations[([0]+g)[labels[j]]] if j < 32 else j for j in range(N)] for g in generators]
        assert rec["permutations"] == expected
        equations = []
        for i, p in enumerate(expected):
            equations += [(row << (N*i), rhs) for row, rhs in integrality(tuple(p))]
            equations += [(((1 << k) ^ (1 << p[k])) << (N*i), 0) for k in range(N)]
            for j, t in enumerate(expected[:i]):
                assert all(p[t[k]] == t[p[k]] for k in range(N))
                equations += [((((1 << k) ^ (1 << t[k])) << (N*i)) ^
                                (((1 << k) ^ (1 << p[k])) << (N*j)), 0) for k in range(N)]
        assert rec["elementary_signed_section_exists"]
        homogeneous = [int(x) for x in rec["homogeneous_basis"]]
        equation_rank = check_affine(equations, N*h, int(rec["particular"]), homogeneous)
        assert equation_rank == rec["coefficient_rank"]
        same_space([row | (rhs << (N*h)) for row, rhs in equations],
                   [int(row) | (rhs << (N*h)) for row, rhs in rec["equations"]])
        # Solve invariance directly in the forty sign coordinates, not in D coordinates.
        code = frame_data["residue_code_basis"]
        invariant_eq = [x & y for x in code for y in code]
        invariant_eq += [(1 << k) ^ (1 << p[k]) for p in expected for k in range(N)]
        fixed_signs = kernel(invariant_eq, N)
        same_space(fixed_signs, rec["invariant_sign_basis"])
        assert len(fixed_signs) == rec["invariant_sign_rank"]
        translations = [s << (N*i) for s in fixed_signs for i in range(h)]
        conjugations = []
        for s in sign_kernel:
            conjugations.append(sum((s ^ pack((s >> j) & 1 for j in p)) << (N*i)
                                    for i, p in enumerate(expected)))
        discarded = translations + conjugations
        quotient = [int(x) for x in rec["section_quotient_basis"]]
        assert rank(discarded) == rec["combined_discarded_rank"]
        assert rank(translations) == rec["invariant_translation_rank"]
        assert rank(conjugations) == rec["sign_conjugation_rank"]
        same_space(discarded + quotient, homogeneous)
        assert rank(discarded + quotient) == rank(discarded)+len(quotient)
        assert rec["containing_lattice_image_count"] == 2**len(quotient)
        checked_sections += 2**len(quotient)
    assert checked_sections == 516
    print("PASS: all 59 complete signed-section spaces and the 516-image cover", flush=True)

    @lru_cache(maxsize=2048)
    def matrix(mask, permutation):
        signed_z = z.copy()
        for i in range(N):
            if mask >> i & 1:
                signed_z[:, i] *= -1
        numerator = signed_z@qi[list(permutation), :]
        assert np.all(numerator % 4 == 0)
        s = numerator//4
        assert np.array_equal(s@s, np.eye(N, dtype=np.int64))
        assert np.array_equal(s@gram@s.T, gram)
        defect = np.triu((c-s@c@s.T) % 2, 1)
        return s, defect

    def f(defect, row):
        x = np.asarray(row, dtype=np.int64) % 2
        return int(x@defect@x) % 2

    contradictions = 0
    consistent = 0
    toral_bounds = 0
    evaluated_rows = 0
    counts = Counter()
    for rec in full_images["records"]:
        parent = sections["records"][rec["class_index"]]
        parameters = words([int(x) for x in parent["section_quotient_basis"]])
        assert int(rec["section_parameter"]) == parameters[rec["section_index"]]
        phase_section = int(parent["particular"]) ^ int(rec["section_parameter"])
        keys = [(g["sign_mask"], tuple(g["permutation"])) for g in rec["nonnegation_generators"]]
        h = parent["permutation_rank"]
        d = parent["invariant_sign_rank"]
        assert len(keys) == h+d-1
        assert all(p == identity for _, p in keys[:d-1])
        same_space([ONE] + [s for s, _ in keys[:d-1]], parent["invariant_sign_basis"])
        assert keys[d-1:] == [((phase_section >> (N*i)) & ONE, tuple(p)) for i, p in enumerate(parent["permutations"])]
        models = [matrix(*key) for key in keys]
        for i, (s, _) in enumerate(models):
            for t, _ in models[:i]:
                assert np.array_equal(s@t, t@s)

        def equation(origin):
            if origin[0] == "square":
                _, i, k = origin
                s, defect = models[i]
                return (pack(s[k, :]) ^ (1 << k)) << (N*i), f(defect, s[k, :])
            _, i, j, k = origin
            s, ds = models[i]
            t, dt = models[j]
            coefficient = ((pack(t[k, :]) ^ (1 << k)) << (N*i))
            coefficient ^= ((pack(s[k, :]) ^ (1 << k)) << (N*j))
            return coefficient, f(ds, t[k, :]) ^ f(dt, s[k, :])

        if not rec["consistent"]:
            row = rhs = 0
            for saved in rec["contradiction"]:
                value, bit = equation(saved["origin"])
                assert value == int(saved["coefficient"]) and bit == saved["rhs"]
                row ^= value
                rhs ^= bit
                evaluated_rows += 1
            assert row == 0 and rhs == 1
            contradictions += 1
        else:
            origins = []
            for i in range(len(keys)):
                origins += [["square", i, k] for k in range(N)]
                origins += [["commutator", i, j, k] for j in range(i) for k in range(N)]
            equations = [equation(origin) for origin in origins]
            assert len(equations) == rec["equation_count"]
            check_affine(equations, N*len(keys), int(rec["particular"]), [int(x) for x in rec["homogeneous_basis"]])
            fixed = kernel([pack(s[:, j]) ^ (1 << j) for s, _ in models for j in range(N)], N)
            same_space(fixed, rec["fixed_torus_basis"])
            v = np.array([[(x >> j) & 1 for j in range(N)] for x in rec["fixed_torus_basis"]], dtype=np.int64)
            restricted = v@gram@v.T
            assert restricted.tolist() == rec["fixed_torus_gram"]
            # All 118 fixed tori happen to be totally singular: no Arf algorithm is needed here.
            assert np.all(restricted % 2 == 0) and np.all(np.diag(restricted) % 4 == 0)
            assert rec["fixed_torus_quadratic"]["witt_index"] == len(fixed)
            bound = len(keys)+1+len(fixed)
            assert rec["exact_ordinary_lift_rank"] == rec["anomaly_free_rank_upper_from_toral_form"] == bound
            toral_bounds += bound <= 25
            evaluated_rows += len(equations)
            consistent += 1
        counts[rec["class_index"]] += 1
    assert all(counts[r["class_index"]] == r["containing_lattice_image_count"] for r in sections["records"])
    assert contradictions == 398 and consistent == 118 and toral_bounds == 105
    print("PASS: 398 lift contradictions, 118 complete lift spaces, 105 rank bounds", flush=True)

    # Check a full hyperbolic basis and the cubic using the fixed-lattice inverse Gram.
    basis = [x for pair in cubic["hyperbolic_pairs"] for x in pair]
    assert rank(basis) == N
    v = sp.Matrix([[(x >> j) & 1 for j in range(N)] for x in basis])
    hyperbolic = v*gram_exact*v.T
    assert all(hyperbolic[i, i] % 4 == 0 for i in range(N))
    assert all(hyperbolic[i, j] % 2 == int((i ^ j) == 1) for i in range(N) for j in range(N))
    invgram = gram_exact.inv()
    types = []
    for sample in cubic["all_eight_elements"]:
        character = sp.Matrix([(sample["phase_mask"] >> j) & 1 for j in range(N)])
        numerator = sp.Integer(N) if sample["negation"] else 2*(character.T*invgram*character)[0]
        assert numerator % 4 == 0
        value = int(numerator/4) % 2
        assert value == sample["anomaly"]
        word = sample["word"]
        assert value == int((word & 3) == 3 and not (word & 4))
        types.append(value)
    assert sum(types) % 2 == 1
    central = cubic["noncentral_kernel_example"]
    t = sp.Matrix(central["torus_phase_eighths"])
    assert all(int(x) % 8 in (0, 4) for x in frame*b.inv()*t)
    assert any(int(x) % 2 for x in t)
    assert [int(-2*x) % 8 for x in t] == central["commutator_phase_eighths"]
    assert any(int(2*x) % 8 for x in t) and all(int(8*x) % 8 == 0 for x in t)
    assert cubic["toral_only_exact_maximum"] == 20 and cubic["scalar_negation_image_exact_maximum"] == 21
    print("PASS: all eight cubic-example involutions by inverse-Gram arithmetic", flush=True)

    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak *= 1024
    assert peak < 3*1024**3
    files = ["results/round9_d9_sections.json", "results/round9_d9_full_images.json",
             "results/round9_d9_quadratic_scope.json", "results/round8_d9_gl5_elementary.gapdata",
             "results/round8_d9_frame.json", "results/round6_bw40_d9.json"]
    for record in (sections, full_images, cubic):
        for name, digest in record["source_sha256"].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    result = {"status": "PASS_REDUCTIONS_ONLY_NOT_A_D9_MAXIMUM", "full_branch_closed": False,
              "quotient_classes_verified": 59, "containing_lattice_images_verified": 516,
              "inconsistent_full_image_lifts": contradictions, "consistent_full_image_lifts": consistent,
              "full_image_rank26_exclusions_by_toral_bound": toral_bounds,
              "full_image_lift_equations_recomputed": evaluated_rows,
              "remaining_full_images_requiring_anomaly_analysis": 13,
              "proper_subimage_maxima_determined": False,
              "cubic_example_involutions_verified": 7, "scalar_image_exact_maximum": 21,
              "maximum_resident_set_bytes": peak,
              "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}}
    (ROOT/"results/round9_d9_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(result["status"], "peak bytes", peak, flush=True)


if __name__ == "__main__":
    main()
