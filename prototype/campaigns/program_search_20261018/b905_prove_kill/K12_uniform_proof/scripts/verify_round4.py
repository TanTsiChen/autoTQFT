#!/usr/bin/env python
"""Independent exact verification; imports no round-four producer."""
import hashlib
import itertools
import json
import os
from collections import Counter, deque
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round4"


def words(rows):
    ans = {0}
    for row in rows:
        ans |= {x ^ row for x in list(ans)}
    return ans


def independent(rows):
    chosen, generated = [], {0}
    for x in rows:
        if x not in generated:
            chosen.append(x)
            generated |= {x ^ y for y in list(generated)}
    return chosen


def bits(x, n):
    return [(x // (2 ** j)) % 2 for j in range(n)]


def bilinear(x, y):
    # A separate implementation, with the alternating pairs swapped first.
    sy = (y & 63) | ((y & 0x540) << 1) | ((y & 0xA80) >> 1)
    return (x & sy).bit_count() % 2


def verify_lattice():
    d = json.loads((OUT / "lattice_attempt.json").read_text())
    J = sp.Matrix(d["character_gram"])
    B = sp.Matrix(d["overlattice_basis_in_character_basis"])
    R = sp.Matrix(d["glue_generator_rows"])
    G = sp.Matrix(d["gram"])
    assert B * J * B.T == G
    assert G.det() == 1 and J.det() == 4096
    assert all(x.q == 1 for x in G) and all(G[i, i] % 2 == 0 for i in range(32))
    # Sylvester's criterion, using every leading principal minor.
    assert all(J[:i, :i].det() > 0 for i in range(1, 33))
    assert abs(B.det()) == sp.Rational(1, 64)
    assert all(x.q == 1 for x in B.inv())
    assert all(x.q == 1 for x in 2 * B)
    H = words(d["glue_basis_masks"])
    assert len(H) == 64 and H == set(d["glue_words"])
    blocks = [1 << i for i in range(6)] + [192, 768, 3072]
    assert not any(h and h & m == h for h in H for m in blocks)
    assert not any(h.bit_count() == 2 and h & 63 == h for h in H)
    negative_masks = [sum(m for label, m in zip(d["character_labels"], blocks) if label >> j & 1)
                      for j in range(8)]
    fixed_glue = {h for h in H if all((h & m) in H for m in negative_masks)}
    assert fixed_glue == {0}
    D = R * J * R.T
    for h in H:
        x = sp.Matrix(1, 12, bits(h, 12))
        assert (x * D * x.T)[0] % 2 == 0
        assert all(v.q == 1 for v in x * R * B.inv())
    signs = list(map(sp.Matrix, d["isometries"]))
    for i, S in enumerate(signs):
        assert S * S == sp.eye(32) and S.T * G * S == G
        assert all(x.q == 1 for x in S)
        for T in signs[:i]:
            assert S * T == T * S
        diagonal = []
        for label, n in zip(d["character_labels"], d["character_ranks"]):
            diagonal += [-1 if label >> i & 1 else 1] * n
        assert S.T == B * sp.diag(*diagonal) * B.inv()
    assert len(words(d["character_labels"])) == 256
    # Reconstruct the phase equations directly, one variable at a time.
    phase_tests = d["glue_basis_masks"]
    block_labels = [1, 2, 4, 8, 16, 32, 64, 64, 128, 128, 255, 255]
    eq = []
    for g in range(8):
        for h in phase_tests:
            a, rhs = 0, 0
            for j in range(12):
                if h >> j & 1:
                    if block_labels[j] >> g & 1:
                        rhs ^= int(j < 6)
                    else:
                        a ^= 1 << (12 * g + j)
            eq.append((a, rhs))
    for g, f in itertools.combinations(range(8), 2):
        for h in phase_tests:
            a = 0
            for j in range(12):
                if h >> j & 1:
                    if block_labels[j] >> g & 1:
                        a ^= 1 << (12 * f + j)
                    if block_labels[j] >> f & 1:
                        a ^= 1 << (12 * g + j)
            eq.append((a, 0))
    assert eq == list(map(tuple, d["radical_phase_equations"]))
    w = d["radical_phase_xor_witness"]
    lhs = rhs = 0
    used = []
    for j, (a, b) in enumerate(eq):
        if w >> j & 1:
            lhs ^= a
            rhs ^= b
            used.append(j)
    assert lhs == 0 and rhs == 1
    return {"rank": 32, "determinant": 1, "glue_order": 64,
            "image_rank": 8, "fixed_glue_dimension": 0,
            "phase_contradiction_equations_zero_based": used,
            "elementary_lift_section_exists": False}


def transformed(z, g):
    ans = []
    for x in z:
        y = 0
        for j in range(12):
            if x >> j & 1:
                y ^= g[j]
        ans.append(y)
    return tuple(sorted(ans))


def verify_elementary():
    data = json.loads((OUT / "elementary_exclusion.json").read_text())
    # Enumerate quotient planes by their UNIQUE increasing two smallest
    # nonzero quotient vectors; no producer's pair-deduplication is used.
    representatives = [x for x in range(1, 4096)
                       if x < (x ^ 63) and not bilinear(x, 63)]
    spaces = set()
    for a in representatives:
        for b in representatives:
            if a >= b or bilinear(a, b):
                continue
            third = min(a ^ b, a ^ b ^ 63)
            if b < third:
                spaces.add(tuple(sorted(words([63, a, b]) - {0})))
    assert len(spaces) == 1023 * 510 // 6 == 86955
    counts = Counter()
    allowed = set()
    for z in spaces:
        if any(x in z for x in (3, 5, 9, 17, 33, 6, 10, 18, 34, 12, 20, 36, 24, 40, 48)):
            counts["determinant_two_pair"] += 1
        elif any(x in z for x in (64, 128, 192, 256, 512, 768, 1024, 2048, 3072)):
            counts["single_character_glue"] += 1
        else:
            a = next(x for x in z if x != 63)
            b = next(x for x in z if x not in words([63, a]))
            multiplicities = Counter((a >> j & 1, b >> j & 1) for j in range(6))
            if max(multiplicities.values()) > 3:
                counts["phase_function_multiplicity"] += 1
            else:
                counts["None"] += 1
                allowed.add(z)
    assert dict(counts) == data["initial_rejections"]
    generators = data["coordinate_generators"]
    for g in generators:
        assert len(words(g)) == 4096
        assert transformed([63], g) == (63,)
        assert all(bilinear(g[i], g[j]) == bilinear(1 << i, 1 << j)
                   for i in range(12) for j in range(12))
    covered = set()
    contradictions = 0
    expected_checks = {s for s in range(1, 512) if (s & 63).bit_count() >= 3}
    for record in data["orbits"]:
        rep = tuple(record["representative"])
        orbit, queue = {rep}, deque([rep])
        while queue:
            for g in generators:
                z = transformed(queue[0], g)
                if z not in orbit:
                    assert z in allowed
                    orbit.add(z)
                    queue.append(z)
            queue.popleft()
        assert len(orbit) == record["orbit_size"]
        assert not orbit & covered
        covered |= orbit
        assert hashlib.sha256(json.dumps(sorted(orbit)).encode()).hexdigest() == record["orbit_sha256"]
        ann = independent(h for h in range(1, 4096)
                          if all(not bilinear(h, z) for z in rep))
        assert len(ann) == 9
        assert {t["sign_check"] for t in record["phase_tests"]} == expected_checks
        for test in record["phase_tests"]:
            check = test["sign_check"]
            signs = independent(s for s in range(1, 512) if (s & check).bit_count() % 2 == 0)
            # Greedy ordering agrees with the canonical single-check basis.
            assert len(signs) == 8
            coordinates = list(range(6)) + [6, 6, 7, 7, 8, 8]
            w = test["contradiction"]
            assert isinstance(w, int) and w > 0 and w.bit_length() <= 324
            lhs = [0] * 96
            rhs = 0
            for index in range(324):
                if not (w >> index & 1):
                    continue
                if index < 72:
                    g, hindex = divmod(index, 9)
                    h = ann[hindex]
                    for j, block in enumerate(coordinates):
                        if h >> j & 1:
                            if signs[g] >> block & 1:
                                rhs ^= int(j < 6)
                            else:
                                lhs[12 * g + j] ^= 1
                else:
                    pair_index, hindex = divmod(index - 72, 9)
                    g, f = list(itertools.combinations(range(8), 2))[pair_index]
                    h = ann[hindex]
                    for j, block in enumerate(coordinates):
                        if h >> j & 1:
                            if signs[g] >> block & 1:
                                lhs[12 * f + j] ^= 1
                            if signs[f] >> block & 1:
                                lhs[12 * g + j] ^= 1
            assert not any(lhs) and rhs == 1
            contradictions += 1
    assert covered == allowed
    assert contradictions == 3360 and data["survivors"] == 0
    # Equality in compression: three independent two-variable OR functions.
    polar_ranks = []
    for selected in range(1, 8):
        def f(x):
            return sum(bool((x >> (2 * j)) & 3) for j in range(3) if selected >> j & 1) % 2
        rows = [sum((f((1 << i) ^ (1 << j)) ^ f(1 << i) ^ f(1 << j)) << j
                    for j in range(6)) for i in range(6)]
        polar_ranks.append(len(independent(rows)))
        assert polar_ranks[-1] == 2 * selected.bit_count()
    return {"three_spaces": len(spaces), "admissible_spaces": len(allowed),
            "orbits": len(data["orbits"]), "xor_contradictions": contradictions,
            "compression_equality_polar_ranks": polar_ranks,
            "all_glue_zero_fixed_rank21_excluded": True}


def verify_non_elementary():
    data = json.loads((OUT / "non_elementary_exclusion.json").read_text())
    def beta(x, y):
        return ((x & y & 15).bit_count() + (x >> 4 & 1) * (y >> 5 & 1)
                + (x >> 5 & 1) * (y >> 4 & 1)) % 2
    spaces = set()
    for a in range(1, 64):
        for b in range(a + 1, 64):
            w = words([15, a, b])
            if len(w) == 8 and all(beta(x, y) == 0 for x in w for y in w):
                spaces.add(tuple(sorted(w)))
    assert len(spaces) == 15
    expected = {(w, c) for w in spaces for c in range(64) if c == min(c ^ x for x in w)}
    seen = set()
    single_count = model_count = 0
    for record in data["carriers"]:
        P, c = record["P"], record["c"]
        w = tuple(sorted(words(P)))
        assert (w, c) in expected and (w, c) not in seen
        seen.add((w, c))
        if "single_character_glue" in record:
            x = record["single_character_glue"]
            assert x in w and x and x & 15 == 0 and beta(c, x) == 0
            single_count += 1
            continue
        T = sp.Matrix(record["carrier_basis"])
        Ti = T.inv()
        assert abs(T.det()) == sp.Rational(1, 128)
        I = sp.eye(10)
        h = sp.Matrix([sp.Rational(1, 4)] * 4 + [sp.Rational(c >> j & 1, 2) for j in range(6)])
        generators = [I[:, j] for j in range(10)] + [h]
        generators += [(I[:, 0] + I[:, j]) / 2 for j in range(1, 4)]
        generators += [sp.Matrix([beta(c, p), 0, 0, 0] + bits(p, 6)) / 2 for p in P]
        assert all(x.q == 1 for v in generators for x in Ti * v)
        # The original generators give exactly 128 classes modulo Z^10.
        residues4 = {tuple([0] * 10)}
        for v in generators[10:]:
            vv = [int(4 * x) % 4 for x in v]
            residues4 = {tuple((a[j] + t * vv[j]) % 4 for j in range(10))
                         for a in residues4 for t in range(4)}
        assert len(residues4) == 128
        assert len(record["tests"]) == 6
        for test in record["tests"]:
            check = test["inner"] | 240 | (test["alternating_bit"] << 8)
            B = test["sign_basis"]
            image = words(B)
            assert len(image) == 128
            assert all((s & 15).bit_count() % 2 == 0 and (s & 768).bit_count() % 2 == 0
                       and (s & check).bit_count() % 2 == 0 for s in image)
            signs = [Ti * sp.diag(*[-1 if s >> j & 1 else 1 for j in range(10)]) * T for s in B]
            assert all(x.q == 1 for S in signs for x in S)
            columns = [sum((int(S[i, j]) - int(i == j)) % 2 << i for i in range(10))
                       for S in signs for j in range(10)]
            U = test["U_basis"]
            assert len(words(U)) == 64 and set(columns) <= words(U)
            assert [columns[i] for i in test["U_source_columns"]] == U
            for j in range(4):
                v = Ti[:, 4 + j]
                assert all(x.q == 1 for x in v)
                residue = sum((int(v[i]) % 2) << i for i in range(10))
                assert residue and residue == test["odd_coordinate_residues"][j]
                m = test["residue_U_coefficients"][j]
                total = 0
                for i, u in enumerate(U):
                    if m >> i & 1:
                        total ^= u
                assert total == residue
                assert all(all(x.q == 1 and x % 2 == 0 for x in S * v - v) for S in signs)
                # Norm is 2 * an odd local unit. Therefore q(residue)=1
                # for every even integral local Gram realization, with no
                # assumption on the high unit digits.
            # Two active words exhibit a nonzero pairing in U for ALL units.
            pair_signs = [next(s for s in image if s & 15 == a) for a in (3, 5)]
            va, vb = [sp.diag(*[1 - (-1 if s >> j & 1 else 1) for j in range(10)]) * h
                      for s in pair_signs]
            assert all(x.q == 1 for x in Ti * va) and all(x.q == 1 for x in Ti * vb)
            assert sum(int(4 * va[j] * vb[j]) for j in range(4)) % 2 == 1
            assert all(x.q == 1 for x in list(va[4:, :]) + list(vb[4:, :]))
            model_count += 1
    assert seen == expected and single_count == 36 and model_count == 504
    return {"carriers": len(seen), "single_character_rejections": single_count,
            "unit_independent_odd_radical_models": model_count,
            "nu_at_least": 1, "k_at_most": 14, "rank22_excluded": True,
            "rank21_excluded": False}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    result = {"status": "PASS", "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "lattice": verify_lattice(), "elementary": verify_elementary(),
              "non_elementary": verify_non_elementary(),
              "KILL": False, "c32_closed": False}
    result["sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in [OUT / "lattice_attempt.json", OUT / "elementary_exclusion.json",
                                  OUT / "non_elementary_exclusion.json", Path(__file__),
                                  ROOT / "scripts/round4_elementary.py", ROOT / "scripts/round4_nonel_certificate.py"]}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
