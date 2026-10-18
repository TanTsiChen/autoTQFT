"""The next dependent elementary-six count point: I1^4 U2^4, b=7."""
from collections import Counter
from pathlib import Path
import json
import sys

from lattice_exact import binary_basis, binary_kernel, binary_span, solve_binary
from round9_phase import phase_equations, xor_contradiction

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round18"


def audit(extra_nonalt):
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    masks, p = [1, 2, 4, 8, 48, 192, 768, 3072], 63 if extra_nonalt else 15
    def dual(w):
        return (w & p) | sum(((w >> i & 1) << (i+1)) | ((w >> (i+1) & 1) << i) for i in range(6 if extra_nonalt else 4, 12, 2))
    Zs = [(p,)]+sorted({binary_basis([p, v]) for v in range(1, 4096) if v != p})
    cases = []
    profiles = [(s, 0, t) for s in range(5) for t in range(5)] if not extra_nonalt else [(s, g, t) for s in range(5) for g in range(2) for t in range(4)]
    for s, g, t in profiles:
            if s+g+t in (0, 2):
                continue
            check = ((1 << s)-1) | ((g << 4) if extra_nonalt else 0) | (((1 << t)-1) << (5 if extra_nonalt else 4))
            B = binary_kernel([check], 8)
            rec = {"nonalternating_check_weight": s, "I2_check_bit": g, "alternating_check_weight": t,
                   "check": check, "image_basis": B}
            if s <= 1:
                rec.update(status="DETERMINANT_TWO_COST", independent_length_one_signs=4-s, rank_bound=16+7-(4-s))
            else:
                rows = []
                for Z in Zs:
                    words = binary_span(Z)
                    item = {"phase_space": Z}
                    if any((dual(v) & w).bit_count() % 2 for v in Z for w in Z):
                        item["status"] = "NONISOTROPIC"
                    elif any(w and sum(bool(dual(w) & m) for m in masks) == 1 for w in words):
                        item["status"] = "SINGLE_CHARACTER_GLUE"
                    elif any(w < 16 and w.bit_count() == 2 for w in words):
                        item["status"] = "FORBIDDEN_DETERMINANT_TWO_PAIR"
                    else:
                        eq = phase_equations(B, Z, masks, p, 12)
                        try:
                            x = solve_binary(eq, 84)
                        except ValueError:
                            item.update(status="INCONSISTENT", xor_contradiction=xor_contradiction(eq))
                        else:
                            item.update(status="FEASIBLE_RADICAL_SYSTEM", solution=hex(x))
                    rows.append(item)
                rec.update(status="EXACT_PHASE_SPACE_AUDIT", records=rows,
                           counts=dict(Counter(r["status"] for r in rows)))
                print(json.dumps({"check_weights": [s, t], "counts": rec["counts"]}), flush=True)
            cases.append(rec)
    feasible = sum(c.get("counts", {}).get("FEASIBLE_RADICAL_SYSTEM", 0) for c in cases)
    result = {"scope": "elementary d=6, I1^4 I2 U2^3" if extra_nonalt else "elementary d=6, I1^4 U2^4",
              "b": 7, "fixed_glue_dimension": 0, "target_r": 21, "extra_nonalternating_plane": extra_nonalt,
              "masks": masks, "parity": p, "cases": cases, "phase_space_candidates_per_image": 2048,
              "image_classes": len(cases), "feasible_radical_systems": feasible,
              "all_applicable_cases_excluded": feasible == 0,
              "all_elementary_d6_excluded": False, "KILL": False}
    filename = "elementary_d6_b7_five_nonalternating.json" if extra_nonalt else "elementary_d6_b7_four_alternating.json"
    (OUT/filename).write_text(json.dumps(result, separators=(",", ":"))+"\n")
    print(json.dumps({"mixed_b7_feasible": feasible, "all_applicable_cases_excluded": feasible == 0}), flush=True)


if __name__ == "__main__":
    audit(False)
    audit(True)
