"""Resolve the 112 archived images; save complete normalized lift kernels.

Root-functional exclusions use an exhaustive necessary overapproximation.
The E8 absorption cases retain the stated rank <= 24 input theorem.
"""
from pathlib import Path
from itertools import combinations
import argparse
import csv
import json
import os
import subprocess
import tempfile
import sympy as sp
from algebra import bits, pack, parity, rank, echelon, reduce, nullspace, affine_solve, span, quadratic_index
from lattices import Lattice, construction_a
from anomaly import exact_polynomial, change_basis

ROOT = Path(__file__).resolve().parents[1]


def components(code, n):
    rows = echelon(code)
    for i in reversed(range(len(rows))):
        for j in range(i):
            if rows[i] >> (rows[j].bit_length()-1) & 1:
                rows[i] ^= rows[j]
    blocks = [1 << i for i in range(n)]
    for row in rows:
        hit = [x for x in blocks if x & row]
        blocks = [x for x in blocks if not x & row] + [sum(hit)]
    assert sum(rank(c & block for c in code) for block in blocks) == len(code)
    return sorted(blocks)


def root_system(code, masks, n):
    one, equations = (1 << n)-1, []
    for i, x in enumerate(masks[1:]):
        for c in code:
            equations += [(c << (n*i), 0), (((one ^ x) & c) << (n*i), parity(c & x))]
        for j, y in enumerate(masks[1:i+1]):
            for c in code:
                equations.append((((y & c) << (n*i)) ^ ((x & c) << (n*j)), 0))
    sol = affine_solve(equations, n*(len(masks)-1))
    assert sol['consistent'] and sol['particular'] == 0
    return sol


def quotient_phases(L, masks):
    signs = [L.sign(x) for x in masks]
    sol = L.phase_system(signs[1:], certificate_data=True)
    assert sol['consistent']
    F = L.fixed_binary(signs)
    shifts = [pack(sp.Matrix(1, L.n, bits(f, L.n))*L.G) << (i*L.n)
              for i in range(len(masks)-1) for f in F]
    basis, quotient = echelon(shifts), []
    for v in sol['kernel']:
        x = reduce(v, basis)
        if x:
            quotient.append(x)
            basis = echelon(basis+[x])
    assert len(basis) == sol['dimension']
    return sol, F, quotient


def quadratic_hyperplane(poly, n):
    cubic = {x for x in poly if x.bit_count() == 3}
    eq = []
    for inds in combinations(range(n), 4):
        word = sum(1 << i for i in inds)
        eq.append(sum(1 << i for i in inds if (word ^ (1 << i)) in cubic))
    for linear in span(nullspace(eq, n))[1:]:
        basis = nullspace([linear], n)
        restriction = change_basis(poly, basis)
        assert all(x.bit_count() <= 2 for x in restriction)
        gram = [[2*int((1 << i) in restriction) if i == j else
                 int(((1 << i) | (1 << j)) in restriction)
                 for j in range(n-1)] for i in range(n-1)]
        qi = quadratic_index(gram)
        if not qi['radical_odd'] and qi['arf'] == 0:
            return {'linear': linear, 'basis': basis, 'polynomial': restriction,
                    'gram': gram, 'quadratic': qi, 'absorption_cost': 1+qi['witt_index']}
    raise ValueError('No hyperbolic hyperplane with zero quadratic radical')


def e8_models():
    code = [255, 170, 204, 240]
    L = construction_a('E8_H8', code, 8)
    result = {}
    for b in [3, 4]:
        masks = code[:b]
        sol, F, quotient = quotient_phases(L, masks)
        rec = {'lattice': L.serialize(), 'code': code, 'masks': masks,
               'phase_system': sol, 'toral_basis': F, 'quotient_basis': quotient, 'models': []}
        for q in span(quotient):
            value = sol['particular'] ^ q
            phases = [[0]*8] + [bits(value >> (8*i), 8) for i in range(b-1)]
            poly, checks = exact_polynomial(L, masks, phases, F)
            hyp = quadratic_hyperplane(poly, b+len(F))
            assert hyp['absorption_cost'] <= 5
            rec['models'].append({'representative': q, 'phases': phases, 'polynomial': poly,
                                  'checks': checks, 'hyperplane': hyp})
        result[str(b)] = rec
    return result


def e8_identification(code, masks, block):
    coordinates = [i for i in range(32) if block >> i & 1]
    local = lambda x: pack((x >> i) & 1 for i in coordinates)
    C = echelon(local(x) for x in code)
    B = echelon(local(x) for x in masks)
    basis = [255]
    for x in B+C:
        if rank(basis+[x]) > len(basis):
            basis.append(x)
    assert len(basis) == 4 and len(B) in [3, 4]
    labels = [sum(((basis[j+1] >> i) & 1) << j for j in range(3)) for i in range(8)]
    assert sorted(labels) == list(range(8))
    order = sorted(range(8), key=lambda i: labels[i])
    permute = lambda x: pack((x >> i) & 1 for i in order)
    standard = [255, 170, 204, 240]
    assert set(span([permute(x) for x in C])) == set(span(standard))
    assert set(span([permute(x) for x in B])) == set(span(standard[:len(B)]))
    return {'block': block, 'coordinate_order': [coordinates[i] for i in order], 'image_rank': len(B)}


