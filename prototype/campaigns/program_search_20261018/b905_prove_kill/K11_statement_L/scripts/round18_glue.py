"""Exact uncoupled-pair audit in the residual non-elementary-six carrier.

Retain every coupling mask on the independently checked round-16/17 image
orbit representatives.  This overcovers joint image/coupling orbits.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import sys
import time

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from lattice_exact import binary_basis, binary_kernel, binary_span, mask, matrix_json
from round15_local import system
from round15_glue import grams, right_sides
from round16_glue import relations

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round18"


def carrier(coupling):
    I = sp.eye(10)
    flags = [coupling >> j & 1 for j in range(3)]
    glue = [sp.Matrix([1]*4+[x for t in flags for x in (2*t, 0)])]
    glue += [2*(I[:, 0]+I[:, j]) for j in range(1, 4)]
    glue += [2*(t*I[:, 0]+I[:, 4+2*j]+I[:, 5+2*j]) for j, t in enumerate(flags)]
    T = hermite_normal_form(sp.Matrix.hstack(4*I, *glue))/4
    forms, units = [], []
    for a in product((1, 3, 5, 7), repeat=4):
        for u in product((1, 3), repeat=3):
            if (sum(a)+2*sum(t*v for t, v in zip(flags, u))) % 8:
                continue
            b = [v for t, x in zip(flags, u) for v in (x, x if t else 4-x)]
            forms.append(np.diag([4*x for x in a]+[2*x for x in b]))
            units.append({"a": a, "b": b})
    G = grams(T, forms)
    changes = [T.T*sp.diag(*[32 if j == i else 0 for j in range(10)])*T for i in range(4)]
    changes += [T.T*sp.diag(*[8 if j == i else 0 for j in range(10)])*T for i in range(4, 10)]
    changes = np.array(changes).astype(np.int64)
    assert np.all(changes % 2 == 0)
    return T, glue, units, G, changes


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    models = [carrier(t) for t in range(7)]
    start = time.monotonic()
    for b in (7, 6):
        source = json.loads((ROOT/f"results/round17/non_elementary_d6_b{b}_repeated.json").read_text())
        records = []
        for old in source["records"]:
            B = old["image_basis"]
            labels = [sum(((w >> i & 1) << j) for j, w in enumerate(B)) for i in range(10)]
            if len(set(labels[:4])) < 4:
                continue
            for t, (T, glue, units, G, changes) in enumerate(models):
                rec = {"parity_checks": old["parity_checks"], "image_basis": B,
                       "source_orbit_size": old["orbit_size"], "coupling_mask": t}
                uncoupled = [j for j in range(3) if not t >> j & 1]
                bad = next((j for j in uncoupled if labels[4+2*j] == labels[5+2*j]), None)
                pair = next((j for j in uncoupled if labels.count(labels[4+2*j]) == labels.count(labels[5+2*j]) == 1), None)
                if bad is not None:
                    rec.update(status="SINGLE_CHARACTER_GLUE", pair_index=bad)
                elif pair is not None:
                    rec.update(status="FORBIDDEN_DETERMINANT_TWO_PAIR", pair_index=pair)
                else:
                    signs, A = system(T, B)
                    F = binary_kernel([mask((S-sp.eye(10))[i, :]) for S in signs for i in range(10)], 10)
                    V = np.array([[w >> i & 1 for w in F] for i in range(10)], dtype=np.int64)
                    polars = V.T @ G @ V % 2
                    ranks = sorted({len(binary_basis(mask(row) for row in P)) for P in polars})
                    assert len(ranks) == 1
                    nu = 5-len(F)+ranks[0]//2
                    words = set(binary_span(B))
                    indices = [i for i in range(4, 10) if 1 << i in words]
                    rho = [mask(T.inv()[:, i]) for i in indices]
                    bound = 16+b-nu-len(binary_basis(rho))
                    rec.update(fixed_residue_basis=F, fixed_polar_rank=ranks[0], nu=nu,
                               independent_determinant_two_coordinates=indices,
                               determinant_two_residues=rho, additive_rank_bound=bound)
                    if bound <= 20:
                        rec["status"] = "ADDITIVE_TORAL_EXCLUSION"
                    else:
                        odd = None
                        if 16+b-nu-1 <= 20:
                            for w in range(1, 64):
                                if not w.bit_count() % 2:
                                    continue
                                v = np.array(T.inv()*sp.Matrix([0]*4+[w >> i & 1 for i in range(6)])).astype(np.int64).reshape(10)
                                if mask(v) in set(binary_span(F)) and not np.any(v @ G @ V % 2) and np.all((v @ G @ v)//2 % 2 == 1):
                                    odd = w
                                    break
                        if odd is not None:
                            rec.update(status="QUADRATIC_RADICAL_EXCLUSION", odd_coordinate_mask=odd,
                                       quadratic_radical_rank_bound=16+b-nu-1)
                        else:
                            W = relations(A)
                            rhs = right_sides(G, signs)
                            sums = W @ rhs.T
                            bad_forms = sums % 2 != 0
                            excluded = np.any(bad_forms, axis=0)
                            used = sorted({int(np.flatnonzero(bad_forms[:, j])[0]) for j in range(len(G)) if excluded[j]})
                            lookup = {v: i for i, v in enumerate(used)}
                            assert not np.any(W[used] @ right_sides(changes, signs).T % 2)
                            rec["integer_relations"] = [[[i, int(x)] for i, x in enumerate(W[w]) if x] for w in used]
                            rec["form_certificates"] = [{"relation": lookup[int(np.flatnonzero(bad_forms[:, j])[0])],
                                                         "rhs_integer_sum": int(sums[int(np.flatnonzero(bad_forms[:, j])[0]), j])}
                                                        if excluded[j] else None for j in range(len(G))]
                            rec["unexcluded_form_indices"] = np.flatnonzero(~excluded).tolist()
                            rec["status"] = "FULL_PHASE_EXCLUSION" if all(excluded) else "UNRESOLVED_LOCAL_PHASE_FORMS"
                records.append(rec)
            if len(records) % 350 == 0:
                print(json.dumps({"b": b, "models": len(records), "counts": Counter(r["status"] for r in records),
                                  "seconds": time.monotonic()-start}), flush=True)
        data = {"scope": "residual nonalternating six-space, every uncoupled-pair mask, all repeated-label images with four distinct active characters",
                "b": b, "d": 6, "g": 7, "source": f"results/round17/non_elementary_d6_b{b}_repeated.json",
                "models": [{"coupling_mask": t, "carrier_basis": matrix_json(T),
                            "glue_generators_times_four": [list(map(int, g)) for g in glue], "forms": units}
                           for t, (T, glue, units, G, changes) in enumerate(models)],
                "records": records, "counts": dict(Counter(r["status"] for r in records)),
                "all_nonalternating_residual_cases_excluded": not any(r["status"] == "UNRESOLVED_LOCAL_PHASE_FORMS" for r in records),
                "all_non_elementary_d6_excluded": False, "KILL": False}
        (OUT/f"non_elementary_d6_b{b}_uncoupled.json").write_text(json.dumps(data, separators=(",", ":"))+"\n")
        print(json.dumps({"b": b, "complete": True, "counts": data["counts"]}), flush=True)


if __name__ == "__main__":
    main()
