"""Validate archived lattice data and sample actual commuting isometry images."""
from pathlib import Path
from types import SimpleNamespace
from collections import Counter
import hashlib
import json
import re
import numpy as np
import sympy as sp
from bs4 import BeautifulSoup
from search_lattices import bound
from binary import quadratic_index

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'

def sections(path):
    raw=path.read_text()
    chunks=re.split(r'<a\s+NAME="([^"]+)"[^>]*>',raw,flags=re.I)
    return {chunks[i]:BeautifulSoup(chunks[i+1],'html.parser').get_text(' ',strip=True)
            for i in range(1,len(chunks),2)}

def read_catalogue(path):
    sec=sections(path)
    values=list(map(int,re.findall(r'-?\d+',sec['GRAM'])))
    n,mode=values[:2]; values=values[2:]
    if mode==n:
        assert len(values)==n*n
        G=np.array(values,dtype=np.int64).reshape(n,n)
    else:
        assert mode==0 and len(values)==n*(n+1)//2
        G=np.zeros((n,n),dtype=np.int64); k=0
        for i in range(n):
            for j in range(i+1): G[i,j]=G[j,i]=values[k]; k+=1
    assert np.array_equal(G,G.T) and np.all(np.diag(G)%2==0)
    # Exact LDL pivots certify positive definiteness.
    L,D=sp.Matrix(G).LDLdecomposition(hermitian=False)
    assert all(D[i,i]>0 for i in range(n))
    det=int(sp.prod(D[i,i] for i in range(n)))
    # Cauchy--Schwarz in the G inner product bounds every integral isometry
    # coefficient. Certify that all int64 matrix products below are exact.
    Gi=sp.Matrix(G).inv()
    square_bound=max(int(G[i,i])*Gi[j,j] for i in range(n) for j in range(n))
    assert n*n*square_bound*int(np.max(np.abs(G))) < 2**63
    values=list(map(int,re.findall(r'-?\d+',sec['GROUP_GENERATORS'])))
    count=values[0]; offset=1; generators=[]
    for _ in range(count):
        assert values[offset:offset+2]==[n,n]
        offset+=2
        generators.append(np.array(values[offset:offset+n*n],dtype=np.int64).reshape(n,n))
        offset+=n*n
    assert offset==len(values)
    generators=np.array(generators)
    orientation='row'
    if not all(np.array_equal(S @ G @ S.T,G) for S in generators):
        assert all(np.array_equal(S.T @ G @ S,G) for S in generators)
        generators=generators.transpose(0,2,1); orientation='transposed from columns'
    order_text=sec['GROUP_ORDER'].replace('GROUP_ORDER','').strip()
    factors=re.findall(r'(\d+)(?:\^(\d+))?',order_text)
    order=1
    for p,e in factors: order*=int(p)**int(e or 1)
    v2=0; odd=order
    while odd%2==0: odd//=2; v2+=1
    return {'name':path.stem,'gram':G.tolist(),'determinant':det,
            'catalogue_minimum':int(re.search(r'\d+',sec['MINIMAL_NORM']).group()),
            'catalogue_group_order':order,'v2_group_order':v2,'odd_group_order':odd,
            'orientation':orientation,'generators':generators.tolist(),
            'isometry_coefficient_square_bound':str(square_bound),
            'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def power(S,e):
    R=np.eye(len(S),dtype=np.int64)
    while e:
        if e&1: R=R @ S
        e//=2
        if e: S=S @ S
    return R

def sample_images(data,draws=600,trials=60):
    G=np.array(data['gram'],dtype=np.int64); n=len(G); I=np.eye(n,dtype=np.int64)
    gens=[np.array(S,dtype=np.int64) for S in data['generators']]
    rng=np.random.default_rng(9053200+sum(map(ord,data['name'])))
    current=I.copy(); pool={(-I).tobytes():-I}
    for i in range(draws):
        for _ in range(3): current=current @ gens[int(rng.integers(len(gens)))]
        S=power(current,data['odd_group_order'])
        if np.array_equal(S,I): continue
        for _ in range(data['v2_group_order']):
            T=S @ S
            if np.array_equal(T,I): break
            S=T
        else: raise AssertionError('catalogue order incompatible with matrix')
        assert np.array_equal(S @ G @ S.T,G)
        pool[S.tobytes()]=S
    involutions=list(pool.values())
    lattice=SimpleNamespace(n=n,gram=G)
    hist=Counter(); rankhist=Counter(); records=[]; survivors=[]
    for _ in range(trials):
        group={I.tobytes():I,(-I).tobytes():-I}; selected=[0]
        for index in rng.permutation(len(involutions)):
            S=involutions[index]
            if S.tobytes() in group: continue
            if not all(np.array_equal(S @ involutions[j],involutions[j] @ S) for j in selected):
                continue
            selected.append(int(index))
            more=[T @ S for T in group.values()]
            group.update({T.tobytes():T for T in more})
            assert len(group)==1<<len(selected)
            rec=bound(lattice,[involutions[j] for j in selected],len(selected))
            record={'generators':selected.copy(),**rec}
            records.append(record);hist[rec['rank_bound']]+=1;rankhist[len(selected)]+=1
            if rec['rank_bound']>=21: survivors.append(record)
    return {'random_walk_draws':draws,'greedy_trials':trials,
            'distinct_involutions':len(involutions),'images_checked_with_repetitions':len(records),
            'image_rank_histogram':dict(sorted(rankhist.items())),
            'rank_bound_histogram':dict(sorted(hist.items())),
            'survivors_for_rank21':survivors,'images':records,
            'involution_matrices':[S.tolist() for S in involutions]}

def main():
    summary=[]
    for name in ['Q32','Q32a','KV32RM','KV32QR','KV32G','KV32F','KV32U',
                 'KV32C1','KV32C2','KV32C3','KV32C4','KV32C5',
                 'KV32G1','KV32G2','KV32G3','KV32G4','KV32S3']:
        data=read_catalogue(OUT/'sources'/(name+'.html'))
        rec={k:v for k,v in data.items() if k not in ['gram','generators']}
        if data['determinant']!=1:
            rec['status']='not unimodular; excluded as a holomorphic lattice VOA'
        else:
            data['search']=sample_images(data)
            rec['search']={k:v for k,v in data['search'].items()
                           if k not in ['images','involution_matrices','survivors_for_rank21']}
            rec['unexcluded_images']=len(data['search']['survivors_for_rank21'])
            rec['toral_index']=quadratic_index(np.array(data['gram']))['index']
        (OUT/(name+'_search.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
        summary.append(rec)
        (OUT/'catalogue_search.json').write_text(json.dumps(summary,indent=2)+'\n')
        print(name,'det',data['determinant'],rec.get('search',{}).get('rank_bound_histogram',{}),
              'unexcluded',rec.get('unexcluded_images',0),flush=True)

if __name__=='__main__': main()