def write_index(records):
    methods = {'componentwise universal root phases': 'C', 'E8 hyperbolic hyperplanes and absorption': 'E',
               'exhaustive root-phase functional rank': 'X'}
    with (ROOT/'results/resolved_c32_index.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['original_record_zero_based', 'code_index_one_based', 'image_rank', 'full_phase_variables',
                         'full_phase_rank', 'full_phase_dimension', 'method', 'r_upper', 'status', 'certificate'])
        for rec in records:
            sol = rec['full_phase_system']
            writer.writerow([rec['record'], rec['code_index'], rec['b'], sol['variable_count'], sol['rank'],
                             sol['dimension'], methods[rec['method']], rec['r_upper'], rec['status'],
                             'resolved_c32.json record '+str(rec['record'])])
    lines = [r'\begin{longtable}{rrrrll}', r'\toprule Trial&Code&$b$&$r$ bound&Method&Outcome\\\midrule',
             r'\endfirsthead', r'\toprule Trial&Code&$b$&$r$ bound&Method&Outcome\\\midrule', r'\endhead']
    for rec in records:
        lines.append(f"{rec['record']}&{rec['code_index']}&{rec['b']}&{rec['r_upper']}&{methods[rec['method']]}&excluded"+r'\\')
    lines += [r'\bottomrule', r'\end{longtable}',
              r'Here C denotes componentwise compression, E denotes complete $E_8$ phase models and absorption, and X denotes exhaustive root-phase ranks.']
    (ROOT/'results/resolved_c32_table.tex').write_text('\n'.join(lines)+'\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse-scans', action='store_true')
    args = parser.parse_args()
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    search = json.loads((ROOT/'results/code_search.json').read_text())
    old = json.loads((ROOT/'results/root_phase_search.json').read_text())
    lattices = json.loads((ROOT/'results/code_lattices.json').read_text())
    targets = [x for x in old['records'] if not x['excluded']]
    assert len(targets) == 112
    local = e8_models()
    (ROOT/'results/e8_absorption.json').write_text(json.dumps(local, indent=2)+'\n')
    scans = {}
    if args.reuse_scans:
        scans = {x['record']: x for x in json.loads((ROOT/'results/root_scan_progress.json').read_text())}
    exe = Path(tempfile.gettempdir())/'k13-root-rank-scan'
    subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT/'scripts/root_rank_scan.cpp'), '-o', str(exe)], check=True)
    output = {'original_unresolved': 112, 'records': [], 'dependencies': [
        'K11 root-phase functional bound', 'K11 hyperbolic anomaly absorption',
        'Supplied anomaly-free lattice rank bound through charge 24 (only 22 E8 absorption cases)']}
    cache = {}
    for oldrec in targets:
        index = oldrec['record']
        rec = search['records'][index]
        model = lattices[rec['model']]
        if rec['model'] not in cache:
            cache[rec['model']] = Lattice(model['name'], sp.Matrix(model['B']), sp.Rational(model['scale']))
        L = cache[rec['model']]
        masks, code = rec['masks'], model['code']
        complete = L.phase_system([L.sign(x) for x in masks[1:]], certificate_data=True)
        assert complete['rank'] == rec['phase_system']['rank'] and complete['consistent']
        root = root_system(code, masks, 32)
        blocks = components(code, 32)
        cert = {'record': index, 'model': rec['model'], 'code_index': model['code_index_one_based'],
                'masks': masks, 'b': rec['b'], 'fixed_dimension': rec['fixed_dimension'],
                'full_phase_system': complete, 'root_phase_system': root, 'code_components': blocks}
        # Universal componentwise root phases, including all lambda choices.
        family = [block << (i*32) for block in blocks for i in range(rec['b']-1)]
        family += [sum((x & block) << (i*32) for i, x in enumerate(masks[1:])) for block in blocks]
        eb = echelon(family)
        if all(reduce(x, eb) == 0 for x in root['kernel']) and rec['fixed_dimension']+len(blocks) <= 20:
            cert.update({'method': 'componentwise universal root phases', 'family_basis': eb,
                         'z_lower': rec['b']-len(blocks),
                         'r_upper': rec['fixed_dimension']+len(blocks)})
        elif any(block.bit_count() == 8 for block in blocks):
            factors = [e8_identification(code, masks, x) for x in blocks if x.bit_count() == 8]
            residual = 32-8*len(factors)
            assert residual in [0, 16, 24]
            cert.update({'method': 'E8 hyperbolic hyperplanes and absorption', 'e8_factors': factors,
                         'residual_charge': residual, 'residual_rank_bound': 5*residual//8,
                         'r_upper': 5*len(factors)+5*residual//8})
        else:
            threshold = rec['b']+rec['fixed_dimension']-20
            data = f'{rec["b"]} {root["dimension"]} {threshold}\n'
            data += ' '.join(map(str, masks[1:]))+'\n'
            data += '\n'.join(' '.join(str((e >> (32*i)) & ((1 << 32)-1))
                                      for i in range(rec['b']-1)) for e in root['kernel'])+'\n'
            if index in scans:
                assert scans[index]['kernel'] == root['kernel']
                scan = scans[index]['output']
            else:
                scan = subprocess.run([str(exe)], input=data, text=True, capture_output=True, check=True).stdout
            fields = scan.splitlines()[0].split()
            assert fields[0] == 'PASS' and int(fields[3]) == 2**root['dimension']
            cert.update({'method': 'exhaustive root-phase functional rank', 'scan_output': scan,
                         'z_lower': int(fields[1]),
                         'r_upper': rec['b']+rec['fixed_dimension']-int(fields[1])})
        assert cert['r_upper'] <= 20
        cert['status'] = 'excluded'
        output['records'].append(cert)
        output.update({'excluded': len(output['records']), 'killed': 0, 'unresolved': 112-len(output['records'])})
        (ROOT/'results/resolved_c32.json').write_text(json.dumps(output, indent=2)+'\n')
        print(index, cert['method'], 'r <=', cert['r_upper'], 'remaining', output['unresolved'], flush=True)
    assert output['unresolved'] == 0
    write_index(output['records'])


if __name__ == '__main__':
    main()
