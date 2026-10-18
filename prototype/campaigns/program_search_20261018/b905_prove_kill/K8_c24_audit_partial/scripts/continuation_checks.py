"""Finish method checks, three lattice spot checks, and dependency accounting.

Never imports or runs the audited workers' code. Never reruns the completed
A1, D4, No. 5/16/25, or A7-neighbor calculations. Existing K8 certificates
and scripts are checked against their recorded provenance, then preserved.
Finite checks corroborate the arbitrary-rank proofs in K8_AUDIT.tex.
"""
from common import ROOT, OUT, basis, span, parity, save
from itertools import combinations, product
from fractions import Fraction
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
import sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cocycle_checks():
    r = 3
    supports = [s for k in (1, 2, 3) for s in combinations(range(r), k)]

    def exponent(s, a, b, c):
        i, j, k = (s * 3)[:3] if len(s) == 1 else (s[0], s[-1], s[-1])
        if len(s) == 3:
            i, j, k = s
        return ((a >> i) & (b >> j) & (c >> k)) & 1

    evaluations = []
    equations = 0
    for s in supports:
        f = lambda a, b, c: exponent(s, a, b, c)
        assert all(f(0, b, c) == f(b, 0, c) == f(b, c, 0) == 0
                   for b, c in product(range(8), repeat=2))
        for a, b, c, d in product(range(8), repeat=4):
            assert (f(b, c, d) ^ f(a ^ b, c, d) ^ f(a, b ^ c, d)
                    ^ f(a, b, c ^ d) ^ f(a, b, c)) == 0
            equations += 1
        mask = sum(1 << i for i in s)
        ev = sum(f(x, x, x) << x for x in range(8))
        assert ev == sum(int(x & mask == mask) << x for x in range(8))
        evaluations.append(ev)
    assert len(basis(evaluations)) == 7
    # Mobius inversion, checked on every cohomology class in rank three.
    for coeff in range(128):
        values = [0] * 8
        for j, ev in enumerate(evaluations):
            if coeff >> j & 1:
                values = [v ^ ((ev >> x) & 1) for x, v in enumerate(values)]
        for j, s in enumerate(supports):
            mask = sum(1 << i for i in s)
            recovered = sum(values[x] for x in range(8) if x & mask == x) % 2
            assert recovered == ((coeff >> j) & 1)
    return {'normalized_cocycle_generators': 7, 'cocycle_equations': equations,
            'all_rank_three_classes': 128, 'cyclic_restriction_rank': 7,
            'general_proof': 'Square-free monomials and Mobius inversion, in the report.'}


def transport_checks():
    rows = []
    for r in range(1, 6):
        mask = (1 << r) - 1
        q2 = lambda x: parity((x & mask) & (x >> r))  # 2q in F2
        bilinear = lambda x, y: q2(x ^ y) ^ q2(x) ^ q2(y)
        sectors = 0
        for z in range(1, 1 << r):
            ub = []
            for i in range(r):
                v = 1 << i
                if len(basis([z] + ub + [v])) > len(ub) + 1:
                    ub.append(v)
            assert len(ub) == r - 1
            chi = next(c for c in range(1 << r)
                       if parity(c & z) and not any(parity(c & u) for u in ub))
            ann = basis(c for c in range(1 << r) if not parity(c & z))
            lb = [z] + [c << r for c in ann]
            mb = ub + [chi << r]
            L, M = span(lb), span(mb)
            assert len(basis(lb + mb)) == 2 * r
            assert len(L) == len(M) == 1 << r
            assert not any(q2(x) for x in L + M)
            chars = [sum(bilinear(m, ell) << i for i, ell in enumerate(lb)) for m in M]
            assert len(set(chars)) == 1 << r  # full faithful dual action
            for m in M:
                for ell in L:
                    assert q2(m ^ ell) == bilinear(m, ell)
            sectors += len(M)
        rows.append({'rank': r, 'nonzero_central_choices': (1 << r) - 1,
                     'twisted_sectors_checked': sectors, 'transported_rank': r})
    # Same outer isometry, different actual involution anomalies on E8^3.
    outer = [{'shift': '0', 'rho': Fraction(1, 2)},
             {'shift': 'root/2 in the fixed E8 factor', 'rho': Fraction(3, 4)}]
    for row in outer:
        row['anomaly'] = int(4 * row['rho']) % 2
        row['rho'] = str(row['rho'])
    assert [row['anomaly'] for row in outer] == [0, 1]
    return {'metric_group_checks': rows, 'outer_shift_example': outer,
            'general_proof': 'Complementary isotropic subspaces L,Lprime and all coset weights.'}


