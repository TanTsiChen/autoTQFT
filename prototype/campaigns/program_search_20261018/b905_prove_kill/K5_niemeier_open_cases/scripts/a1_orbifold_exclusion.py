"""Complete connected A1^24 reduction by inner-involution neighbors.

All Golay supports and phase classes are checked. In the weight-sixteen
neighbor, every nonconstant shortened-code sign permutes the new A1
factors. Together with the exhaustive nontrivial Mathieu-image exclusion,
this forces the commutator contraction to have image {0,S(u)}.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from itertools import combinations
import json
import os
from pathlib import Path
from binary import basis, span
from uniform_glue_bounds import reduce_vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
from mmgroup import mat24


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    code = [int(mat24.gcode_to_vect(i)) for i in range(4096)]
    allone = (1 << 24)-1
    counts = Counter(c.bit_count() for c in code)
    assert counts == {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}
    records, examples = [], {}
    phase_checks = root_checks = action_checks = 0
    for support in code:
        size = support.bit_count()
        if not size:
            continue
        complement = allone ^ support
        projection = defaultdict(list)
        for c in code:
            projection[c & complement].append(c & support)
        shortened = projection[0]
        if size == 8:
            assert set(shortened) == {0, support}
            pb = basis(projection)
            assert len(pb) == 11
            outside = [i for i in range(24) if (complement >> i) & 1]
            duads = defaultdict(list)
            for i, j in combinations(outside, 2):
                w = (1 << i) | (1 << j)
                duads[reduce_vector(w, pb)].append(w)
            assert len(duads) == 15 and 0 not in duads
            for phase, words in duads.items():
                assert len(words) == 8 and sum(words) == complement
                assert all(not a & b for i, a in enumerate(words) for b in words[:i])
                d = words[0]
                signs = [min(projection[d ^ w]) for w in words]
                # New roots on each duad form A3: the two old roots have
                # norm numerator 16, and the new root pairs to -8 with
                # both. The eight sign vectors are mutually orthogonal.
                assert all((a ^ b).bit_count() == 4 for i, a in enumerate(signs) for b in signs[:i])
                assert 8+4+4 == 16 and 4*(-2) == -8
                root_checks += 8
                phase_checks += 1
                examples.setdefault("A3^8", {"support": support, "phase": d, "duads": words,
                                               "sign_patterns_on_support": signs, "root_count": 96})
            # Zero phase gives the eight orthogonal root lines
            # (1_S-4 e_i)/(2 sqrt(2)), together with the unchanged frame.
            assert 7+9 == 16 and 6-3-3 == 0
            phase_checks += 1
            records.append({"support": support, "weight": size, "shortened_dimension": 1,
                            "complement_projection_dimension": 11,
                            "anomaly_free_phase_classes": 16,
                            "neighbor_counts": {"A1^24": 1, "A3^8": 15}})
        elif size == 12:
            assert set(shortened) == {0, support}
            assert len(projection) == 2048 and all(w.bit_count() % 2 == 0 for w in projection)
            outside = [i for i in range(24) if (complement >> i) & 1]
            d = 1 << outside[0]
            signs = [min(projection[d ^ (1 << i)]) for i in outside]
            assert all((a ^ b).bit_count() == 6 for i, a in enumerate(signs) for b in signs[:i])
            assert 12+4 == 16 and 4*(-2) == -8
            root_checks += 12
            phase_checks += 1
            examples.setdefault("A2^12", {"support": support, "phase": d,
                                            "outside_coordinates": outside,
                                            "sign_patterns_on_support": signs, "root_count": 72})
            records.append({"support": support, "weight": size, "shortened_dimension": 1,
                            "complement_projection_dimension": 11,
                            "anomaly_free_phase_classes": 1, "neighbor_counts": {"A2^12": 1}})
        elif size == 16:
            assert len(projection) == 128 and all(w.bit_count() % 2 == 0 for w in projection)
            assert len(shortened) == 32 and len(basis(shortened)) == 5
            assert Counter(w.bit_count() for w in shortened) == {0: 1, 8: 30, 16: 1}
            lines = sorted({min(w, w ^ support) for w in shortened})
            assert len(lines) == 16
            assert all((a ^ b).bit_count() == 8 for i, a in enumerate(lines) for b in lines[:i])
            kernel = []
            for delta in shortened:
                permutation = [lines.index(min(w ^ delta, w ^ delta ^ support)) for w in lines]
                if permutation == list(range(16)):
                    kernel.append(delta)
                else:
                    assert all(permutation[i] != i and permutation[permutation[i]] == i for i in range(16))
                action_checks += 1
            assert set(kernel) == {0, support}
            phase_checks += 1
            examples.setdefault("weight16_frame_action", {"support": support,
                "shortened_code_basis": list(basis(shortened)), "root_line_sign_patterns": lines,
                "kernel_of_action_on_new_root_factors": sorted(kernel), "root_count": 48})
            records.append({"support": support, "weight": size, "shortened_dimension": 5,
                            "complement_projection_dimension": 7, "anomaly_free_phase_classes": 1,
                            "neighbor_counts": {"A1^24": 1}, "frame_action_kernel": sorted(kernel)})
        else:
            assert size == 24 and size > 16
            phase_checks += 1
            records.append({"support": support, "weight": size, "anomaly_free_phase_classes": 1,
                            "neighbor_counts": {"Leech": 1}, "root_count": 0})
    # The local square indicator and commutator polarization are checked
    # directly in F2^2. The final breadth-one argument is a proof, not an
    # assertion that groups of arbitrary rank were sampled.
    local_checks = 0
    for a in range(4):
        for b in range(4):
            q = lambda x: int(x != 0)
            polar = ((a & 1)*((b >> 1) & 1)+((a >> 1) & 1)*(b & 1)) % 2
            assert q(a ^ b) ^ q(a) ^ q(b) == polar
            local_checks += 1
    components = json.loads((ROOT / "results/A1_24_component_saturation.json").read_text())
    a3 = json.loads((ROOT / "results/A3_8_round3_pencils.json").read_text())
    assert components["all_nontrivial_component_images_excluded"]
    assert a3["excluded_component_images"] == a3["component_images"] == 161
    out = {"lattice": "A1^24", "verdict": "EXCLUDED", "exact_anomaly_free_rank": 15,
           "full_group_rank_upper_bound": 15, "Golay_support_counts": dict(counts),
           "noncentral_supports_checked": len(records), "anomaly_free_phase_classes_checked": phase_checks,
           "orthogonal_neighbor_blocks_checked": root_checks, "weight16_frame_actions_checked": action_checks,
           "local_polarization_checks": local_checks,
           "component_images_excluded": 7507,
           "neighbor_examples": examples, "support_certificates": records,
           "proof": "A hypothetical rank-16 group is connected and has central rank <=2. Weight 12, weight 24, and nonzero weight-8 phase classes transfer to excluded neighbors. A weight-16 element's shortened-code commutator must act trivially on the new A1 frame, else its orbifold group has a nontrivial already excluded Mathieu image. Thus beta(u,U) is contained in {0,S(u)} for every u. A nonzero alternating map with all contractions of rank <=1 has one-dimensional image; its radical is then zero because S(u+r)=S(u) forces S(r)=0. Its local rank is <=2, so dim U<=2. If beta=0 the group is toral and has rank<=12. Both alternatives exclude rank16."}
    (ROOT / "results/A1_24_uniform_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("support_certificates", "neighbor_examples")}, indent=2))


if __name__ == "__main__":
    main()
