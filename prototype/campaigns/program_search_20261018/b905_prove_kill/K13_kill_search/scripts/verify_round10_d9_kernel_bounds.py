"""Independent replay of the affine-sign central-kernel bound catalog."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import pack, kernel, lowbasis, rank

ROOT = Path(__file__).resolve().parents[1]


def bits(x,n):
    return [(x >> j) & 1 for j in range(n)]


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    path = ROOT/'results/round10_d9_kernel_bounds.json'
    data = json.loads(path.read_text())
    for name,digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    source = json.loads((ROOT/'results/round6_bw40_d9.json').read_text())
    b = sp.Matrix(source['neighbour_basis'])
    a = b*sp.Matrix(source['frame_basis']).inv()
    z = np.array((4*a).tolist(),dtype=np.int64)
    q = np.array(a.inv().tolist(),dtype=np.int64)
    gram = np.array((b*b.T/8).tolist(),dtype=np.int64)
    identity = np.eye(40,dtype=np.int64)
    code = data['affine_sign_basis']
    assert len(code) == rank(code) == 6
    frame = json.loads((ROOT/'results/round8_d9_frame.json').read_text())
    assert rank(code+frame['residue_code_basis']) == 6
    models = []
    for x in range(64):
        mask = 0
        for i in range(6):
            if x >> i & 1:
                mask ^= code[i]
        numerator = z.copy()
        for j in range(40):
            if mask >> j & 1:
                numerator[:,j] *= -1
        numerator = numerator@q
        assert np.all(numerator % 4 == 0)
        models.append(numerator//4)
    scalar_coordinates = next(x for x in range(64) if np.array_equal(models[x],-identity))
    counts = Counter()
    hist = Counter()
    spaces = set()
    effective_bounds = {}
    for rec in data['records']:
        basis = rec['affine_subspace_basis']
        dim = len(basis)
        assert rank(basis) == dim
        # A unique reduced high-pivot basis, checked without the producer's enumerator.
        pivots = [x.bit_length()-1 for x in basis]
        assert pivots == sorted(pivots)
        assert all(((row >> p) & 1) == (i==j) for i,row in enumerate(basis) for j,p in enumerate(pivots))
        key = tuple(basis)
        assert key not in spaces
        spaces.add(key)
        expected_masks = []
        for x in basis:
            mask = 0
            for j in range(6):
                if x >> j & 1:
                    mask ^= code[j]
            expected_masks.append(mask)
        assert expected_masks == rec['affine_sign_masks']
        eq = [pack(models[x][:,j]) ^ (1 << j) for x in basis for j in range(40)]
        fixed = kernel(eq,40)
        saved = rec['fixed_torus_basis']
        assert rank(saved) == len(saved) == len(fixed) == rank(saved+fixed)
        v = np.array([bits(x,40) for x in saved],dtype=np.int64)
        g = v@gram@v.T
        g_rank = rank([pack(row) for row in g])
        assert g_rank == rec['toral_polar_rank']
        radical = kernel([pack(row) for row in g],len(v))
        rr_saved = rec['toral_radical_basis']
        assert rank(rr_saved) == len(rr_saved) == len(radical) == rank(rr_saved+radical)
        rr = np.array([bits(x,len(v)) for x in rr_saved],dtype=np.int64).reshape(len(rr_saved),len(v))
        odd = bool(np.any(np.diag(rr@g@rr.T) % 4))
        upper = min(20,len(v)-g_rank//2-int(odd))
        witness = rec['witness']
        if witness['kind'] != 'toral_form':
            word = witness['image_word']
            assert rank(basis+[word]) == dim
            s = models[word]
            # Direct self-adjoint projection pairing, not the producer's
            # Gram of projected vectors.
            numerator = v@(identity+s)@gram@v.T
            assert np.all(numerator % 2 == 0)
            polar = numerator//2
            assert np.array_equal(polar,polar.T) and np.all(np.diag(polar) % 2 == 0)
            pr = rank([pack(row) for row in polar])
            rpr = rank([pack(row) for row in rr@polar@rr.T])
            assert pr == witness['polar_rank'] and rpr == witness['radical_polar_rank']
            if witness['kind'] == 'projected_polar':
                upper = min(upper,len(v)-pr//2)
            else:
                assert witness['kind'] == 'toral_radical_projected_polar'
                upper = min(upper,len(v)-(g_rank+rpr)//2)
        assert upper == rec['central_kernel_upper_bound']
        effective = rank(basis+[scalar_coordinates])-1
        assert upper == (20 if effective <= 2 else 18 if effective == 3 else 17)
        effective_bounds[effective] = upper
        counts[dim] += 1
        hist[(dim,upper)] += 1
    # Gaussian binomials establish exhaustion once every saved RREF space
    # has been checked distinct; no subspace producer is imported.
    gaussian = []
    for d in range(7):
        numerator = denominator = 1
        for i in range(d):
            numerator *= 2**(6-i)-1
            denominator *= 2**(d-i)-1
        assert numerator % denominator == 0
        gaussian.append(numerator//denominator)
    assert [counts[d] for d in range(7)] == gaussian == [1,63,651,1395,651,63,1]
    assert len(spaces) == data['affine_subspaces_enumerated'] == 2825
    assert Counter({(r['affine_dimension'],r['kernel_upper_bound']):r['count']
                    for r in data['counts_by_affine_dimension_and_kernel_bound']}) == hist
    # Check the dimension-40 hyperbolic certificate supporting the universal
    # toral Witt bound; the rank-20 splitting theorem itself is in the report.
    scope = json.loads((ROOT/'results/round9_d9_quadratic_scope.json').read_text())
    hyperbolic = [x for pair in scope['hyperbolic_pairs'] for x in pair]
    assert rank(hyperbolic) == 40
    v = np.array([bits(x,40) for x in hyperbolic],dtype=np.int64)
    h = v@gram@v.T
    assert np.all(np.diag(h) % 4 == 0)
    assert all(h[i,j] % 2 == int((i^j)==1) for i in range(40) for j in range(40))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != 'darwin':
        peak *= 1024
    assert peak < 3*1024**3
    out = dict(status='PASS_NECESSARY_CENTRAL_KERNEL_BOUNDS_ONLY',affine_subspaces_verified=2825,
               subspace_counts=gaussian,effective_affine_rank_kernel_bounds=effective_bounds,
               toral_witt_bound=20,proper_subimage_enumeration_complete=False,full_branch_closed=False,
               maximum_resident_set_bytes=peak,
               source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in [path,ROOT/'results/round9_d9_quadratic_scope.json']})
    (ROOT/'results/round10_d9_kernel_bounds_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],len(spaces),'subspaces','MiB',round(peak/2**20,1))


if __name__ == '__main__':
    main()
