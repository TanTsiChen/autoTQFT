"""Universal fixed-glue audit for elementary six with nonalternating blocks."""
from itertools import combinations
from pathlib import Path
import json
import sys

from lattice_exact import binary_basis, binary_kernel, binary_span

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round15"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    H8 = [(1 << i) | ((15 ^ (1 << i)) << 4) for i in range(4)]
    codes = [([3 << (2*i) for i in range(6)], "six pairs"),
             ([*H8, 3 << 8, 3 << 10], "H8 and two pairs"),
             ([(1 << i) | ((63 ^ (1 << i)) << 6) for i in range(6)], "D12")]
    models = []
    for H, name in codes:
        H = binary_basis(H)
        words = binary_span(H)
        assert len(H) == 6 and all(not (v & w).bit_count() % 2 for v in H for w in H)
        Ys = {binary_basis([v]) for v in words if v}
        Ys |= {binary_basis([v, w]) for v, w in combinations(words[1:], 2)}
        assert sum(len(Y) == 1 for Y in Ys) == 63
        assert sum(len(Y) == 2 for Y in Ys) == 651
        records = []
        for Y in sorted(Ys, key=lambda x: (len(x), x)):
            checks = binary_basis(v & w for v in Y for w in H)
            B = binary_kernel(checks, 12)
            labels = [sum(((b >> i) & 1) << j for j, b in enumerate(B)) for i in range(12)]
            supported = next((w for w in words[1:]
                              if len({labels[i] for i in range(12) if w >> i & 1}) == 1), None)
            row = {"fixed_glue_subspace": Y, "maximal_sign_checks": checks,
                   "maximal_sign_basis": B, "maximal_image_dimension": len(B)}
            if supported:
                row.update(status="SINGLE_CHARACTER_GLUE", supported_glue_word=supported)
            elif len(Y) == 2:
                assert len(B) <= 5
                row.update(status="IMAGE_TOO_SMALL", counterexample_minimum_b=6)
            elif len(B) >= 8:
                assert len(B) == 8 and len(set(labels)) == 12
                pair = next(w for w in words[1:] if w.bit_count() == 2)
                row.update(status="FORBIDDEN_DETERMINANT_TWO_PAIR_AT_B8", pair=pair)
            else:
                row["status"] = "FIXED_GLUE_LINE_ONLY_AT_B_LE_7"
            records.append(row)
        models.append({"code": name, "glue_basis": H, "records": records})
    result = {"scope": "all elementary d=6 actions whose character discriminant bilinear blocks are nonalternating, including grouped coordinates and nonzero H_B",
              "models": models, "subspaces_checked": 3*714,
              "fixed_glue_dimension_bounds": {"b6": 1, "b7": 1, "b8": 0},
              "uniform_phase_bound": "r <= c/2 + floor(b/2) + dim(H_B) when all blocks are nonalternating",
              "rank32_bounds": [{"b": b, "tau_bound": 0 if b == 8 else 1,
                                 "r_bound": 16+b//2+(0 if b == 8 else 1)} for b in (6, 7, 8)],
              "all_nonalternating_elementary_d6_excluded": True,
              "all_elementary_d6_excluded": False, "KILL": False,
              "dependencies": ["round-11 length-twelve self-dual code classification",
                               "round-14 elementary-six b<=8", "determinant-two pair exclusion",
                               "elementary radical bound and phase compression"]}
    (OUT / "elementary_d6_nonalternating.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"fixed_glue_subspaces": result["subspaces_checked"],
                      "all_nonalternating_elementary_d6_excluded": True}), flush=True)


if __name__ == "__main__":
    main()
