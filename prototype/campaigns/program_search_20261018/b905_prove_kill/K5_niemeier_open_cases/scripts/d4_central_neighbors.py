"""All 45 norm-two central D4^6 cocodes have D8^3 neighbors."""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from binary import basis, combine, nullspace, span
from uniform_glue_bounds import pairing, reduce_vector

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    raw = json.loads((ROOT / "results/D4_6_outer_bound.json").read_text())
    cb = basis(raw["glue_basis"])
    norm = lambda v: sum(bool((v >> (2*i)) & 3) for i in range(6))
    representatives = {}
    for v in sorted(range(4096), key=lambda v: (norm(v), v)):
        representatives.setdefault(reduce_vector(v, cb), v)
    assert len(representatives) == 64
    allowed, forbidden, records = [], [], []
    for cocode, z in sorted(representatives.items()):
        if not z:
            continue
        if norm(z) == 1:
            allowed.append(cocode)
            continue
        assert norm(z) == 2
        functional = sum(pairing(z, c, 6) << i for i, c in enumerate(cb))
        new = basis([combine(x, cb) for x in nullspace([functional], 6)]+[z])
        assert len(new) == 6 and all(norm(v) % 2 == 0 for v in span(new))
        roots = [v for v in span(new) if norm(v) == 2]
        supports = [sum(bool((v >> (2*i)) & 3) << i for i in range(6)) for v in roots]
        assert len(roots) == 3 and sum(supports) == 63
        assert all(not a & b for i, a in enumerate(supports) for b in supports[:i])
        forbidden.append(cocode)
        records.append({"central_cocode": cocode, "norm2_representative": z,
                        "neighbor_glue_basis": list(new), "new_root_glue_words": roots,
                        "neighbor_root_system": "D8^3", "root_count": 6*24+3*64})
    assert len(allowed) == 18 and len(forbidden) == 45
    # Two distinct allowed words add to an allowed word only in one
    # factor's three nonzero central labels.
    planes = {tuple(sorted((a, b, a ^ b))) for a in allowed for b in allowed if a != b and a ^ b in allowed}
    assert len(planes) == 6
    assert all(not any(a ^ v in allowed for v in plane) for plane in planes for a in allowed if a not in plane)
    out = {"lattice": "D4^6", "central_neighbors": records,
           "allowed_nonzero_central_cocodes": allowed, "forbidden_nonzero_central_cocodes": forbidden,
           "allowed_central_planes": sorted(planes), "rank16_candidate_central_rank_at_most": 2,
           "dependency": "Full D8^3 exclusion in D8_3_uniform_exclusion.json"}
    (ROOT / "results/D4_6_central_neighbors.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "central_neighbors"}, indent=2))


if __name__ == "__main__":
    main()
