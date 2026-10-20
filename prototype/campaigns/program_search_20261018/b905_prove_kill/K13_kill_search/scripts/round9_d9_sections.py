"""Complete signed *lattice* sections over the 59 GL(5,2) images.

This is the lattice step, before VOA phases and anomalies.  A consistent
class is not a closed anomaly-free rank problem.  No toral kernel is fixed.
The quotient by invariant-sign translations and sign conjugation covers
every elementary lattice image, by containment, with no witness restriction.
"""
from collections import Counter
from pathlib import Path
import ast
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from algebra import affine_solve, echelon, nullspace, pack, parity, rank, reduce, span

ROOT = Path(__file__).resolve().parents[1]
MEMORY_LIMIT = 3 * 1024**3


def resident_bytes():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak if sys.platform == "darwin" else 1024*peak


def pull(mask, permutation):
    return sum(((mask >> j) & 1) << i for i, j in enumerate(permutation))


def quotient_basis(kernel, discarded):
    basis = echelon(discarded)
    assert all(reduce(row, echelon(kernel)) == 0 for row in basis)
    quotient = []
    for row in kernel:
        value = reduce(row, basis)
        if value:
            quotient.append(value)
            basis = echelon(basis + [value])
    assert len(basis) == len(kernel)
    return quotient


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    source = json.loads((ROOT / "results/round6_bw40_d9.json").read_text())
    frame_data = json.loads((ROOT / "results/round8_d9_frame.json").read_text())
    classes = ast.literal_eval((ROOT / "results/round8_d9_gl5_elementary.gapdata").read_text())
    a = sp.Matrix(source["neighbour_basis"]) * sp.Matrix(source["frame_basis"]).inv()
    q = a.inv()
    assert all(x.q == 1 for x in 4*a) and all(x.q == 1 for x in q)
    z = np.array((4*a).tolist(), dtype=np.int64)
    inverse = np.array(q.tolist(), dtype=np.int64)
    zrows = [pack(row) for row in z.tolist()]
    signs = frame_data["sign_kernel_basis"]
    labels = frame_data["coordinate_labels_F2_5"]
    locations = {labels[j]: j for j in range(32)}
    cache = {}

    def lift_equations(permutation):
        key = tuple(permutation)
        if key not in cache:
            pw = inverse[permutation, :]
            constant = z @ pw
            assert np.all(constant % 2 == 0)
            columns = [pack(pw[:, j]) for j in range(40)]
            equations = [(zrows[i] & columns[j], int(constant[i, j] // 2) % 2)
                         for i in range(40) for j in range(40)]
            solution = affine_solve(equations, 40)
            assert solution["consistent"] and solution["dimension"] == 24
            assert rank(signs + solution["kernel"]) == 24
            independent = echelon(row for row, _ in equations)
            cache[key] = [(row, parity(row & solution["particular"])) for row in independent]
        return cache[key]

    records = []
    for index, (h, centralizer, normalizer, orbits, generators) in enumerate(classes):
        permutations = []
        for g in generators:
            mapping = [0] + g
            p = [locations[mapping[labels[j]]] if j < 32 else j for j in range(40)]
            assert all(p[p[j]] == j for j in range(40))
            permutations.append(p)
        assert len(permutations) == h
        equations, origins = [], []
        for i, p in enumerate(permutations):
            for j, (row, rhs) in enumerate(lift_equations(p)):
                equations.append((row << (40*i), rhs))
                origins.append(["integrality", i, j])
            for k in range(40):
                equations.append((((1 << k) ^ (1 << p[k])) << (40*i), 0))
                origins.append(["square", i, k])
            for j, t in enumerate(permutations[:i]):
                assert all(p[t[k]] == t[p[k]] for k in range(40))
                for k in range(40):
                    row = (((1 << k) ^ (1 << t[k])) << (40*i))
                    row ^= (((1 << k) ^ (1 << p[k])) << (40*j))
                    equations.append((row, 0))
                    origins.append(["commutator", i, j, k])
        invariant_equations = []
        for p in permutations:
            for k in range(40):
                invariant_equations.append(sum((((s >> k) ^ (s >> p[k])) & 1) << i
                                               for i, s in enumerate(signs)))
        invariant_coordinates = nullspace(invariant_equations, 24)
        invariant_signs = [0 for _ in invariant_coordinates]
        for i, v in enumerate(invariant_coordinates):
            for j, s in enumerate(signs):
                if v >> j & 1:
                    invariant_signs[i] ^= s
        solution = affine_solve(equations, 40*h, certificate=True)
        rec = {"class_index": index, "permutation_rank": h,
               "permutations": permutations, "quotient_centralizer_order": centralizer,
               "quotient_normalizer_order": normalizer, "nonzero_point_orbit_lengths": orbits,
               "invariant_sign_basis": invariant_signs,
               "invariant_sign_rank": len(invariant_signs),
               "elementary_signed_section_exists": solution["consistent"],
               "variables": 40*h, "equation_count": len(equations),
               "equations": [[str(row), rhs] for row, rhs in equations],
               "exact_anomaly_free_maximum": None}
        if solution["consistent"]:
            translations = [s << (40*i) for s in invariant_signs for i in range(h)]
            conjugations = [sum((s ^ pull(s, p)) << (40*i) for i, p in enumerate(permutations))
                            for s in signs]
            quotient = quotient_basis(solution["kernel"], translations + conjugations)
            rec.update({"status": "LATTICE_SECTIONS_COMPLETE_ANOMALY_UNRESOLVED",
                        "coefficient_rank": solution["rank"],
                        "affine_dimension": solution["dimension"],
                        "particular": str(solution["particular"]),
                        "homogeneous_basis": [str(row) for row in solution["kernel"]],
                        "invariant_translation_rank": rank(translations),
                        "sign_conjugation_rank": rank(conjugations),
                        "combined_discarded_rank": rank(translations + conjugations),
                        "section_quotient_basis": [str(row) for row in quotient],
                        "section_quotient_dimension": len(quotient),
                        "containing_lattice_image_count": 2**len(quotient),
                        "containing_lattice_image_rank": h + len(invariant_signs)})
        else:
            used = solution["contradiction_rows"]
            rec.update({"status": "NO_ELEMENTARY_LATTICE_SECTION",
                        "contradiction_indices": used,
                        "contradiction_origins": [origins[i] for i in used]})
        records.append(rec)
        assert resident_bytes() < MEMORY_LIMIT
        print(index, h, len(invariant_signs), rec["status"],
              rec.get("section_quotient_dimension", ""), flush=True)

    files = ["results/round6_bw40_d9.json", "results/round8_d9_frame.json",
             "results/round8_d9_gl5_elementary.gapdata"]
    result = {"status": "COMPLETE_SIGNED_LATTICE_SECTION_COVER",
              "classes": len(records), "branch": "D9", "full_branch_closed": False,
              "no_elementary_lattice_section": sum(not r["elementary_signed_section_exists"] for r in records),
              "containing_lattice_images": sum(r.get("containing_lattice_image_count", 0) for r in records),
              "rank_histogram": dict(Counter(r["permutation_rank"] for r in records)),
              "memory_assertion_bytes": MEMORY_LIMIT,
              "maximum_resident_set_bytes": resident_bytes(),
              "coverage": "Every elementary lattice image is sign-conjugate to a subgroup of a saved D^H times section(H); sections differing by invariant signs give the same containing image",
              "limitation": "Not VOA lift classification. All subgroups, toral phases and mixed anomalies inside each containing image still require analysis",
              "records": records,
              "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}}
    (ROOT / "results/round9_d9_sections.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["status"], "classes", len(records), "containing images", result["containing_lattice_images"], flush=True)


if __name__ == "__main__":
    main()
