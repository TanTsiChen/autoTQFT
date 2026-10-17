"""Independent Python verification of the action, extremizers and scan samples.

Witt indices here are derived from direct enumeration of q on the fixed space
and its polar rank, not the C++ symplectic elimination formula.
"""
import json
import random
import time
from collections import Counter
from pathlib import Path
import numpy as np
from binary import basis, span, image, fixed_space, Quadratic


def compose(a,b):
    return [image(x,b) for x in a]


def direct_witt(fixed,q):
    n=len(fixed)
    polar=[sum(q.b(x,y)<<j for j,y in enumerate(fixed)) for x in fixed]
    rank=len(basis(polar))
    rad=n-rank
    values=np.zeros(1,dtype=np.uint8)
    for i,v in enumerate(fixed):
        parity=np.zeros(1,dtype=np.uint8)
        for j in range(i):
            parity=np.concatenate((parity,parity ^ q.b(v,fixed[j])))
        values=np.concatenate((values,values ^ parity ^ q.q(v)))
    zeros=len(values)-int(values.sum())
    gauss=2*zeros-len(values)
    if gauss==0:
        w=(n+rad)//2-1
    else:
        assert abs(gauss)==2**((n+rad)//2)
        w=(n+rad)//2-int(gauss<0)
    return dict(dimension=n,polar_rank=rank,radical_dimension=rad,
                w=w,zero_count=zeros,gauss_sum=gauss)


def main():
    out=Path('results')
    model=json.loads((out/'leech_model.json').read_text())
    m=json.loads((out/'mathieu.json').read_text())
    q=Quadratic(model['gram'])
    signs,perms,modules=model['signs'],model['permutations'],model['sign_module']
    ident=[1<<i for i in range(24)]
    start=time.time()
    sign_checks=0
    for i in range(11):
        a=signs[1<<i]
        for j in range(2048):
            assert compose(a,signs[j])==signs[j^(1<<i)]
            sign_checks+=1
    permutation_lookup={tuple(p):i for i,p in enumerate(m['permutations'])}
    perm_checks=0
    for g in m['s_generators']:
        p=m['permutations'][g]
        for j,r in enumerate(m['permutations']):
            prod=tuple(r[p[k]] for k in range(24))
            assert compose(perms[g],perms[j])==perms[permutation_lookup[prod]]
            perm_checks+=1
    conjugation_checks=0
    for pi,p in enumerate(perms):
        for i in range(11):
            assert compose(signs[1<<i],p)==compose(p,signs[modules[pi][i]])
            conjugation_checks+=1
    # Every listed maximizer is checked, including all sign-trio planes.
    maximum_checks=0
    for fname in ['pure_sign_maximizers.jsonl','mixed_maximizers.jsonl']:
        for line in (out/fname).read_text().splitlines():
            record=json.loads(line)
            acts=[signs[i] for i in record['U']]
            acts += [compose(signs[si],perms[pi]) for si,pi in record.get('graphs',[])]
            assert all(compose(a,a)==ident for a in acts)
            assert all(compose(a,b)==compose(b,a) for a in acts for b in acts)
            fixed=fixed_space(acts)
            p=direct_witt(fixed,q)
            assert p['w']==record['w'] and 1+len(acts)+p['w']==15
            maximum_checks+=1
    # One record for every B class, plus 4096 deterministically random records.
    total=json.loads((out/'mixed_scan.json').read_text())['parameters']
    selected=set(random.Random(4157776806543360000).sample(range(1,total+1),4096))
    classes=set()
    sampled=0
    direct_hist=Counter()
    for number,line in enumerate((out/'parameters.txt').open(),1):
        parts=list(map(int,line.split()))
        cid,b,u=parts[:3]
        if cid in classes and number not in selected:
            continue
        classes.add(cid)
        us=parts[3:3+u]
        graphparts=parts[3+u:]
        acts=[signs[x] for x in us]
        acts += [compose(signs[graphparts[2*i]],perms[graphparts[2*i+1]]) for i in range(b)]
        assert all(compose(a,a)==ident for a in acts)
        assert all(compose(a,c)==compose(c,a) for a in acts for c in acts)
        fixed=fixed_space(acts)
        p=direct_witt(fixed,q)
        assert p['w']==q.index(fixed)['w']
        assert 1+b+u+p['w']<=15
        direct_hist[1+b+u+p['w']]+=1
        sampled+=1
    # Exhibit both directions of failure of monotonicity within the sign group.
    f=lambda U: 1+len(U)+q.index(fixed_space([signs[i] for i in U]))['w']
    a,b=json.loads((out/'lower_bound.json').read_text())['conway_sign_generators']
    d=next(i for i,w in enumerate(model['sign_words']) if w.bit_count()==12)
    monotonicity=dict(increasing_chain=[[],[a],[a,b]],
                      increasing_values=[f([]),f([a]),f([a,b])],
                      decreasing_chain=[[a,b],[a,b,d]],
                      decreasing_values=[f([a,b]),f([a,b,d])])
    assert monotonicity['decreasing_values']==[15,13]
    assert monotonicity['increasing_values']==[13,14,15]
    result=dict(sign_law_checks=sign_checks,permutation_law_checks=perm_checks,
                conjugation_checks=conjugation_checks,maximizers_verified=maximum_checks,
                sampled_mixed_parameters=sampled,B_classes_sampled=len(classes),
                sampled_bound_histogram=dict(sorted(direct_hist.items())),
                direct_enumeration=True,monotonicity_counterexample=monotonicity,
                seconds=time.time()-start)
    (out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