def d12_check():
    # Derive every real dimension-24 cover bound; no copied list of answers.
    covers = []
    for kind in ('R', 'H', 'C'):
        for s in range(0 if kind != 'H' else 1, 6):
            degree = 2 ** (s + (kind != 'R'))
            if 24 % degree:
                continue
            rank = 2 * s + 24 // degree - (kind != 'C')
            if kind == 'R' and s == 0:
                rank -= 1  # determinant-one even signs modulo common scalar
            replaceable = (kind == 'R' and s <= 1) or (kind == 'C' and s == 0)
            covers.append({'type': kind, 's': s, 'real_irreducible_dimension': degree,
                           'projective_rank': rank, 'replaceable': replaceable})
    assert len(covers) == 9
    exceptional = max(c['projective_rank'] for c in covers if not c['replaceable'])
    assert exceptional == 9
    assert max(c['projective_rank'] for c in covers if not (c['type'] == 'R' and c['s'] == 0)) == 13
    # Check all diagram/factor permutations of the full Klein-four glue.
    C = {(0, 0), (1, 2), (2, 1), (3, 3)}
    diagrams = [(0, 1, 2, 3), (0, 1, 3, 2)]
    stabilizers = []
    for swap, d1, d2 in product(range(2), range(2), range(2)):
        transformed = {(diagrams[d1][a], diagrams[d2][b]) for a, b in C}
        if swap:
            transformed = {(b, a) for a, b in transformed}
        if transformed == C:
            stabilizers.append((swap, d1, d2))
    assert stabilizers == [(0, 0, 0), (1, 0, 0)]
    gens = [(1 << 16) - 1]
    gens += [sum(((x >> i) & 1) << x for x in range(16)) for i in range(4)]
    gens += [255 << 16]
    code = span(gens)
    assert len(set(code)) == 64 and (1 << 24) - 1 in code
    assert all(x.bit_count() % 8 == 0 for x in code)
    return {'covers': covers, 'exceptional_projective_bound': exceptional,
            'full_glue_stabilizers': stabilizers, 'saturation_code_dimension': 6,
            'code_weight_counts': dict(Counter(x.bit_count() for x in code)),
            'bound_with_saturated_kernel': exceptional + 6,
            'dependencies': ['Triply-even length-24 dimension bound six',
                             'Central derivative forces an exceptional kernel below rank seven']}


def a17_check():
    # Independent of the original Hermite-normal-form construction: A17 has
    # odd index three in L, so inclusion induces an isometry modulo 2.
    n = 17
    polar = [sum(1 << j for j in (i - 1, i + 1) if 0 <= j < n) for i in range(n)]
    rad = sum(1 << i for i in range(0, n, 2))
    q = lambda x: (x.bit_count() + (x & (x >> 1)).bit_count()) % 2
    assert len(basis(polar)) == 16
    assert not any(parity(rad & row) for row in polar) and q(rad) == 1
    # Cartan determinant recurrence det(A_n)=2det(A_{n-1})-det(A_{n-2}).
    a, b = 1, 2
    for _ in range(2, 18):
        a, b = b, 2 * b - a
    determinant = Fraction(b, 3 ** 2)
    assert determinant == 2
    # The added weight omega_6 has norm 6*12/18=4, hence L is even.
    assert Fraction(6 * 12, 18) == 4
    s = [s for s in range(1, 6) if 18 % (2 ** s) == 0]
    assert s == [1]
    projective = 2 + 18 // 2 - 1
    assert projective == 10
    saved = json.loads((OUT / 'lattice_spotchecks.json').read_text())['A17E7']['torus']
    assert (saved['determinant'], saved['polar_rank'], saved['singular_index']) == (2, 16, 8)
    return {'construction': 'Odd-index inclusion A17 into A17+Z omega6',
            'determinant': int(determinant), 'polar_rank': 16,
            'quadratic_radical_value': 1, 'singular_index': 8,
            'nonzero_unitary_pairing_rank': 2, 'projective_bound': projective,
            'bound_with_E7_kernel_and_component': projective + 4 + 1,
            'dependency': 'Audited E8 anomaly models imply simply connected E7 kernel bound four'}


