"""VOA square/commutator checks for the 516 containing lattice images.

An impossible containing image does NOT exclude its proper subgroups.
Global negation belongs to each containing image, so its lift may be
normalized to the canonical one and the remaining lift phases are signs.
"""
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from algebra import affine_solve, echelon, nullspace, pack, quadratic_index, rank, reduce, span

ROOT = Path(__file__).resolve().parents[1]
N = 40
ONE = (1 << N) - 1


def peak_bytes():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak if sys.platform == "darwin" else 1024*peak


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    source = json.loads((ROOT / "results/round6_bw40_d9.json").read_text())
    sections = json.loads((ROOT / "results/round9_d9_sections.json").read_text())
    a = sp.Matrix(source["neighbour_basis"]) * sp.Matrix(source["frame_basis"]).inv()
    z = np.array((4*a).tolist(), dtype=np.int64)
    inverse = np.array(a.inv().tolist(), dtype=np.int64)
    b = sp.Matrix(source["neighbour_basis"])
    gram = np.array((b*b.T/8).tolist(), dtype=np.int64)
    cocycle = np.tril(gram, -1) + np.diag(np.diag(gram)//2)
    identity = tuple(range(N))

    @lru_cache(maxsize=4096)
    def model(mask, permutation):
        signs = np.array([1-2*((mask >> i) & 1) for i in range(N)], dtype=np.int64)
        numerator = (z*signs) @ inverse[list(permutation), :]
        assert np.all(numerator % 4 == 0)
        s = numerator // 4
        assert np.array_equal(s@s, np.eye(N, dtype=np.int64))
        assert np.array_equal(s@gram@s.T, gram)
        d = (cocycle - s@cocycle@s.T) % 2
        return s, [pack(row) for row in s], [pack(d[i, i+1:]) << (i+1) for i in range(N)]

    def correction(rows, x):
        result = 0
        work = x
        while work:
            bit = work & -work
            i = bit.bit_length()-1
            result ^= (rows[i] & x).bit_count() % 2
            work ^= bit
        return result

    @lru_cache(maxsize=8192)
    def pair_rhs(left_key, right_key):
        _, left, fl = model(*left_key)
        _, right, fr = model(*right_key)
        return tuple(correction(fl, right[k]) ^ correction(fr, left[k]) for k in range(N))

    records = []
    for rec in sections["records"]:
        if not rec["elementary_signed_section_exists"]:
            continue
        sign_basis = [ONE]
        for s in rec["invariant_sign_basis"]:
            if reduce(s, echelon(sign_basis)):
                sign_basis.append(s)
        assert rank(sign_basis) == rec["invariant_sign_rank"]
        assert rank(sign_basis + rec["invariant_sign_basis"]) == len(sign_basis)
        particular = int(rec["particular"])
        quotient = [int(row) for row in rec["section_quotient_basis"]]
        for section_index, delta in enumerate(span(quotient)):
            section = particular ^ delta
            keys = [(s, identity) for s in sign_basis[1:]]
            keys += [((section >> (N*i)) & ONE, tuple(p)) for i, p in enumerate(rec["permutations"])]
            variables = N*len(keys)
            models = [model(*key) for key in keys]
            equations = []
            origins = []
            for i, (s, rows, fs) in enumerate(models):
                for k, row in enumerate(rows):
                    equations.append(((row ^ (1 << k)) << (N*i), correction(fs, row)))
                    origins.append(["square", i, k])
                for j, (t, trows, ft) in enumerate(models[:i]):
                    assert np.array_equal(s@t, t@s)
                    rhs = pair_rhs(keys[i], keys[j])
                    for k in range(N):
                        row = ((trows[k] ^ (1 << k)) << (N*i))
                        row ^= ((rows[k] ^ (1 << k)) << (N*j))
                        equations.append((row, rhs[k]))
                        origins.append(["commutator", i, j, k])
            solution = affine_solve(equations, variables, certificate=True)
            out = {"class_index": rec["class_index"], "section_index": section_index,
                   "section_parameter": str(delta), "lattice_image_rank": len(keys)+1,
                   "normalized_global_negation": True,
                   "nonnegation_generators": [{"sign_mask": mask, "permutation": list(p)} for mask, p in keys],
                   "variables": variables, "equation_count": len(equations),
                   "consistent": solution["consistent"], "proper_subgroups_excluded": False}
            if solution["consistent"]:
                fixed = nullspace([pack(s[:, j]) ^ (1 << j)
                                   for s, _, _ in models for j in range(N)], N)
                vectors = np.array([[(row >> j) & 1 for j in range(N)] for row in fixed],
                                   dtype=np.int64).reshape(len(fixed), N)
                fixed_gram = (vectors@gram@vectors.T).tolist()
                quadratic = quadratic_index(fixed_gram)
                out.update({"status": "FULL_IMAGE_LIFTS_ANOMALY_UNRESOLVED",
                            "coefficient_rank": solution["rank"], "affine_dimension": solution["dimension"],
                            "particular": str(solution["particular"]),
                            "homogeneous_basis": [str(row) for row in solution["kernel"]],
                            "fixed_torus_basis": fixed, "fixed_torus_gram": fixed_gram,
                            "fixed_torus_quadratic": quadratic,
                            "exact_ordinary_lift_rank": len(keys)+1+len(fixed),
                            "anomaly_free_rank_upper_from_toral_form": len(keys)+1+quadratic["witt_index"]})
            else:
                used = solution["contradiction_rows"]
                out.update({"status": "NO_ELEMENTARY_VOA_LIFT_OF_FULL_IMAGE",
                            "contradiction": [{"origin": origins[i], "coefficient": str(equations[i][0]),
                                               "rhs": equations[i][1]} for i in used]})
            records.append(out)
        print("class", rec["class_index"], "images", rec["containing_lattice_image_count"],
              "cumulative", len(records), "liftable", sum(r["consistent"] for r in records), flush=True)
        assert peak_bytes() < 3*1024**3

    result = {"status": "FULL_CONTAINING_IMAGE_LIFT_CHECK_ONLY", "branch": "D9",
              "full_branch_closed": False, "images_checked": len(records),
              "images_with_elementary_VOA_lift": sum(r["consistent"] for r in records),
              "images_without_elementary_VOA_lift": sum(not r["consistent"] for r in records),
              "full_images_ruled_out_at_rank26_by_toral_bound": sum(r.get("anomaly_free_rank_upper_from_toral_form", 40) <= 25 for r in records),
              "maximum_resident_set_bytes": peak_bytes(), "records": records,
              "limitation": "Elementary subgroups need not project onto a containing image. These contradictions do not exclude any quotient class or its proper lattice subimages.",
              "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                                 for name in ["results/round6_bw40_d9.json", "results/round9_d9_sections.json"]}}
    (ROOT / "results/round9_d9_full_images.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["status"], result["images_without_elementary_VOA_lift"], "inconsistent images", flush=True)


if __name__ == "__main__":
    main()
