"""Exhaust all elementary subgroups of the saved M24 Sylow (not Co1).

GAP supplied the full multiplication table. Canonical increasing greedy
bases avoid duplicate subgroups. Every extension uses every commuting
involution coset, so the enumeration is exhaustive within this Sylow.
"""
import json, sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
import numpy as np
from mmgroup import Xsp2_Co1, XLeech2, mat24
from gf2 import basis, fixed_space, quadratic_data

def q(v): return (XLeech2(v)**2).ord >> 24

def enumerate_ea(table, orders):
    invols=[i for i,o in enumerate(orders) if o==2]
    commuting={i:{j for j in invols if table[i,j]==table[j,i]} for i in invols}
    def visit(gens,els,candidates):
        yield gens,els
        last=gens[-1] if gens else -1
        rest={h for h in candidates if h>last and h not in els}
        while rest:
            h=min(rest)
            coset={int(table[h,x]) for x in els}
            rest.difference_update(coset)
            if min(coset)!=h: continue
            yield from visit(gens+[h],els|coset,candidates & commuting[h])
    yield from visit([],{0},set(invols))

def orbits(gens,perms):
    unused=set(range(24)); sizes=[]
    while unused:
        orbit={min(unused)}; frontier=list(orbit)
        while frontier:
            x=frontier.pop()
            for g in gens:
                y=perms[g][x]
                if y not in orbit: orbit.add(y); frontier.append(y)
        unused-=orbit; sizes.append(len(orbit))
    return sorted(sizes)

def main():
    data=json.loads((ROOT/'results/mathieu_sylow.json').read_text())
    table=np.array(data['multiplication'],dtype=np.uint16)
    perms=data['permutations']; orders=data['orders']
    assert len(perms)==1024 and orders[0]==1
    invols=[i for i,o in enumerate(orders) if o==2]
    matrices={}; cocodes={}; words={}
    for i in invols:
        pn=int(mat24.perm_to_m24num(perms[i]))
        g=Xsp2_Co1('p',pn)
        words[i]=pn
        matrices[i]=[int(x) for x in g.as_compressed_Co1_bitmatrix()]
        cocodes[i]=[int(mat24.op_cocode_perm(1<<j,perms[i])) for j in range(12)]
    parity=sum((int(mat24.cocode_weight(1<<j))%2)<<j for j in range(12))
    result=[]; counts=Counter(); profiles=Counter(); cbounds=Counter()
    for gens,els in enumerate_ea(table,orders):
        r=len(gens)
        assert len(els)==1<<r and all(orders[i]<=2 for i in els)
        assert all(table[a,b]==table[b,a] for a in gens for b in gens)
        fx=fixed_space([matrices[i] for i in gens])
        cfx=fixed_space([cocodes[i] for i in gens],12)
        cdim=len(cfx)-int(any((parity & v).bit_count()%2 for v in cfx))
        qd=quadratic_data(fx,q)
        bound=1+r+qd['max_singular_dimension']
        orbit_sizes=orbits(gens,perms)
        row=dict(rank=r,generator_indices=gens,permutation_numbers=[words[g] for g in gens],
                 orbit_sizes=orbit_sizes,cocode_fixed_dimension=len(cfx),
                 even_cocode_fixed_dimension=cdim,conway_fixed=qd,
                 monster_bound_for_this_M24_image=bound,
                 A1_outer_ordinary_bound=r+cdim+2*len(orbit_sizes))
        result.append(row); counts[r]+=1
        profiles[(r,tuple(orbit_sizes),len(cfx),cdim,bound)]+=1
        cbounds[(r,bound)]+=1
    out=dict(scope='All elementary subgroups in one M24 Sylow; image conjugate into this M24 only, NOT all Co1 images.',
             subgroup_count=len(result),counts_by_rank=dict(sorted(counts.items())),
             maximum_rank=max(counts),
             maximum_Monster_fixed_space_bound=max(row['monster_bound_for_this_M24_image'] for row in result),
             Monster_bound_counts=[dict(rank=r,bound=b,count=c) for (r,b),c in sorted(cbounds.items())],
             profiles=[dict(rank=r,orbit_sizes=list(o),cocode_fixed=c,even_cocode_fixed=e,Monster_bound=b,count=n)
                       for (r,o,c,e,b),n in sorted(profiles.items())],
             subgroups=result)
    (ROOT/'results/mathieu_elementary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('subgroups','profiles')},indent=2))
    print('Distinct profiles:',len(profiles))

if __name__=='__main__': main()
