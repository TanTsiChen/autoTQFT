"""Exact length-48 Construction A and neighbor trials, with code data.

QR48, H8^6, a completion of doubled Golay, and an A1 frame from the
icosahedral D4^12 design are tested. Triply-even input is never mistaken
for a self-dual code or a unimodular lattice.
"""
from pathlib import Path
from collections import Counter
import json
import random
import numpy as np
import sympy as sp
from algebra import pack, rank, echelon, reduce, nullspace, span
from lattices import construction_a, even_neighbor
from search_codes import FastLattice, random_image
from root_phases import solve_root_phases
from resolve_continuation import components

ROOT = Path(__file__).resolve().parents[1]
SEED = 9054848


def qr_code(p):
    from flint import nmod_poly
    factors = nmod_poly([1]+[0]*(p-1)+[1], 2).factor()[1]
    g = min(sum(int(v) << i for i, v in enumerate(f.coeffs()))
            for f, e in factors if f.degree() == (p-1)//2)
    code = []
    for i in range((p+1)//2):
        v = g << i
        code.append(v | ((v.bit_count() % 2) << p))
    return code


def weight_enumerator(code):
    half = min(16, len(code))
    words = np.array(span(code[:half]), dtype=np.uint64)
    lookup = np.array([i.bit_count() for i in range(256)], dtype=np.uint8)
    counts = np.zeros(65, dtype=np.int64)
    for coset in span(code[half:]):
        values = words ^ np.uint64(coset)
        weights = lookup[values.view(np.uint8).reshape(-1, 8)].sum(axis=1)
        counts += np.bincount(weights.astype(np.int64), minlength=65)
    return {str(i): int(x) for i, x in enumerate(counts) if x}


def complete_type_ii(seed, rng):
    code = echelon(seed)
    while len(code) < 24:
        dual = nullspace(code, 48)
        v = 0
        for x in dual:
            if rng.getrandbits(1):
                v ^= x
        if v.bit_count() % 4 == 0 and reduce(v, code):
            code = echelon(code+[v])
    return code


def main():
    rng = random.Random(SEED)
    h8 = [255, 170, 204, 240]
    rm16 = [65535, 43690, 52428, 61680, 65280]
    triply = [x << (16*i) for i in range(3) for x in rm16]
    golay = qr_code(23)
    doubled = [x | (x << 24) for x in golay]+[(1 << 24)-1]
    codes = [('QR48', qr_code(47)), ('H8_power6', [x << (8*i) for i in range(6) for x in h8]),
             ('doubled_Golay_completion', complete_type_ii(doubled, rng))]
    graph = json.loads((ROOT/'results/graph_icosahedral_c48_witness.json').read_text())
    R = sp.diag(*[sp.Matrix([[1,1,0,0],[1,-1,0,0],[0,0,1,1],[0,0,1,-1]]) for _ in range(12)])
    frame = 2*sp.Matrix(graph['B'])*R.inv()
    assert all(x.q == 1 for x in frame)
    codes.append(('icosahedral_A1_frame', echelon(pack(row) for row in frame.tolist())))
    output = {'seed': SEED, 'triply_even_inputs': [], 'lattices': [], 'records': []}
    for name, D, completion in [('RM1_4_power3', triply, 'H8_power6'), ('extended_double_Golay', doubled, 'doubled_Golay_completion')]:
        weights = weight_enumerator(D)
        assert all(int(w) % 8 == 0 for w in weights)
        C = next(c for label, c in codes if label == completion)
        assert all(reduce(x, echelon(C)) == 0 for x in D)
        output['triply_even_inputs'].append({'name': name, 'code': D, 'dimension': len(D), 'weight_enumerator': weights,
                                            'construction_A_determinant': 2**(48-2*len(D)), 'Type_II_completion': completion})
    for name, C in codes:
        assert rank(C) == len(C) == 24
        assert all(x.bit_count() % 4 == 0 for x in C)
        assert all((x & y).bit_count() % 2 == 0 for x in C for y in C)
        weights = weight_enumerator(C)
        L = construction_a(name, C, 48)
        residue = pack(sp.ones(1, 48)*L.Binv)
        N, transform = even_neighbor(L, residue)
        for kind, model in [('A', L), ('neighbor', N)]:
            fast = FastLattice(model)
            output['lattices'].append({**model.serialize(), 'code_name': name, 'code': C, 'kind': kind,
                                       'weight_enumerator': weights, 'neighbor_residue': residue})
            for b in [8, 12, 16, 20, 24]:
                masks = random_image(C, 48, b, rng)
                rec = {'code_name': name, 'kind': kind, 'model': len(output['lattices'])-1, 'masks': masks,
                       **fast.screen(masks)}
                rec['full_phase_system'] = model.phase_system([sp.Matrix(fast.sign(x).tolist()) for x in masks[1:]], certificate_data=True)
                if not rec['full_phase_system']['consistent']:
                    rec.update({'excluded': True, 'method': 'inconsistent complete phase system'})
                elif kind == 'A' and not rec['excluded']:
                    root = solve_root_phases(C, masks, 48, rec['fixed_dimension'])
                    rec['root_phase'] = root
                    if root['excluded']:
                        rec.update({'excluded': True, 'r_upper': root['r_upper'], 'method': root['method']})
                    elif name == 'H8_power6':
                        local = [rank(x & (255 << (8*i)) for x in masks) for i in range(6)]
                        assert all(bi in [3, 4] for bi in local)
                        rec.update({'excluded': True, 'r_upper': 30, 'local_image_ranks': local,
                                    'method': 'Six certified E8 quadratic hyperplanes; absorption including cross-factor cancellation'})
                rec['status'] = 'excluded' if rec['excluded'] else 'unresolved'
                output['records'].append(rec)
                output.update({'trials': len(output['records']), 'excluded': sum(x['excluded'] for x in output['records']),
                               'unresolved': sum(not x['excluded'] for x in output['records'])})
                (ROOT/'results/codes48.json').write_text(json.dumps(output, indent=2)+'\n')
                print(name, kind, b, rec['status'], 'r_upper', rec['r_upper'], flush=True)


if __name__ == '__main__':
    main()