def d8_check():
    # Validate saved, independently built K8 quadratic tables directly,
    # without importing the signed-matrix producer or any worker's code.
    saved = json.loads((OUT / 'd8_dependency.json').read_text())
    checked = []
    for row in saved['local_models']:
        q = row['q']
        n = row['rank']
        assert len(q) == 1 << n and q[0] == 0
        forms = []
        for char in (1, 2, 3):
            f = [parity(v & char) for v in q]
            polar = [sum((f[(1 << i) ^ (1 << j)] ^ f[1 << i] ^ f[1 << j]) << j
                         for j in range(n)) for i in range(n)]
            rank = len(basis(polar))
            gauss = sum(1 - 2 * v for v in f)
            defective = any(f[x] for x in range(1 << n)
                            if not any(parity(x & p) for p in polar))
            index = n - rank // 2 - int(defective or gauss < 0)
            replaceable = rank == 0 or (rank == 2 and not defective and gauss > 0)
            forms.append((index, replaceable))
        assert max(forms[0][0], forms[2][0]) <= 8
        assert not any(v & 2 for v in q) or forms[0][1] or forms[2][1]
        assert (row['kind'], row['s']) == ('R', 0) or n <= 9
        checked.append({'type': row['kind'], 's': row['s'], 'rank': n,
                        'scalar_singular_indices': [x[0] for x in forms]})
    assert len(checked) == 12
    expected = {((8, 240), (8, 240), (8, 240)), ((8, 240), (16, 480))}
    for neighbor in saved['central_neighbors']:
        assert tuple(sorted(map(tuple, neighbor['components']))) in expected
    assert len(saved['central_neighbors']) == 4
    bounds = [2 + min(15 - s, 11 + s) for s in range(8)]
    assert max(bounds) == 15
    return {'local_table_checks': checked, 'central_neighbor_certificates': 4,
            'outer_bounds': bounds, 'full_bound': 15,
            'scope': 'Saved independent matrix/root certificates revalidated; producer not rerun',
            'dependencies': ['E8^3', 'D16E8', 'Triply-even length-48 classification']}


