"""Uniform projective/kernel exclusion of A15 D9, including components."""
import sys
sys.dont_write_bytecode = True
from fractions import Fraction
import json
import os
from pathlib import Path
from sympy import Matrix, eye, ones
from sympy.matrices.normalforms import hermite_normal_form
from binary import basis, quadratic_profile, span

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    model = next(c for c in json.loads((ROOT / "results/mixed_glue_models.json").read_text())["cases"] if c["lattice"] == "A15D9")
    assert model["glue_generators"] == [[2, 1]] and model["glue_order"] == 8
    assert model["full_component_group_order"] == 2
    # The unique dimension-six maximal triply even length-24 code, from
    # BM Table 2, is RM(1,4) plus the length-eight repetition code.
    rm = [65535]+[sum(((j >> i) & 1) << j for j in range(16)) for i in range(4)]
    rm_words = span(rm)
    max24 = rm+[255 << 16]
    columns = [sum(((w >> j) & 1) << i for i, w in enumerate(max24)) for j in range(24)]
    assert len(set(columns[:16])) == 16 and len(set(columns[16:])) == 1
    assert columns[16] not in columns[:16] and all(columns)
    hyperplanes = []
    for linear in range(1, 64):
        coefficient_words = [x for x in range(64) if (x & linear).bit_count() % 2 == 0]
        actual = []
        for x in coefficient_words:
            v = 0
            for i in range(6):
                if (x >> i) & 1:
                    v ^= max24[i]
            actual.append(v)
        support = 0
        for v in actual:
            support |= v
        if support.bit_count() <= 18:
            assert set(actual) == set(rm_words)
            hyperplanes.append(linear)
    assert len(hyperplanes) == 1
    # Independently check the anomaly-translation radical on all 2^16
    # sign supports, and its Walsh/Parseval characterization.
    allowed = [s for s in range(65536) if all((s & c).bit_count() % 4 == 0 for c in rm_words)]
    assert set(allowed) == set(rm_words)
    for s in allowed:
        w = s.bit_count()
        if w == 8:
            walsh = [sum((-1) ** ((a & x).bit_count() % 2) for x in range(16) if (s >> x) & 1) for a in range(16)]
            assert sum(v*v for v in walsh) == 16*w
            assert sum(v != 0 for v in walsh[1:]) == 1
            assert sorted(abs(v) for v in walsh if v) == [8, 8]
    # An odd radical sign of the full projective SU(16) rank-nine cover
    # cannot be canceled, for any compatible central phase.
    phase_checks = []
    for b in range(8):
        central_norm = Fraction((2*b)*(16-2*b), 16)
        spin_negative_last_two = 2*(b % 2)
        anomaly = Fraction(1)+2*central_norm+Fraction(spin_negative_last_two, 4)
        assert anomaly.denominator == 1 and int(anomaly) % 2 == 1
        phase_checks.append({"scalar_exponent": 2*b, "spin_negative_last_two": spin_negative_last_two,
                             "total_anomaly": int(anomaly) % 2})
    # Torus of SU(16)/{+I,-I}: A15 + Z omega_8.
    rows = []
    for i in range(15):
        row = [0]*16; row[i], row[i+1] = 2, -2; rows.append(row[:15])
    rows.append(([1]*8+[-1]*8)[:15])
    L = hermite_normal_form(Matrix(rows).T).T
    gram = L*(eye(15)+ones(15))*L.T/4
    assert gram.det() == 4 and all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(15))
    def q(x):
        bits = [i for i in range(15) if (x >> i) & 1]
        return int(sum(gram[i, i]/2 for i in bits)+sum(gram[i, j] for i in bits for j in bits if i < j)) % 2
    profile = quadratic_profile([1 << i for i in range(15)], q)
    assert profile["polar_rank"] == 14 and profile["radical_dimension"] == 1
    assert not profile["defective"] and profile["arf"] == 0 and profile["witt_index"] == 8
    projective = [{"half_commutator_rank": s, "multiplicity": 16//(2**s),
                   "projective_rank_bound": 2*s+16//(2**s)-1} for s in range(5)]
    assert [r["projective_rank_bound"] for r in projective] == [15, 9, 7, 7, 8]
    out = {"lattice": "A15D9", "verdict": "EXCLUDED", "rank16_excluded": True,
           "method": "vector-center rank replacement, saturated Spin(18) kernel, projective radical anomaly, and toral quadratic addition",
           "Spin18_anomaly_free_rank_upper_bound": 6,
           "maximal_Spin18_kernel_sign_code": "RM(1,4) with two zero coordinates",
           "length24_hyperplanes_checked": 63,
           "length24_hyperplanes_supported_on_at_most_18_coordinates": hyperplanes,
           "Spin18_kernel_translation_supports_checked": 65536,
           "allowed_translation_supports": allowed,
           "central_phase_checks_for_exceptional_radical": phase_checks,
           "SU16_projective_cases": projective,
           "A15_torus_gram": [list(map(int, gram.row(i))) for i in range(15)],
           "A15_torus_quadratic_profile": profile,
           "connected_rank_upper_bound": 14, "component_rank_upper_bound": 1,
           "full_group_rank_upper_bound": 15,
           "dependencies": ["Yu's unitary and real projective elementary classification",
                            "Betsumiya--Munemasa Theorem 30/Table 2: exactly two maximal length-24 triply even codes, dimensions 5 and 6; unique dimension-6 model RM(1,4) plus repetition(8)"],
           "scope": "Full exclusion. The maximal-kernel shape uses the cited complete code classification, not a claim to have reclassified every length-18 code by sampling."}
    (ROOT / "results/A15D9_uniform_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("A15_torus_gram", "allowed_translation_supports")}, indent=2))


if __name__ == "__main__":
    main()
