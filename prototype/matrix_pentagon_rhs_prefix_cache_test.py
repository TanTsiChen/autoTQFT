#!/usr/bin/env python3
"""Structural control for call-local matrix-pentagon product reuse."""

from pathlib import Path


HERE = Path(__file__).resolve().parent
VERIFY = (HERE / "jl" / "src" / "Verify.jl").read_text(encoding="utf-8")


def _fusion(left: str, right: str, target: str) -> int:
    """The frozen Z5+5 near-group fusion rule, reconstructed from N alone."""
    if left != "rho" and right != "rho":
        value = (int(left[1:]) + int(right[1:])) % 5
        return int(target == f"g{value}")
    if left != "rho" or right != "rho":
        return int(target == "rho")
    return 5 if target == "rho" else int(target.startswith("g"))


def _operation_counts() -> tuple[int, int, int, int, int, int]:
    labels = [f"g{index}" for index in range(5)] + ["rho"]
    equations = 0
    lhs_terms = 0
    rhs_terms = 0
    unique_rhs_prefixes = 0
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        for f in labels:
                            for g in labels:
                                for k in labels:
                                    base = (
                                        _fusion(a, b, f) *
                                        _fusion(f, c, g) *
                                        _fusion(g, d, e) *
                                        _fusion(a, k, e)
                                    )
                                    if not base:
                                        continue
                                    right_paths = sum(
                                        _fusion(c, d, ell) *
                                        _fusion(b, ell, k)
                                        for ell in labels)
                                    if not right_paths:
                                        continue
                                    equations += base * right_paths
                                    lhs_terms += base * sum(
                                        _fusion(c, d, ell) *
                                        _fusion(b, ell, k) *
                                        _fusion(f, ell, e)
                                        for ell in labels)
                                    for h in labels:
                                        unique = (
                                            base * _fusion(b, c, h) *
                                            _fusion(a, h, g) *
                                            _fusion(h, d, k)
                                        )
                                        unique_rhs_prefixes += unique
                                        rhs_terms += unique * right_paths
    direct_multiplications = lhs_terms + 2 * rhs_terms
    cached_multiplications = (
        lhs_terms + unique_rhs_prefixes + rhs_terms)
    return (
        equations, lhs_terms, rhs_terms, unique_rhs_prefixes,
        direct_multiplications, cached_multiplications)


def main() -> int:
    body = VERIFY[
        VERIFY.index("function _verify_fusion_category_v2_loaded"):
        VERIFY.index("function verify_fusion_category_v2")]
    ordered = (
        "for k in positive_right_inputs[(a, e)]",
        "rhs_prefix_reuse = sum(",
        "rhs_prefix_cache = rhs_prefix_reuse > 1 ?",
        "for l in positive_outputs[(c, d)]",
        "for s1 in 1:Nv(b, c, h)",
        "get!(rhs_prefix_cache, cache_key) do",
        "rhs += prefix *",
    )
    positions = []
    search_from = 0
    for fragment in ordered:
        position = body.index(fragment, search_from)
        positions.append(position)
        search_from = position + len(fragment)
    assert positions == sorted(positions)
    assert body.count(
        "rhs_prefix_cache = rhs_prefix_reuse > 1 ?") == 1
    assert body.count("function FMel_known_supported(") == 1
    assert (
        "h, m1, m2, s1, s2,\n"
        "                                            m3, t1, r2"
    ) in body
    assert "rhs_prefix_reuse > 1" in body
    assert "global rhs_prefix_cache" not in body
    pentagon_body = body[body.index("pentagon_progress ="):]
    assert pentagon_body.count("FMel_known_supported(") == 7
    assert "FMel(" not in pentagon_body

    counts = _operation_counts()
    assert counts == (
        61_250, 219_275, 4_114_250, 219_275, 8_447_775, 4_552_800)
    uncached_f_value_requests = 2 * counts[1] + 3 * counts[2]
    cached_f_value_requests = (
        2 * counts[1] + 2 * counts[3] + counts[2])
    avoided_support_lookups = 4 * cached_f_value_requests
    assert uncached_f_value_requests == 12_781_300
    assert cached_f_value_requests == 4_991_350
    assert avoided_support_lookups == 19_965_400
    print(
        "matrix_pentagon_rhs_prefix_cache_test=PASS "
        "z5_equations=61250 rhs_requests=4114250 unique_prefixes=219275 "
        "direct_multiplications=8447775 cached_multiplications=4552800 "
        "uncached_f_value_requests=12781300 "
        "cached_f_value_requests=4991350 "
        "avoided_support_lookups=19965400 "
        "persistent=false resume=false authority=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