def dependencies():
    k6 = json.loads((ROOT / 'inputs/K6_results/verdicts.json').read_text())
    inherited = set(k6['inherited_exclusions'])
    new = set(k6['excluded_numbers'])
    assert len(inherited) == len(new) == 23 and not inherited & new
    # BLS Table 1, genus A. Preserve its numbering, not guessed root ordering.
    lattices = {1: 'Leech', 15: 'A1^24', 24: 'A2^12', 30: 'A3^8', 37: 'A4^6',
                42: 'D4^6', 43: 'A5^4D4', 46: 'A6^4', 49: 'A7^2D5^2',
                51: 'A8^3', 54: 'D6^4', 55: 'A9^2D6', 58: 'E6^4',
                59: 'A11D7E6', 60: 'A12^2', 61: 'D8^3', 63: 'A15D9',
                64: 'D10E7^2', 65: 'A17E7', 66: 'D12^2', 67: 'A24',
                68: 'E8^3', 69: 'D16E8', 70: 'D24'}
    assert set(lattices) | inherited | new == set(range(1, 71))
    assert not set(lattices) & (inherited | new)
    graph = {
        'Leech': ['Conway_fixed_space_bound'], 'D16E8': ['E8_models', 'Triply_even_codes'],
        'D12^2': ['Triply_even_codes'], 'A17E7': ['E8_models'],
        'A15D9': ['Projective_classification', 'Triply_even_codes'],
        'D8^3': ['D16E8', 'E8^3', 'Triply_even_codes'],
        'D4^6': ['D8^3', 'Triply_even_codes'],
        'D6^4': ['D12^2', 'D6_global_profile_covering'],
        'A3^8': ['D6^4', 'Triply_even_codes'],
        'A1_nontrivial_images': ['D4^6'],
        'A1^24': ['A1_nontrivial_images', 'A3^8', 'A2^12', 'Leech'],
        'D10E7^2': ['E8_models', 'Yu_E7_square_zero', 'Triply_even_codes'],
        'A7^2D5^2': ['D10E7^2'],
        'No5': ['Constructed_moonshine_bound', 'Leech_orbifold_identification'],
        'No25': ['No5', 'No6', 'No7', 'No8', 'No9', 'No10', 'No11'],
    }
    order, active, done = [], set(), set()

    def visit(node):
        assert node not in active, ('dependency cycle', node)
        if node in done:
            return
        active.add(node)
        for dep in graph.get(node, []):
            visit(dep)
        active.remove(node)
        done.add(node)
        order.append(node)

    for node in graph:
        visit(node)
    d6 = json.loads((ROOT / 'inputs/K5_results/D6_4_round3_pencils.json').read_text())
    inner = next(row for row in d6['subgroups'] if row['rank'] == 0)['alternatives']
    assert len(inner) == 5
    assert all(not row['uses_previously_verified_nonzero_center_branches'] for row in inner[:-1])
    assert inner[-1]['central_rank'] == 0 and inner[-1]['uses_previously_verified_nonzero_center_branches']
    assert all(row['total_rank_bound'] <= 15 for row in inner)
    a3 = OUT / 'a3_dependency.json'
    assert not (ROOT / 'inputs/K5_results/A3_8_round3_pencils.json').exists()
    assert json.loads(a3.read_text())['actual_images'] == 161
    return {'nonzero_V1_cases': 70, 'known_cases_including_constructed_moonshine': 71,
            'inherited_nonlattice_numbers': sorted(inherited), 'K6_numbers': sorted(new),
            'lattice_numbers': lattices, 'bound_dependency_edges': graph,
            'topological_order': order, 'dependency_cycles': False,
            'D6_nonzero_central_branches_precede_zero_branch': True,
            'missing_A3_artifact_repaired_by': 'results/a3_dependency.json',
            'remaining_computational_dependency': 'D6 global profile restriction/covering and maximization, not rerun',
            'universal_scope': 'Requires FLM uniqueness or a separate bound for all further V1=0 VOAs',
            'note': 'Coverage and DAG checks audit the documented claims; they are not proofs of the input theorems.'}


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    original = json.loads((OUT / 'run.json').read_text())
    for group in ('input_sha256', 'script_sha256'):
        for name, sha in original[group].items():
            assert digest(ROOT / name) == sha, ('original evidence changed', name)
    for row in json.loads((OUT / 'sources/manifest.json').read_text()):
        assert digest(OUT / 'sources' / (row['label'] + '.pdf')) == row['sha256']
    excluded = {'method_transport_checks.json', 'additional_spotchecks.json',
                'dependency_review.json', 'continuation_run.json'}
    retained = {str(p.relative_to(ROOT)): digest(p) for p in sorted(OUT.glob('*.json'))
                if p.name not in excluded | {'document_validation.json'}}
    save('method_transport_checks.json', {'cohomology': cocycle_checks(), 'transport': transport_checks()})
    save('additional_spotchecks.json', {'D12^2': d12_check(), 'A17E7': a17_check(), 'D8^3': d8_check()})
    save('dependency_review.json', dependencies())
    assert all(digest(ROOT / p) == sha for p, sha in retained.items())
    save('continuation_run.json', {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
         'environment': os.environ['CONDA_DEFAULT_ENV'], 'python': sys.version,
         'original_input_and_script_hashes_match': True, 'primary_pdf_hashes_match': True,
         'retained_result_sha256': retained, 'retained_results_unchanged': True,
         'script_sha256': digest(ROOT / 'scripts/continuation_checks.py'),
         'new_results': {name: digest(OUT / name) for name in sorted(excluded - {'continuation_run.json'})},
         'completed_priority_recomputations_rerun': False, 'all_continuation_checks_passed': True})
    print('PASS: explicit cocycles, all rank-1..5 central transports, three lattice spot checks, dependency DAG.')
    print('PASS: all original inputs, scripts, primary PDFs, and saved JSON results preserved.')


if __name__ == '__main__':
    main()
