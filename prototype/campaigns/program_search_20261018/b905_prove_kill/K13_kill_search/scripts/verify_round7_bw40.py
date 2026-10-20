"""Independent subspace, binomial, and coordinate checks of BW40 reductions."""
from collections import Counter
from itertools import combinations
from math import comb
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def spaces(n):
    found = {frozenset([0])}
    frontier = list(found)
    while frontier:
        U = frontier.pop()
        for v in range(1, 1 << n):
            if v in U: continue
            W = U | {v ^ x for x in U}
            if W not in found:
                found.add(W)
                frontier.append(W)
    return found


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    path = ROOT / 'results/round7_bw40.json'
    data = json.loads(path.read_text())
    for name, digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    subspaces = spaces(4)
    OR = {sum(1 << x for x in range(16) if x not in U) for U in subspaces if len(U) >= 4}
    differences = {f ^ g for f in OR for g in OR}
    assert len(OR) == 51
    assert {r['truth_table'] for r in data['OR_difference_forms']} == differences
    counts = Counter()
    for row in data['OR_difference_forms']:
        zeros = {x for x in range(16) if not (row['truth_table'] >> x & 1)}
        index = max(len(U).bit_length()-1 for U in subspaces if U <= zeros)
        assert index == row['witt_index']
        assert 4-index == row['singular_codimension'] <= 2
        counts[str(4-index)] += 1
    assert dict(counts) == data['OR_singular_codimension_histogram']
    zeros = sum(comb(16, k) for k in range(0, 17, 4))
    assert zeros == 2*((1 << 13)+(1 << 6)) == 16512
    assert data['spin_even16']['witt_index'] == 8
    # Independent canonical real-module list, keeping actual dimensions.
    profiles = set()
    for s in range(5):
        for kind, extra, epsilon in [('real_plus', 0, 0), ('quaternion_minus', 1, 0),
                                     ('complex_radical', 1, 1)]:
            if kind == 'quaternion_minus' and not s: continue
            dimension = 1 << (s+extra)
            if (1 << (s+epsilon)) >= 4 and dimension <= 16:
                profiles.add((kind, s, epsilon, dimension, s+extra))
    assert profiles == {(r['type'], r['half_polar_rank'], r['radical_defect'],
                         r['real_irreducible_dimension'], r['square_singular_codimension'])
                        for r in data['high_compression_profiles']}
    w = data['D9_lower_witness']
    b = [2 if (x & ~28) == 0 else 0 for x in range(32)]
    e = [2, 2, 0, 0, 0, 0, 0, 0]
    assert b == w['BW_vector'] and e == w['E8_vector']
    assert sum(x*x for x in b) == 32 and sum(x*x for x in e) == 8
    old = json.loads((ROOT/'results/bw32_witness.json').read_text())
    assert (1 << 28) in old['toral_basis']
    old_e8 = json.loads((ROOT/'results/e8_witness.json').read_text())
    assert 3 in old_e8['toral_basis']
    assert w['transported_rank'] == old['rank']+old_e8['rank'] == 25
    assert data['base_rank_exact'] is None
    for row in data['branches']:
        assert not row['closed'] and row['full_rank_exact'] is None
        assert row['conditional_upper_if_base_rank_25'] == 24 + row['quantum_orbit_log2_upper'] + row['mixed_singular_codimension_upper']
        assert row['unconditional_modular_upper'] == 40
    out = dict(status='PASS', OR_forms_checked=len(differences), subspaces_checked=len(subspaces),
        binomial_spin_zeros=zeros, high_compression_profiles=len(profiles),
        D9_attained_rank=25, BW40_branches_closed=0,
        artifact_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        scope='Arithmetic and inherited theorem inputs; conditional bounds are not exact maxima')
    (ROOT/'results/round7_bw40_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
