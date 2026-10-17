"""Rebuild Golay and independently enumerate all Mathieu Sylow images.

GAP supplies only its native M24 and a Sylow, never the audited scripts/data.
The complete elementary subgroup enumeration and module bounds are Python.
"""
from common import *
from collections import Counter
from itertools import combinations, product
import numpy as np

def code_and_group():
    d = json.loads((OUT / 'mathieu_native.json').read_text())
    cb = basis(sum(1 << i for i in a) for a in d['octads'])
    C = sorted(span(cb))
    assert len(cb) == 12
    assert Counter(x.bit_count() for x in C) == {0:1,8:759,12:2576,16:759,24:1}
    assert all(parity(x & y) == 0 for x in cb for y in cb)
    identity = tuple(range(24))
    group = [identity] + sorted(set(map(tuple,d['permutations'])) - {identity})
    assert len(group) == 1024 and d['order'] == 244823040
    assert all(permute(c,p) in C for p in group for c in cb)
    return cb,C,group

def component_audit(cb,C,group):
    es = elementary_subgroups(group)
    h = Counter(len(gs) for _,gs in es)
    assert dict(h) == {0:1,1:191,2:2091,3:3643,4:1449,5:130,6:2}
    reps = sorted(span(basis(reduce(1<<i,cb) for i in range(24))))
    evenreps = [x for x in reps if not parity(x)]
    fixedC, fixedZ = {}, {}
    for i,p in enumerate(group):
        if compose(p,p) != group[0]: continue
        fixedC[i] = sum(1<<j for j,c in enumerate(C) if permute(c,p)==c)
        fixedZ[i] = sum(1<<j for j,c in enumerate(evenreps) if reduce(permute(c,p)^c,cb)==0)
    rows=[]; original=Counter(); sat=Counter()
    for _,gs in es:
        fc=(1<<len(C))-1; fz=(1<<len(evenreps))-1
        for g in gs: fc &= fixedC[g]; fz &= fixedZ[g]
        d=fc.bit_count().bit_length()-1; k=fz.bit_count().bit_length()-1
        oo=orbits([group[g] for g in gs],24)
        masks=[sum(1<<i for i in o) for o in oo]
        checks=span(basis(sum(parity(c&m)<<j for j,m in enumerate(masks)) for c in cb))
        cost=max(x.bit_count()+parity(x) for x in checks)
        raw=len(gs)+k+2*len(oo)-cost
        saturation=len(gs)+5+d
        bound=min(raw,saturation) if gs else 15
        if raw<=15: original[len(gs)]+=1
        sat[bound]+=1
        assert not gs or (d<=8 and bound<=15)
        rows.append({'generators':list(gs),'rank':len(gs),'orbit_sizes':list(map(len,oo)),
                     'fixed_code_dimension':d,'fixed_even_cocode_dimension':k,
                     'support_witt_bound':raw,'saturation_bound':saturation,
                     'combined_bound':bound})
    octads=[x for x in C if x.bit_count()==8]
    a=octads[0]; b=next(x for x in octads if not x&a); c=((1<<24)-1)^a^b
    assert c in octads
    # Three quaternion planes on disjoint octads, nine central translations.
    central=[x for x in reps if all(not parity(x&o) for o in [a,b,c])]
    assert len(central)==512
    spectrum=Counter()
    for labels in product(range(4),repeat=3):
        support=sum(o for o,t in zip([a,b,c],labels) if t)
        assert support in C
        for z in central:
            f=(support.bit_count()//4+((z&~support).bit_count()))%2
            assert f==0
            spectrum[support.bit_count()]+=1
    save('a1_components.json',{'provenance':'native GAP M24; independent Python enumeration',
         'histogram':dict(h),'original_support_exclusions':dict(original),'rows':rows,
         'full_bound':15,'lower_bound':{'rank':15,'disjoint_octads':[a,b,c],
         'central_dimension':9,'checked_elements':sum(spectrum.values()),'support_histogram':dict(spectrum)}})
    print('A1: 7507 images; full bound 15; independent rank-15 witness.',flush=True)

def root_components(roots):
    # Canonicalize signs by first nonzero coordinate.
    lines={tuple(v if next(x for x in v if x)>0 else [-x for x in v]) for v in roots}
    if not lines:return []
    a=np.array(sorted(lines),dtype=np.int16); G=a@a.T
    assert np.all(np.diag(G)==16)
    assert set(np.unique(G)) <= {-8,0,8,16}
    unseen=set(range(len(a))); components=[]
    while unseen:
        reached={min(unseen)}; todo=list(reached)
        for i in todo:
            for j in np.flatnonzero(G[i]):
                if int(j) not in reached:
                    reached.add(int(j));todo.append(int(j))
        unseen-=reached;components.append(2*len(reached))
    return sorted(components)

def neighbors(cb,C):
    """Enumerate ALL type-zero phase classes, constructing their norm-two roots."""
    counts=Counter(); classes=0; action_checks=0; signatures=Counter()
    for S in C:
        w=S.bit_count()
        if not w:continue
        outside=((1<<24)-1)^S
        pos=[i for i in range(24) if S>>i&1]
        off=[i for i in range(24) if outside>>i&1]
        pb=basis(c&outside for c in cb)
        quotient=sorted(span(basis(reduce(1<<i,pb) for i in off)))
        valid=[d for d in quotient if (w//4+d.bit_count())%2==0]
        buckets={}
        for c in C:buckets.setdefault(c&outside,[]).append(c&S)
        fixed=[]
        for i in off:
            v=[0]*24;v[i]=4;fixed.append(v);fixed.append([-x for x in v])
        for d in valid:
            roots=list(fixed)
            if w==8:
                for neg in buckets.get(d,[]):
                    for j in pos:
                        v=[0]*24
                        for i in pos:v[i]=-1 if neg>>i&1 else 1
                        v[j]*=-3; roots.append(v)
                for i,j in combinations(off,2):
                    for neg in buckets.get(d^(1<<i)^(1<<j),[]):
                        for s,t in product([-2,2],repeat=2):
                            v=[0]*24
                            for k in pos:v[k]=-1 if neg>>k&1 else 1
                            v[i]=s;v[j]=t;roots.append(v)
                target='A1^24' if d==0 else 'A3^8'
            elif w==12:
                for i in off:
                    for neg in buckets.get(d^(1<<i),[]):
                        for s in [-2,2]:
                            v=[0]*24
                            for k in pos:v[k]=-1 if neg>>k&1 else 1
                            v[i]=s; roots.append(v)
                target='A2^12'
            elif w==16:
                for neg in buckets.get(d,[]):
                    roots.append([(-1 if neg>>i&1 else 1) if S>>i&1 else 0 for i in range(24)])
                short=buckets[0]
                lines={min(x,x^S) for x in short}
                kernel=[]
                for delta in short:
                    action={a:min(a^delta,a^delta^S) for a in lines}
                    assert set(action.values())==lines
                    if all(a==b for a,b in action.items()):kernel.append(delta)
                    action_checks+=1
                assert set(kernel)=={0,S}
                target='A1^24'
            else:
                assert w==24;target='Leech'
            components=root_components(roots)
            expected={'A1^24':[2]*24,'A3^8':[12]*8,'A2^12':[6]*12,'Leech':[]}[target]
            assert components==expected,(w,d,components)
            counts[f'{w}:{target}']+=1;classes+=1;signatures[str(components)]+=1
    assert classes==15480 and action_checks==24288
    save('a1_neighbors.json',{'supports':4095,'phase_classes':classes,'neighbors':dict(counts),
                            'weight16_frame_action_checks':action_checks,'root_components':dict(signatures)})
    print('A1: all 15480 phase classes and 24288 frame actions verified.',flush=True)

if __name__=='__main__':
    cb,C,group=code_and_group()
    component_audit(cb,C,group)
    neighbors(cb,C)
