"""Conway Sylow reduction: M24-conjugacy cover and sign-module H^1.

Enumerates S-conjugacy classes (S a Sylow of M24), so no M24 fusion claim.
For B elementary, all graphs in D:B are covered by H^1(B,D). Adding any
subspace U<=D^B gives every elementary A above B, possibly repeatedly.
"""
import sys,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
import numpy as np
from mmgroup import mat24, Xsp2_Co1
from gf2 import basis,reduce,span,combine,nullspace,fixed_space

def cocycles(mats,n=11):
    b=len(mats);eq=[]
    delta=[[int(x)^(1<<i) for i,x in enumerate(m)] for m in mats]
    for i in range(b):
        for k in range(n):
            eq.append(sum(((delta[i][j]>>k)&1)<<(n*i+j) for j in range(n)))
    for i in range(b):
        for j in range(i):
            for k in range(n):
                eq.append(sum(((delta[j][l]>>k)&1)<<(n*i+l) for l in range(n)) ^
                          sum(((delta[i][l]>>k)&1)<<(n*j+l) for l in range(n)))
    Z=nullspace(eq,n*b)
    cob=basis([sum(delta[i][j]<<(n*i) for i in range(b)) for j in range(n)])
    known=cob; H=[]
    for z in Z:
        if reduce(z,known):
            H.append(z);known=basis(list(known)+[z])
    assert len(H)+len(cob)==len(Z)
    return dict(Z1_dimension=len(Z),B1_dimension=len(cob),H1_dimension=len(H),H1_basis=H,
                sign_fixed_basis=fixed_space(mats,n))

def main():
    sy=json.loads((ROOT/'results/mathieu_sylow.json').read_text())
    ea=json.loads((ROOT/'results/mathieu_elementary.json').read_text())['subgroups']
    table=np.array(sy['multiplication'],dtype=np.uint16)
    perms=sy['permutations']
    # Recover a small generating set for S from its exact table.
    generated={0}; sg=[]
    for g in range(1,1024):
        if g in generated: continue
        sg.append(g);changed=True
        while changed:
            old=generated.copy()
            generated.update(int(table[a,h]) for a in old for h in sg)
            changed=(generated!=old)
        if len(generated)==1024:break
    inv=[int(np.flatnonzero(table[i]==0)[0]) for i in range(1024)]
    conjugates=[[int(table[table[inv[g],i],g]) for i in range(1024)] for g in sg]
    subkeys={};keys=[]
    for k,e in enumerate(ea):
        els=[0]
        for g in e['generator_indices']:els += [int(table[x,g]) for x in els]
        key=tuple(sorted(els));keys.append(key);subkeys[key]=k
    assert len(subkeys)==7507
    seen=set();reps=[]
    for k,key in enumerate(keys):
        if k in seen:continue
        orbit={k};queue=[k]
        while queue:
            t=queue.pop()
            for conj in conjugates:
                u=subkeys[tuple(sorted(conj[x] for x in keys[t]))]
                if u not in orbit:orbit.add(u);queue.append(u)
        seen|=orbit
        e=ea[k];gs=e['generator_indices']
        mats=[[int(mat24.op_gcode_perm(1<<j,perms[g]))&2047 for j in range(11)] for g in gs]
        c=cocycles(mats)
        reps.append(dict(elementary_index=k,rank=e['rank'],orbit_size=len(orbit),
                         generator_indices=gs,permutation_numbers=e['permutation_numbers'],
                         sign_matrices=mats,**c))
    out=dict(scope='S-conjugacy covering of elementary B<=M24, with exact sign-module H^1; does not yet enumerate all U or Monster lifts.',
             sylow_generators=sg,number_of_classes=len(reps),
             profiles=[dict(rank=r,sign_fixed_dim=d,H1_dim=h,number=c)
                       for (r,d,h),c in sorted(Counter((v['rank'],len(v['sign_fixed_basis']),v['H1_dimension']) for v in reps).items())],
             representatives=reps)
    (ROOT/'results/conway_cocycles.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='representatives'},indent=2))

if __name__=='__main__':main()
