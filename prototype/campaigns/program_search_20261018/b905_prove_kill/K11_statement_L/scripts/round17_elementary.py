"""Independent signs cannot have a one-dimensional alternating phase span."""
from pathlib import Path
import json
import sys

from lattice_exact import binary_basis, binary_kernel
from round9_phase import phase_equations, phase_span

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round17"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    h, width = 6, 12
    B = [1 << i for i in range(h)]
    masks = [3 << (2*i) for i in range(h)]
    own = [1 << (width*i+2*i+j) for i in range(h) for j in range(2)]
    records = []
    for w in range(1, 1 << width):
        if sum(bool(w & m) for m in masks) < 2:
            continue
        rows = phase_equations(B, [w], masks, 0, width)
        assert all(rhs == 0 for _, rhs in rows)
        kernel = binary_kernel([row for row, _ in rows], width*h)
        assert len(kernel) == 12 and len(binary_basis([*kernel, *own])) == 12
        for v in kernel:
            phases = [(v >> (width*j)) & ((1 << width)-1) for j in range(h)]
            assert phase_span(B, phases, masks, 0) == ()
        records.append({"candidate_phase_line": w, "coefficient_rank": width*h-len(kernel)})
    assert len(records) == 4077
    result = {"scope": "independent character signs and alternating elementary discriminants; no one-block glue; block dimensions arbitrary",
              "uniform_lemma": "dim Z is zero or at least two",
              "proof": ["write q_i=(1-X_i)t_i and q_ij=X_i*t_j+X_j*t_i",
                        "if Z=<w>, single-block saturation makes the support of w at least two",
                        "support(w)>=3 makes every q_ij zero and thus every off-diagonal t_i component zero",
                        "support(w)={a,b} makes q_a=q_b=0; the other pair equations again force every off-diagonal component zero",
                        "all q_i and q_ij then vanish, contradicting dim Z=1"],
              "zero_Z_extension": "the round-16 anomaly formula and 5c/8 proof require only Z=0 once signs are independent and discriminants are alternating planes",
              "conditional_uniform_rank_bound": "r <= max(5c/8, c/2+h-2) for independent alternating planes; in particular 5c/8 when h<=c/8+2",
              "checked_h": h, "block_masks": masks, "own_block_kernel_basis": own,
              "records": records,
              "elementary_d6_entirely_alternating_excluded": True,
              "rank32_partitions": [[4]*5+[12], [4]*4+[8, 8]],
              "remaining_elementary_d6": "mixed alternating and nonalternating blocks only, 6<=b<=8",
              "all_elementary_d6_excluded": False, "rank32_settled": False, "KILL": False}
    (OUT/"elementary_d6_alternating_phase_gap.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"phase_line_systems": len(records), "all_kernel_dimensions": 12,
                      "entirely_alternating_elementary_six_excluded": True}), flush=True)


if __name__ == "__main__":
    main()
