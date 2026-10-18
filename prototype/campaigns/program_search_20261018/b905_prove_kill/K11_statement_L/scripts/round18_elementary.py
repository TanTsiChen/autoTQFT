"""Independent-sign boundary at elementary six, with exact radical systems."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

from lattice_exact import binary_basis, binary_kernel, binary_span, solve_binary
from round9_phase import phase_equations, xor_contradiction

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round18"


def shape(lengths, nonalternating):
    starts = [sum(lengths[:i]) for i in range(len(lengths))]
    masks = [((1 << a)-1) << s for a, s in zip(lengths, starts)]
    p = sum(masks[i] for i in nonalternating)
    def dual(v):
        answer = v & p
        for i, a in enumerate(lengths):
            if i in nonalternating:
                continue
            assert a % 2 == 0
            for j in range(starts[i], starts[i]+a, 2):
                answer |= ((v >> j & 1) << (j+1)) | ((v >> (j+1) & 1) << j)
        return answer
    return masks, p, dual


def equations(masks, p, Z):
    h = len(masks)
    eq = phase_equations([1 << i for i in range(h)], Z, masks, p, 12)
    # Scalar negation is normalized; its radical restriction vanishes.
    eq += [(sum(1 << (12*i+j) for i in range(h)), 0) for j in range(12)]
    return eq


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    six = []
    for lengths in ([2]*6, [1, 3]+[2]*4):
        for extra in range(5):
            nonalt = list(range(2+extra))
            if len(nonalt) > 6:
                continue
            masks, p, dual = shape(lengths, nonalt)
            eq = equations(masks, p, [p])
            rec = {"lengths": lengths, "nonalternating_blocks": nonalt, "masks": masks, "parity": p,
                   "coefficient_rank": len(binary_basis(row for row, rhs in eq))}
            try:
                x = solve_binary(eq, 72)
            except ValueError:
                rec.update(status="INCONSISTENT", xor_contradiction=xor_contradiction(eq))
            else:
                assert len(nonalt) == 2 and x == p | (p << 12)
                assert rec["coefficient_rank"] == 72
                rec.update(status="UNIQUE_Z1_NORMAL_FORM", solution=hex(x),
                           alternating_zero_phase_blocks=list(range(2, 6)),
                           saturation_toral_bound=14, rank_bound=20)
            six.append(rec)
    seven = []
    for count in range(6):
        lengths = [1, 1]+[2]*5
        nonalt = list(range(2+count))
        masks, p, dual = shape(lengths, nonalt)
        words = set()
        records = []
        candidates = [(p,)]
        candidates += sorted({binary_basis([p, v]) for v in range(1, 4096) if v != p})
        assert len(candidates) == 2048
        for Z in candidates:
            span = binary_span(Z)
            rec = {"phase_space": Z}
            # Via the discriminant pairing, Z lies in the self-dual glue.
            if any((dual(v) & w).bit_count() % 2 for v in Z for w in Z):
                rec["status"] = "NONISOTROPIC"
            elif any(v and sum(bool(dual(v) & m) for m in masks) == 1 for v in span):
                rec["status"] = "SINGLE_CHARACTER_GLUE"
            elif 3 in span:
                rec["status"] = "FORBIDDEN_DETERMINANT_TWO_PAIR"
            else:
                eq = equations(masks, p, Z)
                try:
                    x = solve_binary(eq, 84)
                except ValueError:
                    rec.update(status="INCONSISTENT", xor_contradiction=xor_contradiction(eq))
                else:
                    assert count == 1 and len(Z) == 2 and set(span) == {0, 5, 10, 15} or count == 1 and len(Z) == 2 and set(span) == {0, 6, 9, 15}
                    assert len(binary_basis(row for row, rhs in eq)) == 84
                    phases = [(x >> (12*i)) & 4095 for i in range(7)]
                    assert not any(phases[3:])
                    rec.update(status="SATURATED_TORAL_EXCLUSION", solution=hex(x), coefficient_rank=84,
                               alternating_zero_phase_blocks=[3, 4, 5, 6], saturation_toral_bound=13, rank_bound=20)
            records.append(rec)
        seven.append({"lengths": lengths, "nonalternating_blocks": nonalt, "masks": masks, "parity": p,
                      "records": records, "counts": dict(Counter(r["status"] for r in records))})
        print(json.dumps({"b7_nonalternating_planes": count, "counts": seven[-1]["counts"]}), flush=True)
    data = {"scope": "elementary d=6 with all character signs independent, b=6,7,8; previously excluded purely alternating/nonalternating branches retained",
            "b6_normal_forms": six, "b7_phase_spaces": seven,
            "b8_exclusion": "at least four length-one blocks, independent residues without a forbidden pair, so delta>=4",
            "b6_length_one_cut": "at least two length-one blocks already imply delta>=2; all other length partitions are recorded",
            "b7_length_one_cut": "at least three length-one blocks imply delta>=3; the only residual lengths are 1,1,2,2,2,2,2",
            "saturation_lemma": "If k=c/2-z and H_B=0 for independent signs, the toral quotient is the product of local Lagrangians. An alternating block with zero radical section restriction and odd n/4 is incompatible with this equality.",
            "four_alternating_rank_budget": "Four alternating blocks with even n/4 would cost at least 32 ranks, leaving no positive rank for the nonalternating blocks.",
            "all_independent_elementary_d6_excluded": True, "all_elementary_d6_excluded": False,
            "uniform_lemma_is_unrestricted_rank_bound": False, "KILL": False}
    (OUT/"elementary_d6_independent.json").write_text(json.dumps(data, separators=(",", ":"))+"\n")
    functions = {}
    for x in range(8):
        for ell in range(8):
            truth = sum(int(bool((x & b).bit_count() % 2 or (ell & b).bit_count() % 2)) << b for b in range(8))
            functions.setdefault(truth, set()).add(x)
    assert max(map(len, functions.values())) == 3
    p = 63
    planes = [(p,)]+sorted({binary_basis([p, v]) for v in range(1, 4096) if v != p})
    rows = []
    for Z in planes:
        v = next((w for w in Z if w != p), 0)
        n = (v & p).bit_count()
        status = "NONISOTROPIC" if n % 2 else "AT_LEAST_FOUR_IDENTICAL_FUNCTIONS"
        assert n % 2 or max(n, 6-n) >= 4
        rows.append({"phase_space": Z, "status": status, "nonalternating_partition": [n, 6-n]})
    multiplicity = {"uniform_bound": "u <= 3 * 2^(z-1) for distinct nonalternating characters and z>=1",
                    "proof": "Each evaluation functional on Z takes value one on p, so at most 2^(z-1) phase functions occur. The zero set of x OR ell is a subspace of codimension at most two; at most three distinct x give the same function.",
                    "three_variable_function_table": [{"truth_table": key, "possible_character_masks": sorted(value)} for key, value in sorted(functions.items())],
                    "six_length_one_blocks_phase_spaces": rows,
                    "elementary_d6_b7_I1_6_U2_3_excluded_when_HB_zero": True,
                    "scope": "All z<=2 phase spaces for six length-one nonalternating blocks; isotropy forces an even partition, and one class then has at least four distinct characters.",
                    "KILL": False}
    (OUT/"phase_function_multiplicity.json").write_text(json.dumps(multiplicity, separators=(",", ":"))+"\n")
    print(json.dumps({"independent_elementary_six_closed": True, "b6_systems": len(six), "b7_spaces": sum(len(r["records"]) for r in seven)}), flush=True)


if __name__ == "__main__":
    main()
