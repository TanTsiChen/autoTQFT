"""Historical starting bounds for Nos.16,25; superseded by the continuation."""
import json
from pathlib import Path
from check_bounds import span, subspaces

ROOT = Path(__file__).resolve().parents[1]


def main():
    # No. 16: |C|=128 in C4^4 x C2^4. Its intersection with the
    # SU(2)^4 centers is either trivial or the all-one line.
    branches16 = []
    for order, connected_bound in ((1, 3), (2, 2)):
        projection_order = 128//order
        components = 256//projection_order
        component_bound = components.bit_length()-1
        bound = connected_bound + component_bound
        assert bound == 4
        branches16.append(dict(pure_A1_center_kernel_order=order,
                               projection_onto_A3_centers_order=projection_order,
                               component_group_order=components,
                               connected_kernel_anomaly_free_bound=connected_bound,
                               component_two_rank_upper_bound=component_bound,
                               total_kernel_bound=bound))
    # No. 25: possible U/P glue three-spaces in the group with coordinates
    # (D4 vector, D4 spinor, D4 vector, D4 spinor, four C2 vector cosets).
    # The two D4 nonzero cosets all have norm 1; each C2 vector has norm 1.
    # C-evenness implies that every dual glue contains 0000|1111.
    candidates = []
    checked = 0
    for basis in subspaces(8):
        if len(basis) != 3:
            continue
        dual = span(basis)
        if 240 not in dual:
            continue
        checked += 1
        norms = [int(bool(y & 3)) + int(bool(y & 12)) + (y >> 4).bit_count()
                 for y in dual]
        if any(n % 2 or (y and n < 4) for y, n in zip(dual, norms)):
            continue
        def pairing(x, y):
            return (((x & 1)*((y >> 1) & 1)) ^
                    (((x >> 1) & 1)*(y & 1)) ^
                    (((x >> 2) & 1)*((y >> 3) & 1)) ^
                    (((x >> 3) & 1)*((y >> 2) & 1)) ^
                    (((x >> 4) & (y >> 4)).bit_count() & 1))
        c = [x for x in range(256) if all(pairing(x, y) == 0 for y in dual)]
        assert len(c) == 32
        assert {x & 15 for x in c} == set(range(16))
        pure = [x for x in c if (x & 15) == 0]
        assert pure == [0, 240]
        candidates.append(dict(dual_glue=sorted(dual), pure_C2_center_kernel=pure))
    assert checked == 2667 and len(candidates) == 36
    profiles25 = [
        dict(type="real", s=0, radical_bound_per_factor=1,
             ordinary_rank_bound=7, anomaly_free_bound=7),
        dict(type="complex", s=0, common_square_bit=1,
             ordinary_rank_bound=8, anomaly_free_bound=8),
        dict(type="real", s=1, radical_bound_per_factor=0,
             ordinary_rank_bound=5, anomaly_free_bound=5),
        dict(type="quaternionic", s=1, radical_bound_per_factor=1,
             ordinary_rank_bound=9, anomaly_free_bound=8),
        dict(type="complex", s=1, common_square_bit=1,
             ordinary_rank_bound=6, anomaly_free_bound=6),
        dict(type="quaternionic", s=2, radical_bound_per_factor=0,
             ordinary_rank_bound=7, anomaly_free_bound=7),
    ]
    result = dict(status="PASS: historical starting bounds, superseded by continuation_bounds.json and no25_verified.json",
                  no16=dict(central_branches=branches16, kernel_bound=4,
                            adjoint_quotient_bound=16, inner_bound=20,
                            outer_rank=4, final_bound=24),
                  no25=dict(three_spaces_checked=checked, compatible_glues=candidates,
                            kernel_profiles=profiles25, kernel_bound=8,
                            adjoint_quotient_bound=12, inner_bound=20,
                            outer_rank=3, final_bound=23),
                  limitation="These starting estimates alone do not exclude rank 16; use the continuation certificates.")
    (ROOT / "results/open_case_bounds.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "No16_upper_bound": 24,
                      "No25_upper_bound": 23, "compatible_No25_glues": len(candidates)}, indent=2))


if __name__ == "__main__":
    main()
