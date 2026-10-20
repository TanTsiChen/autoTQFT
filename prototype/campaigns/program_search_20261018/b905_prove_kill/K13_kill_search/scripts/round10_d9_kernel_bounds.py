"""Certified central-kernel bounds for all 2,825 affine-sign subspaces.

This is a necessary-condition catalog, not an enumeration of every proper
lattice image.  An arbitrary image B is subject to the row for B intersect
the six-dimensional residue sign code.  The stronger rank-20 toral-kernel
reduction is proved in round10_d9.tex, without phase normalization.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import bits, echelon, nullspace, pack, rank, span
from round10_d9_mixed import Engine, ROOT, peak_bytes


def subspaces(n):
    for dimension in range(n+1):
        for pivots in combinations(range(n),dimension):
            free = [(i,j) for i,p in enumerate(pivots) for j in range(p) if j not in pivots]
            for choice in range(1 << len(free)):
                rows = [1 << p for p in pivots]
                for k,(i,j) in enumerate(free):
                    if choice >> k & 1:
                        rows[i] |= 1 << j
                yield rows


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    frame_path = ROOT/'results/round8_d9_frame.json'
    frame = json.loads(frame_path.read_text())
    code = echelon(frame['residue_code_basis'])
    assert len(code) == 6
    e = Engine()
    masks = span(code)
    matrices = [e.matrix(dict(sign_mask=mask,permutation=list(range(40)))) for mask in masks]
    records = []
    counts = Counter()
    for basis in subspaces(6):
        fixed = nullspace([pack(matrices[x][:,j]) ^ (1 << j) for x in basis for j in range(40)],40)
        v = np.array([bits(x,40) for x in fixed],dtype=np.int64)
        gram = v @ e.gram @ v.T
        grank = rank([pack(row) for row in gram])
        radical = nullspace([pack(row) for row in gram],len(v))
        rr = np.array([bits(x,len(v)) for x in radical],dtype=np.int64).reshape(len(radical),len(v))
        radical_gram = rr @ gram @ rr.T
        odd = bool(np.any(np.diag(radical_gram) % 4))
        best = min(20,len(v)-grank//2-int(odd))
        witness = dict(kind='toral_form',image_word=0,polar_rank=grank,radical_odd=odd)
        for word in span(basis)[1:]:
            s = matrices[word]
            numerator = v @ (e.identity+s)
            assert np.all(numerator % 2 == 0)
            projected = numerator//2
            polar = projected @ e.gram @ projected.T
            assert np.all(np.diag(polar) % 2 == 0)
            pr = rank([pack(row) for row in polar])
            rpr = rank([pack(row) for row in rr @ polar @ rr.T])
            choices = [('projected_polar',len(v)-pr//2),
                       ('toral_radical_projected_polar',len(v)-(grank+rpr)//2)]
            for kind,bound in choices:
                if bound < best:
                    best = bound
                    witness = dict(kind=kind,image_word=word,polar_rank=pr,radical_polar_rank=rpr)
        record = dict(affine_subspace_basis=basis,affine_sign_masks=[masks[x] for x in basis],
                      affine_subspace_dimension=len(basis),fixed_torus_basis=fixed,
                      fixed_torus_dimension=len(fixed),toral_polar_rank=grank,
                      toral_radical_basis=radical,central_kernel_upper_bound=best,witness=witness)
        records.append(record)
        counts[(len(basis),best)] += 1
    assert len(records) == 2825
    out = dict(status='PASS_NECESSARY_CENTRAL_KERNEL_BOUNDS_ONLY',full_branch_closed=False,
               proper_subimage_enumeration_complete=False,affine_subspaces_enumerated=len(records),
               affine_sign_basis=code,records=records,
               counts_by_affine_dimension_and_kernel_bound=[dict(affine_dimension=a,kernel_upper_bound=k,count=n)
                                                           for (a,k),n in sorted(counts.items())],
               rank26_necessary_conditions=dict(toral_kernel_rank_at_most=19,lattice_image_rank_at_least=7),
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in [frame_path,ROOT/'results/round6_bw40_d9.json']})
    (ROOT/'results/round10_d9_kernel_bounds.json').write_text(json.dumps(out,indent=2)+'\n')
    assert peak_bytes() < 3*1024**3
    print(json.dumps(out['counts_by_affine_dimension_and_kernel_bound'],indent=2))
    print(out['status'],'MiB',round(peak_bytes()/2**20,1),flush=True)


if __name__ == '__main__':
    main()
