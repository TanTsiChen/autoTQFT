"""Independently read back certificate files; verify scopes and exact arithmetic."""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from lattice_exact import (all_subspaces, assert_even_unimodular, binary_basis,
    binary_span, bits, cocycle, compose, integral, mask, preimage_basis)
from check_certificates import type_congruences
from search_bw32 import witt_index

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def mat(rows):
    return sp.Matrix(len(rows), len(rows[0]) if rows else 0,
                     [sp.Rational(x) for row in rows for x in row])


def action(G, K, images, expected_rank):
    n = G.rows
    assert_even_unimodular(G)
    k = K.cols
    assert len(binary_basis(mask(K[:, j]) for j in range(k))) == k
    Q = K.T * G * K
    assert all(Q[i, i] % 4 == 0 for i in range(k))
    assert all(x % 2 == 0 for x in Q)
    assert len(images).bit_count() == 1
    b = len(images).bit_length() - 1
    assert expected_rank == k + b
    C = cocycle(G)
    decoded = []
    total = 0
    for record in images:
        S, U, p = mat(record["matrix"]), mat(record["fixed_basis"]), record["phase_mask"]
        assert S * S == sp.eye(n) and S.T * G * S == G
        assert all(x % 2 == 0 for x in (S - sp.eye(n)) * K)
        assert (S - sp.eye(n)) * U == sp.zeros(n, U.cols)
        assert U.cols == n - (S - sp.eye(n)).rank()
        if U.cols:
            D = smith_normal_form(sp.Matrix(U.rows, U.cols, [int(x) for x in U]), domain=sp.ZZ)
            assert all(abs(D[i, i]) == 1 for i in range(U.cols))
        types = type_congruences(G, S, p, U, K)
        assert types == record["type_checks"]
        total += types["checks"] * types["fiber_size"]
        decoded.append((S, p))
    assert total == 1 << expected_rank
    assert len({tuple(S) for S, _ in decoded}) == 1 << b
    assert decoded[0] == (sp.eye(n), 0)
    for x, a in enumerate(decoded):
        for y, c in enumerate(decoded):
            assert compose(C, a, c) == decoded[x ^ y]
    return total


def bridge(G, K, record):
    n = G.rows
    T, H = mat(record["M_basis"]), mat(record["N_gram"])
    assert T == preimage_basis([mask(K[:, j]) for j in range(K.cols)], n)
    assert H == T.T * G * T / 2
    assert_even_unimodular(H)
    components = [mat(x["basis_in_N"]) for x in record["components"]]
    assert abs(sp.Matrix.hstack(*components).det()) == 1
    for i, U in enumerate(components):
        J = U.T * H * U
        assert J == mat(record["components"][i]["gram"])
        assert_even_unimodular(J)
        assert U.cols == record["components"][i]["rank"] and U.cols % 8 == 0
        for V in components[:i]:
            assert U.T * H * V == sp.zeros(U.cols, V.cols)
    pb, ib = record["P_basis_masks"], record["I_basis_masks"]
    assert len(binary_basis(pb)) == record["P_dimension"]
    assert len(binary_basis(ib)) == record["I_dimension"]
    assert len(binary_basis(pb + ib)) == len(pb)
    assert all(0 <= x < 1 << n for x in pb + ib)
    P, I = binary_span(pb), binary_span(ib)
    assert all(x.bit_count() % 4 == 0 for x in P)
    assert all((x & y).bit_count() % 4 == 0 for x in P for y in I)
    assert len(P) * len(I) == record["product_checks"]


