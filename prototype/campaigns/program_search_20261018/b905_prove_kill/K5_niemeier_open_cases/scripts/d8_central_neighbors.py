"""Uniform central-neighbor exclusion for the center of D8^3."""
import sys
sys.dont_write_bytecode = True
from itertools import combinations
import json
import os
from pathlib import Path
from binary import basis, combine, nullspace, span
from uniform_glue_bounds import reduce_vector

ROOT = Path(__file__).resolve().parents[1]


def pairing(a, b):
    return sum((((a >> (2*i)) & 1)*((b >> (2*i+1)) & 1)
                + ((a >> (2*i+1)) & 1)*((b >> (2*i)) & 1)) for i in range(3)) % 2


def norm(a):
    return sum((0, 1, 2, 2)[(a >> (2*i)) & 3] for i in range(3))


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    model = next(c for c in json.loads((ROOT / "results/mixed_glue_models.json").read_text())["cases"] if c["lattice"] == "D8^3")
    cb = basis(sum(x << (2*i) for i, x in enumerate(w)) for w in model["glue_code"])
    representatives = {}
    for w in sorted(range(64), key=lambda w: (norm(w), w)):
        representatives.setdefault(reduce_vector(w, cb), w)
    assert len(representatives) == 8
    records = []
    good, allowed = set(), set()
    for cocode, z in sorted(representatives.items()):
        if not z:
            continue
        if norm(z) == 1:
            allowed.add(cocode)
            continue
        assert norm(z) == 2
        functional = sum(pairing(z, c) << i for i, c in enumerate(cb))
        c0 = [combine(x, cb) for x in nullspace([functional], 3)]
        new = basis(c0+[z])
        assert len(new) == 3 and all(norm(x) % 2 == 0 for x in span(new))
        roots = [x for x in span(new) if norm(x) == 2]
        supports = [sum(bool((x >> (2*i)) & 3) << i for i in range(3)) for x in roots]
        singles = [s for s in supports if s.bit_count() == 1]
        pairs = [s for s in supports if s.bit_count() == 2]
        if len(singles) == 3 and not pairs:
            target = "E8^3"
        else:
            assert len(singles) == len(pairs) == 1 and singles[0] ^ pairs[0] == 7
            target = "D16E8"
        good.add(cocode)
        records.append({"central_cocode": cocode, "norm2_representative": z,
                        "neighbor_glue_basis": list(new), "new_root_glue_words": roots,
                        "neighbor_root_system": target})
    assert len(good) == 4 and len(allowed) == 3
    assert all(a ^ b in good for a, b in combinations(allowed, 2))
    out = {"lattice": "D8^3", "verdict": "OPEN", "central_neighbors": records,
           "allowed_nonzero_central_cocodes": sorted(allowed),
           "forbidden_nonzero_central_cocodes": sorted(good),
           "rank16_candidate_central_rank_at_most": 1,
           "central_rank_at_least_two_excluded_for_full_group": True,
           "scope": "Any elementary anomaly-free group containing one of the four norm-two central cocodes transports with unchanged rank to an already excluded VOA. Other inner and component groups remain open."}
    (ROOT / "results/D8_3_central_neighbors.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
