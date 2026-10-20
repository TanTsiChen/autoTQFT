"""Produce one two-A certificate.  Commit it only after separate verification."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from itertools import product

from round6_e8_mixed_higha import glue_certificate, basis

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def profiles(b):
    rows = []
    for swapped in (False, True):
        for pairs in range(b // 2 + 1):
            for p in range(int(swapped or pairs > 0), pairs + int(swapped) + 1):
                if not pairs and not swapped:
                    method = 'odd_B_quaternion_code' if b % 2 else 'inverse_za1a2'
                    bound = 5 * (b + 2)
                elif not pairs:
                    method = 'odd_B_pointwise_E7_code' if b % 2 else 'swapped_A_nu_zero_on_kernel'
                    bound = (10 if b % 2 else 9) + 5 * b
                else:
                    common = (7 if swapped else 9) + 5 * (b - 2 * pairs) + 8 * pairs + p
                    method = 'cover_capacity'
                    bound = common + (3 if swapped else 2)
                assert bound <= 5 * (b + 2)
                rows.append(dict(A_swap=swapped, B_pairs=pairs, permutation_rank=p,
                                 method=method, core_upper_bound=bound,
                                 core_benchmark=5 * (b + 2)))
    return rows


def odd_certificate(b, u):
    # Truth-table functions are used here; the verifier uses zero subspaces.
    lin = {a: sum(((a & x).bit_count() % 2) << x for x in range(16))
           for a in range(16)}
    forms = {0: ()}
    for a in range(1, 16):
        forms[lin[a]] = (a,)
        for c in range(a+1, 16):
            forms[lin[a] | lin[c]] = basis((a, c))
    support_counts = Counter()
    for q, qp in product(forms, repeat=2):
        if q == qp:
            continue
        size = len(basis((*forms[q], *forms[qp])))
        support_counts[size] += 1
        if size == 4:
            assert len(forms[q]) == len(forms[qp]) == 2
    four = [w for w in range(16) if w.bit_count() % 2 == 0]
    polar = [sum((((x ^ y).bit_count()//2 ^ x.bit_count()//2 ^ y.bit_count()//2) & 1) << j
                 for j, y in enumerate((3, 5, 9))) for x in (3, 5, 9)]
    assert len(basis(polar)) == 2
    assert [x for x in four if all((x & y).bit_count() % 2 == 0 for y in four)] == [0, 15]
    return dict(OR_functions=len(forms), unequal_OR_pairs=sum(support_counts.values()),
                support_rank_histogram=dict(support_counts), even_four_words=four,
                even_four_polar_rank=2, even_four_quadratic_radical=[0, 15],
                code_length_before=16*(b+u)+32, code_length_after=16*(b+u)+24,
                cover_rank=b+2+u, maximum_code_map_kernel_rank=b+4+u,
                compressed_code_upper=5*(b+u)+8, group_upper=5*(b+u)+10,
                pointwise_code_length=16*(b+u)+4, pointwise_cover_rank=b+u,
                pointwise_sign_kernel_rank=b+1+u, pointwise_rank_upper=5*(b+u)+1,
                classification_input='../K1/results/sources/yu.txt; Propositions 6.4, 7.5, 7.6, 7.10',
                nonlinear_full_model='F4 elementary model x Q8, indices 1 and 3')


def render_ledger(data):
    rows = data['records']
    closed = sum(r['closed'] for r in rows)
    data.update(classes_closed=closed, classes_exact=closed, classes_unresolved=175-closed,
                newly_closed=closed-33, round7_newly_closed=closed-161)
    data['counts_by_charge'] = {str(c): dict(Counter('closed' if r['closed'] else 'unresolved'
        for r in rows if r['c'] == c)) for c in (40, 48, 56, 64)}
    if closed == 175:
        data['unresolved_route_families'] = 3
        data['remaining_route_families'] = [x for x in data['remaining_route_families']
            if x != 'remaining E8 tensor-power enhanced orbifold full groups']
    data['status'] = 'NOT-KILLED; sequential round-7 certificates'
    data['ordering'] = 'round-6 priority order preserved; round7_closure_history records sequential verification'
    (ROOT / 'results/classes_round7.json').write_text(json.dumps(data, indent=2) + '\n')
    with (ROOT / 'results/classes_round7.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['class', 'c', 'base rank', 'gain bound', 'verdict', 'certificate'])
        for row in rows:
            writer.writerow([row['class_id'], row['c'], row['base_rank'],
                f'<= {row["gain_bound"]}', row['verdict'],
                f'{row["certificate_key"]}: {row["certificate"]}'])
    tex = ['\\begin{longtable}{p{.23\\textwidth}rrrrp{.20\\textwidth}}',
           '\\toprule Class&$c$&Base&Gain&Exact&Certificate\\\\\\midrule']
    for row in rows:
        exact = '?' if row['full_rank_exact'] is None else row['full_rank_exact']
        tex.append(f'{row["display_class"]}&{row["c"]}&{row["base_rank"]}&'
                   f'$\\leq {row["gain_bound"]}$&{exact}&{row["certificate_key"]}\\\\')
    tex += ['\\bottomrule', '\\end{longtable}']
    (ROOT / 'results/classes_round7_table.tex').write_text('\n'.join(tex) + '\n')


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--class-id', required=True)
    args = parser.parse_args()
    original = json.loads((ROOT / 'results/classes_round6.json').read_text())
    ledger = ROOT / 'results/classes_round7.json'
    data = json.loads(ledger.read_text()) if ledger.exists() else deepcopy(original)
    rows = {r['class_id']: r for r in data['records']}
    row = rows[args.class_id]
    assert not row['closed'], 'Class is already certified'
    first = next(r for r in data['records'] if not r['closed'])
    assert row['class_id'] == first['class_id'], 'Finish the first unresolved class before advancing'
    b, u = row['parameters']['b'], row['parameters']['i']
    assert row['parameters']['a'] == 2 and row['parameters']['p'] == 0
    t = row['c'] // 8
    predecessor = f'E8(t={t};p=0,a=2,b={b-1},i={u+1})'
    assert rows[predecessor]['closed'] and rows[predecessor]['full_rank_exact'] == 5*t
    artifact = f'results/round7_a2_t{t}_b{b}.json'
    source_paths = ['round7_mixed_a2.tex', 'round6_mixed_a2.tex', 'round6_mixed_lowb.tex',
                    'round6_e8_mixed_higha.tex', 'round6_pure_b.tex',
                    'results/classes_round6.json', 'scripts/round7_a2.py',
                    'scripts/verify_round7_a2.py']
    if b % 2:
        source_paths += ['round7_a2_odd.tex', '../K1/results/sources/yu.txt']
    certificate = dict(class_id=row['class_id'], c=row['c'], b=b, spectators=u,
        full_rank_exact=5*t, predecessor=predecessor,
        predecessor_certificate=rows[predecessor]['certificate'],
        proof=('round7_a2_odd.tex, odd-B reduction' if b % 2 else
               'round7_mixed_a2.tex, even-B reduction'),
        glue=glue_certificate(2, b), component_profiles=profiles(b),
        lower_bound='results/neighbours_round5.json, adapted E8 transport witness',
        source_sha256={p: digest(p) for p in source_paths})
    if b % 2:
        certificate['odd_B_checks'] = odd_certificate(b, u)
    (ROOT / artifact).write_text(json.dumps(certificate, indent=2) + '\n')
    subprocess.run([sys.executable, str(ROOT / 'scripts/verify_round7_a2.py'), artifact],
                   cwd=ROOT, check=True)
    row.update(closed=True, full_rank_upper=5*t, full_rank_exact=5*t,
        gain_bound=0, certificate_key='EA2.7', certificate=artifact + '; ' + certificate['proof'],
        remaining_obligation=None, verdict=f'excluded; exact rank {5*t}')
    data.setdefault('round7_closure_history', []).append(dict(
        sequence=len(data.get('round7_closure_history', []))+1,
        class_id=row['class_id'], certificate=artifact, certificate_sha256=digest(artifact),
        classes_closed=sum(r['closed'] for r in rows.values())))
    data['certificate_keys']['EA2.7'] = 'round7_mixed_a2.tex and round7_a2_odd.tex; individual verified two-A certificate'
    render_ledger(data)
    with (ROOT / 'TODO.md').open('a') as stream:
        stream.write(f'\n- [x] Round 7: close `{row["class_id"]}` with exact rank {5*t}; '
                     f'certificate `{artifact}` verified independently.\n')
    closed = data['classes_closed']
    status = ('STATUS: NOT-KILLED best=32:20,40:25,48:30,56:35,64:40,88:55,128:80,512:320; '
              f'unresolved={data["unresolved_route_families"]}; classes_closed={closed}/175')
    (ROOT / 'final_message.md').write_text(status + '\n\n' +
        f'Round 7 has certified {closed-161} of the 14 two-A records, one at a time. '
        f'The current ledger is results/classes_round7.json and .csv. '
        'The round-6 input ledger is preserved.\n\n'
        'Arbitrary BW32/E8 neighbour bounds are not yet proved. No KILL is claimed.\n')
    print(status)


if __name__ == '__main__':
    main()