def independent_quadratic_checks():
    """Compare the Witt formula to actual enumeration, for every form in <=4 variables."""
    checked = 0
    for n in range(5):
        spaces = [(len(K), binary_span(K)) for K in all_subspaces(n)]
        for coefficients in range(1 << (n * (n + 1) // 2)):
            G = sp.zeros(n)
            pos = 0
            for i in range(n):
                G[i, i] = 2 * ((coefficients >> pos) & 1)
                pos += 1
            cross = []
            for i in range(n):
                for j in range(i):
                    G[i, j] = G[j, i] = (coefficients >> pos) & 1
                    if G[i, j]:
                        cross.append((i, j))
                    pos += 1
            vals = [((coefficients & ((1 << n) - 1) & x).bit_count()
                     + sum(((x >> i) & 1) * ((x >> j) & 1) for i, j in cross)) & 1
                    for x in range(1 << n)]
            exact = max(d for d, words in spaces if all(vals[x] == 0 for x in words))
            assert witt_index(G) == exact
            checked += 1
    assert checked == 1099
    return checked


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    manifest = json.loads((OUT / "certificates.json").read_text())
    for name, digest in manifest["input_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    total = 0
    for run in manifest["runs"]:
        d = json.loads((OUT / (run["name"] + ".json")).read_text())
        G, K = mat(d["gram"]), mat(d["toral_generators"])
        count = action(G, K, d["images"], d["r"])
        assert count == d["group_elements_covered"]
        assert count == d["independent_norm_enumeration"]["enumerated"]
        bridge(G, K, d["bridge"])
        assert d["bridge"]["P_dimension"] + d["bridge"]["I_dimension"] == d["r"]
        assert d["r"] > d["bridge"]["coarse_coordinate_dimension_capacity"]
        total += count
    e8 = json.loads((OUT / "e8_exhaustive.json").read_text())
    w = e8["reflection"]["sharp_nonmaximal_toral_witness"]
    G = mat(w["gram"])
    K = sp.Matrix.hstack(*(bits(x, 8) for x in w["toral_basis_masks"]))
    total += action(G, K, w["images"], w["r"])
    T = mat(w["M_basis"])
    assert T == preimage_basis(w["toral_basis_masks"], 8)
    S = mat(w["images"][1]["matrix"])
    J = T.inv() * (sp.eye(8) + S) * T / 2
    assert J == mat(w["nonintegral_projector"]) and not integral(J)
    assert (T.T * G * T / 2).det() == 4
    assert e8["singular_subspace_counts"] == [1, 135, 1575, 2025, 270]
    assert e8["sign_image"]["counts"]["mixed_polar_pairs"] == 540
    nie = json.loads((OUT / "niemeier.json").read_text())
    assert len(nie["records"]) == 24
    for d in nie["records"]:
        source = ROOT / "sources/niemeier" / d["catalogue_file"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
        G = mat(d["gram"])
        K = sp.Matrix.hstack(*(bits(x, 24) for x in d["toral_basis_masks"]))
        assert_even_unimodular(G)
        for (S, U), t in zip([(sp.eye(24), sp.eye(24)), (-sp.eye(24), sp.zeros(24, 0))], d["type_checks"]):
            assert type_congruences(G, S, 0, U, K) == t
        bridge(G, K, d["bridge"])
        assert d["group_elements_covered"] == d["norm_enumeration"]["enumerated"] == 8192
        total += d["group_elements_covered"]
    search = json.loads((OUT / "bw32_search.json").read_text())
    assert search["subspace_count"] == sum(search["image_rank_counts"].values()) == 417199
    assert len(search["records"]) == 11051
    assert search["not_excluded_count"] == 0
    assert all(r["upper_rank"] <= 20 for r in search["records"])
    assert search["negation_always_adjoined"] is False
    quadratic_checks = independent_quadratic_checks()
    for script in sorted((ROOT / "scripts").glob("*.py")):
        compile(script.read_text(), str(script), "exec")
    result = {"status": "passed", "python": sys.executable,
              "input_files_unchanged": len(manifest["input_sha256"]),
              "sharp_action_certificates": len(manifest["runs"]),
              "nonmaximal_sharp_action_certificates": 1, "niemeier_lattices": 24,
              "group_element_instances_verified": total,
              "independent_quadratic_form_tests": quadratic_checks,
              "restricted_BW32_subspace_search": 417199,
              "universal_Statement_L": "open",
              "lean": "mathematical bridge specification provided; not compiled",
              "result_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sorted(OUT.glob("*.json")) if p.name not in ["verification.json", "delivery.json", "latex_build.json"]}}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "result_sha256"}, indent=2))


if __name__ == "__main__":
    main()
