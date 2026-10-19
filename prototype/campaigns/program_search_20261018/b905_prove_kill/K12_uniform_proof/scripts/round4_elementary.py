#!/usr/bin/env python
"""Exhaust the radical phase spaces at the elementary-six zero-fixed boundary.

Only finite bilinear discriminant data are used.  No positive lattice or
quadratic refinement is chosen in this all-glue exclusion screen.
"""
import hashlib
import itertools
import json
import os
from collections import Counter, deque
from pathlib import Path

from round4_explore import linear_solve, pairing, rank, span

ROOT = Path(__file__).resolve().parents[1]
P = 63
MASKS = [1 << j for j in range(6)] + [3 << j for j in (6, 8, 10)]


def basis(words):
    ans = []
    for x in words:
        if rank(ans + [x]) > len(ans):
            ans.append(x)
    return ans


def phase_spaces():
    representatives = [x for x in range(1, 4096)
                       if x < (x ^ P) and not pairing(x, P)]
    spaces = set()
    for i, a in enumerate(representatives):
        for b in representatives[i + 1:]:
            if not pairing(a, b):
                words = tuple(sorted((P, a, a ^ P, b, b ^ P, a ^ b, a ^ b ^ P)))
                if len(set(words)) == 7:
                    spaces.add(words)
    return spaces


def reject(words):
    if any(x & P == x and x.bit_count() == 2 for x in words):
        return "determinant_two_pair"
    if any(any(x & m == x for m in MASKS[6:]) for x in words):
        return "single_character_glue"
    a = next(x for x in words if x != P)
    b = next(x for x in words if x not in (P, a, a ^ P))
    counts = Counter(((a >> j) & 1, (b >> j) & 1) for j in range(6))
    if max(counts.values()) > 3:
        return "phase_function_multiplicity"
    return None


def generators():
    maps = []
    def permutation(p):
        maps.append([1 << p[j] for j in range(12)])
    for j in range(5):
        p = list(range(12))
        p[j], p[j + 1] = p[j + 1], p[j]
        permutation(p)
    for j in (6, 8):
        p = list(range(12))
        p[j:j + 4] = p[j + 2:j + 4] + p[j:j + 2]
        permutation(p)
    for j in (6, 8, 10):
        p = list(range(12))
        p[j], p[j + 1] = p[j + 1], p[j]
        permutation(p)
        t = [1 << i for i in range(12)]
        t[j] ^= 1 << (j + 1)
        maps.append(t)
    return maps


def table(images):
    ans = [0] * 4096
    for x in range(1, 4096):
        low = x & -x
        ans[x] = ans[x ^ low] ^ images[low.bit_length() - 1]
    return ans


def sign_basis(check):
    pivot = (check & -check).bit_length() - 1
    return [(1 << j) | (((check >> j) & 1) << pivot)
            for j in range(9) if j != pivot]


def equations(zwords, check):
    tests = basis(x for x in range(1, 4096)
                  if all(not pairing(x, z) for z in zwords))
    assert len(tests) == 9
    signs = sign_basis(check)
    masks = [sum(m for i, m in enumerate(MASKS) if s >> i & 1) for s in signs]
    eq = []
    for i, x in enumerate(masks):
        for h in tests:
            eq.append(((h & (4095 ^ x)) << (12 * i), (h & x & P).bit_count() % 2))
    for i, j in itertools.combinations(range(8), 2):
        for h in tests:
            eq.append((((h & masks[i]) << (12 * j)) ^ ((h & masks[j]) << (12 * i)), 0))
    return eq


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    spaces = phase_spaces()
    rejected = Counter(reject(z) for z in spaces)
    remaining = {z for z in spaces if reject(z) is None}
    maps = generators()
    tables = [table(g) for g in maps]
    checks = [x for x in range(1, 512) if (x & P).bit_count() >= 3]
    records = []
    while remaining:
        rep = min(remaining)
        orbit, pending = {rep}, deque([rep])
        while pending:
            z = pending.popleft()
            for t in tables:
                nz = tuple(sorted(t[x] for x in z))
                if nz not in orbit:
                    assert nz in remaining
                    orbit.add(nz)
                    pending.append(nz)
        remaining.difference_update(orbit)
        tests = []
        for check in checks:
            eq = equations(rep, check)
            particular, kernel, witness = linear_solve(eq, 96)
            tests.append({"sign_check": check, "contradiction": witness,
                          "particular": particular, "kernel_dimension": len(kernel)})
        record = {"representative": rep, "basis": basis(rep), "orbit_size": len(orbit),
                  "orbit_sha256": hashlib.sha256(json.dumps(sorted(orbit)).encode()).hexdigest(),
                  "phase_tests": tests}
        records.append(record)
        print(json.dumps({"orbit": len(records), "size": len(orbit),
                          "survivors": sum(t["contradiction"] is None for t in tests),
                          "remaining": len(remaining)}), flush=True)
    out = {"scope": "c=32, elementary d=6, H_B=0, b=8, k=13, z=3",
           "bilinear_space": "I_1^6 + U_2^3", "characteristic_vector": P,
           "isotropic_three_spaces_containing_p": len(spaces),
           "initial_rejections": {str(k): v for k, v in rejected.items()},
           "coordinate_generators": maps, "sign_checks": checks, "orbits": records,
           "phase_systems": len(checks) * len(records),
           "survivors": sum(t["contradiction"] is None for r in records for t in r["phase_tests"])}
    (ROOT / "results/round4/elementary_exclusion.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("orbits", "coordinate_generators", "sign_checks")}))


if __name__ == "__main__":
    main()
