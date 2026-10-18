"""Continue the coupled four-C4/six-C2 carrier at repeated character labels.

This does not classify alternating residual Jordan planes or uncoupled pairs.
Every exclusion uses the full integer phase system or a toral obstruction.
"""
from collections import Counter
from pathlib import Path
import json
import sys
import time

import numpy as np
import sympy as sp

from lattice_exact import binary_basis, binary_kernel, binary_span, mask, matrix_json
from round15_local import carrier, system
from round15_glue import grams, right_sides
from round16_glue import local_forms, relations, refine_quadratic

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round17"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    T, glue = carrier(4, 3)
    units, G = local_forms(T)
    Ti = T.inv()
    # Raising a cyclic-four unit by eight or a cyclic-two unit by four
    # changes the carrier form by this integral even matrix. Check these
    # generators too when claiming coverage of all higher 2-adic digits.
    variations = []
    for i in range(10):
        D = sp.zeros(10)
        D[i, i] = 32 if i < 4 else 8
        change = T.T*D*T
        assert all(x.q == 1 for x in change)
        assert all(change[j, j] % 2 == 0 for j in range(10))
        variations.append(np.array(change).astype(np.int64))
    variations = np.array(variations)
    for b in [int(x) for x in sys.argv[1:]] or [7, 6]:
        old = json.loads((ROOT/f"results/round16/non_elementary_d6_b{b}_ten_blocks.json").read_text())
        records = []
        started = time.monotonic()
        for oldrow in old["records"]:
            if oldrow["status"] != "NOT_TEN_DISTINCT_CHARACTER_BLOCKS":
                continue
            rec = {key: oldrow[key] for key in ("parity_checks", "orbit_size", "image_basis")}
            B = rec["image_basis"]
            labels = [sum(((w >> i) & 1) << j for j, w in enumerate(B)) for i in range(10)]
            rec["coordinate_character_labels"] = labels
            rec["character_blocks"] = len(set(labels))
            if len(set(labels[:4])) != 4:
                rec["status"] = "NOT_FOUR_DISTINCT_ACTIVE_CHARACTERS"
                records.append(rec)
                continue
            signs, A = system(T, B)
            F = binary_kernel([mask((S-sp.eye(10))[i, :]) for S in signs for i in range(10)], 10)
            V = np.array([[w >> i & 1 for w in F] for i in range(10)], dtype=np.int64)
            assert not np.any((V.T @ variations @ V) % 2)
            polars = (V.T @ G @ V) % 2
            ranks = sorted({len(binary_basis(mask(row) for row in P)) for P in polars})
            assert len(ranks) == 1
            nu = 5-len(F)+ranks[0]//2
            words = set(binary_span(B))
            indices = [i for i in range(4, 10) if 1 << i in words]
            rho = [mask(Ti[:, i]) for i in indices]
            t = len(binary_basis(rho))
            bound = 16+b-nu-t
            rec.update(fixed_residue_basis=F, fixed_polar_rank=ranks[0], nu=nu,
                       independent_determinant_two_coordinates=indices,
                       determinant_two_residues=rho, additive_rank_bound=bound)
            if bound <= 20:
                rec["status"] = "ADDITIVE_TORAL_EXCLUSION"
            else:
                W = relations(A)
                rhs = right_sides(G, signs)
                shifts = right_sides(variations, signs)
                # Only contradictions unchanged by every higher unit digit
                # may be used to exclude arbitrary local unit lifts.
                valid = np.all((W @ shifts.T) % 2 == 0, axis=1)
                W = W[valid]
                sums = W @ rhs.T
                bad = sums % 2 != 0
                excluded = np.any(bad, axis=0)
                used = sorted({int(np.flatnonzero(bad[:, j])[0]) for j in range(512) if excluded[j]})
                lookup = {v: i for i, v in enumerate(used)}
                rec["integer_relations"] = [[[i, int(x)] for i, x in enumerate(W[w]) if x] for w in used]
                rec["form_certificates"] = [{"relation": lookup[int(np.flatnonzero(bad[:, j])[0])],
                                             "rhs_integer_sum": int(sums[int(np.flatnonzero(bad[:, j])[0]), j])}
                                            if excluded[j] else None for j in range(512)]
                rec["status"] = "FULL_PHASE_EXCLUSION" if all(excluded) else "UNRESOLVED_LOCAL_PHASE_FORMS"
                rec["unexcluded_form_indices"] = np.flatnonzero(~excluded).tolist()
                rec["higher_unit_digits_checked"] = 10
            records.append(rec)
            if len(records) % 25 == 0:
                print(json.dumps({"b": b, "orbits_done": len(records),
                                  "counts": Counter(r["status"] for r in records),
                                  "seconds": time.monotonic()-started}), flush=True)
        data = {"scope": "four distinct active C4 characters, all repeated-label subimages of the fully coupled three-pair nonalternating residual carrier",
                "b": b, "d": 6, "g": 7, "carrier_basis": matrix_json(T),
                "glue_generators_times_four": [list(map(int, g)) for g in glue],
                "forms": units, "records": records,
                "permutation_generators": old["permutation_generators"],
                "total_images": sum(r["orbit_size"] for r in records),
                "all_non_elementary_d6_excluded": False, "KILL": False}
        refine_quadratic(data)
        data.pop("all_ten_block_cases_excluded")
        data["all_applicable_repeated_label_cases_excluded"] = not data["counts"].get("UNRESOLVED_LOCAL_PHASE_FORMS", 0)
        (OUT/f"non_elementary_d6_b{b}_repeated.json").write_text(json.dumps(data, separators=(",", ":"))+"\n")
        print(json.dumps({"b": b, "complete": True, "counts": data["counts"]}), flush=True)


if __name__ == "__main__":
    main()
