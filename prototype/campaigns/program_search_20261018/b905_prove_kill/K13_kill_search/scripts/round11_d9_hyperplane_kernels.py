"""Fixed-torus dimensions for all hyperplanes of containing image (48,0).

If F=V^C has dimension two, a hyperplane-fixed vector v determines a map
delta_v:C -> F of tensor rank at most one.  The three possible nonzero
values in F therefore give three linear spaces in C*.  Computing their
intersection accounts for all 2^23-1 hyperplanes without enumerating them.
"""
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import bits, echelon, nullspace, pack, parity, span
from round10_d9_mixed import Engine, ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    name='results/round9_d9_full_images.json'
    source=json.loads((ROOT/name).read_text())
    rec=next(r for r in source['records'] if (r['class_index'],r['section_index'])==(48,0))
    e=Engine()
    matrices=[-e.identity]+[e.matrix(g) for g in rec['nonnegation_generators']]
    fixed=nullspace([pack(s[:,j])^(1<<j) for s in matrices for j in range(40)],40)
    assert len(matrices)==23 and len(fixed)==2
    records=[]
    for u in span(fixed)[1:]:
        perp=np.array([bits(x,40) for x in nullspace([u],40)],dtype=np.int64)
        domain=nullspace([pack(row) for s in matrices for row in (perp@(s-e.identity).T)],40)
        coordinate=(u&-u).bit_length()-1
        images=[pack(parity(pack((s-e.identity)[:,coordinate])&v) for s in matrices) for v in domain]
        dual=echelon(images)
        assert len(dual)==len(domain)-len(fixed)
        records.append(dict(fixed_vector=u,preimage_basis=domain,dual_basis=dual))
    intersections=[]
    for i in range(3):
        for j in range(i):
            common=nullspace(nullspace(records[i]['dual_basis'],23)+nullspace(records[j]['dual_basis'],23),23)
            intersections.append(dict(indices=[i,j],basis=common))
            assert not common
    counts={3:sum(2**len(r['dual_basis'])-1 for r in records)}
    counts[2]=2**23-1-counts[3]
    out=dict(status='ALL_RANK22_HYPERPLANES_HAVE_TORAL_KERNEL_AT_MOST_THREE',
             class_index=48,section_index=0,lattice_image_rank=23,fixed_torus_basis=fixed,
             rank_one_tensor_spaces=records,pair_intersections=intersections,
             hyperplane_counts_by_fixed_dimension={str(k):v for k,v in sorted(counts.items())},
             hyperplanes_covered=2**23-1,rank22_total_rank_upper=25,
             maximum_resident_set_bytes=peak_bytes(),
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                            for n in [name,'results/round6_bw40_d9.json']})
    (ROOT/'results/round11_d9_hyperplane_kernels.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],counts,flush=True)


if __name__=='__main__':main()
