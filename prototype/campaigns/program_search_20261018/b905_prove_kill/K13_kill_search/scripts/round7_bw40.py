"""Four BW40 reverse bounds.  Conditional numbers are never full maxima."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sympy as sp

from algebra import quadratic_index, rank

ROOT = Path(__file__).resolve().parents[1]


def form_gram(values, n):
    G = [[0]*n for _ in range(n)]
    for i in range(n):
        G[i][i] = 2*values[1 << i]
        for j in range(i):
            G[i][j] = G[j][i] = values[(1 << i) ^ (1 << j)] ^ values[1 << i] ^ values[1 << j]
    return G


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    linear = [sum(((a & x).bit_count() % 2) << x for x in range(16)) for a in range(16)]
    forms = set(linear) | {x | y for x in linear for y in linear}
    differences = {x ^ y for x in forms for y in forms}
    records = []
    for table in sorted(differences):
        values = [(table >> x) & 1 for x in range(16)]
        invariant = quadratic_index(form_gram(values, 4))
        codimension = 4 - invariant['witt_index']
        assert codimension <= 2
        records.append(dict(truth_table=table, **invariant, singular_codimension=codimension))
    sign_basis = [1 | (1 << i) for i in range(1, 16)]
    q = lambda w: (w.bit_count()//2) % 2
    gram = [[2*q(x) if i == j else q(x ^ y) ^ q(x) ^ q(y)
             for j, y in enumerate(sign_basis)] for i, x in enumerate(sign_basis)]
    spin = quadratic_index(gram)
    assert spin['polar_rank'] == 14 and spin['arf'] == 0
    assert spin['witt_index'] == 8 and not spin['radical_odd']
    high = []
    for kind in ('real_plus', 'quaternion_minus', 'complex_radical'):
        for s in range(5):
            epsilon = int(kind == 'complex_radical')
            if kind == 'quaternion_minus' and s == 0:
                continue
            D = 2**(s + int(kind != 'real_plus'))
            compression = 2**(s+epsilon)
            if compression < 4 or 16 % D:
                continue
            loss = s + int(kind != 'real_plus')
            assert loss <= 4
            high.append(dict(type=kind, half_polar_rank=s, radical_defect=epsilon,
                             real_irreducible_dimension=D, compression=compression,
                             square_singular_codimension=loss))
    bw = json.loads((ROOT / 'results/bw32_witness.json').read_text())
    e8 = json.loads((ROOT / 'results/e8_witness.json').read_text())
    B, A = sp.Matrix(bw['B']), sp.Matrix(e8['B'])
    b = B.row(28)
    e = A.row(0)+A.row(1)
    assert (b*b.T)[0]/8 == (e*e.T)[0]/2 == 4
    assert rank(bw['toral_basis']+[1 << 28]) == 16
    assert rank(e8['toral_basis']+[3]) == 4
    branches = []
    for name, d, m in [('D9', 1, 7), ('E7_A2', 0, 2), ('D8', 1, 7), ('E7_A1', 0, 2)]:
        branches.append(dict(roots=name, quantum_orbit_log2_upper=d,
            mixed_singular_codimension_upper=m, reverse_additive_excess=d+m-1,
            conditional_upper_if_base_rank_25=25+d+m-1,
            unconditional_modular_upper=40, full_rank_exact=None, closed=False,
            rank_lower_all_neighbours=25 if name == 'D9' else 21))
    paths = ['round7_bw40.tex', 'scripts/round7_bw40.py', 'scripts/verify_round7_bw40.py',
             'results/round6_bw40.json', 'results/round6_bw40_d9.json',
             'results/bw32_witness.json', 'results/e8_witness.json']
    out = dict(status='PARTIAL; no BW40 branch closed', base_rank_lower=25, base_rank_upper=40,
        base_rank_exact=None, branches=branches, OR_difference_forms=records,
        OR_singular_codimension_histogram=dict(Counter(r['singular_codimension'] for r in records)),
        spin_even16=spin, high_compression_profiles=high,
        D9_lower_witness=dict(BW_basis_row=28, E8_basis_rows=[0, 1],
            BW_vector=list(map(int, b)), E8_vector=list(map(int, e)),
            BW_norm=4, E8_norm=4, transported_rank=25,
            scope='Rank lower bound by regular transport; not a full maximum'),
        source_sha256={p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (ROOT / 'results/round7_bw40.json').write_text(json.dumps(out, indent=2)+'\n')
    print('PASS finite reductions; all four BW40 full maxima remain unresolved')


if __name__ == '__main__':
    main()
