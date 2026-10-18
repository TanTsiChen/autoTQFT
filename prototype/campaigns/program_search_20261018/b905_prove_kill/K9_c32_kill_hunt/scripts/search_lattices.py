"""Necessary (never sufficient) anomaly bounds for specified lattice images.

This is exhaustive only for the 2^15 coordinate-monomial subspaces of the
Barnes--Wall quadratic sign group. Additional samples are seeded searches.
"""
from pathlib import Path
from collections import Counter
import argparse
import json
import numpy as np
from binary import echelon, nullspace, unpack, pack, rank, quadratic_index
from lattices import Lattice, barnes_wall, block_lattice, dplus

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'

def fixed_equations(S):
    return echelon(pack((S-np.eye(len(S),dtype=np.int64)).T))

def bound(lattice, generators, image_rank, equations=None, cutoff=20):
    n=lattice.n
    if equations is None:
        equations=echelon(x for S in generators for x in fixed_equations(S))
    F=unpack(nullspace(equations,n),n)
    k=min(n//2,len(F))
    record={'image_rank':image_rank,'fixed_mod2_dimension':len(F),
            'kernel_bound':k,'rank_bound':k+image_rank,'method':'torus/fixed space'}
    if k+image_rank<=cutoff:
        return record
    qi=quadratic_index(F @ lattice.gram @ F.T)
    k=min(k,qi['index'])
    record.update(toral_form=qi,method='toral quadratic form')
    if k+image_rank>cutoff:
        for i,S in enumerate(generators):
            W=F @ (S+np.eye(n,dtype=np.int64))
            assert np.all(W%2==0)
            W//=2
            polar=W @ lattice.gram @ W.T
            # This is a quadratic polar and must be alternating over F_2.
            assert np.all(np.diag(polar)%2==0)
            pr=rank(pack(polar))
            k=min(k,len(F)-pr//2)
            record.update(method='mixed polar',mixed_generator=i,mixed_polar_rank=pr)
            if k+image_rank<=cutoff:
                break
    record.update(kernel_bound=k,rank_bound=k+image_rank)
    return record

def polynomial_words(m=5):
    monomials=[(i,) for i in range(m)]+[(i,j) for i in range(m) for j in range(i+1,m)]
    words=[sum(int(all((x>>i)&1 for i in mon))<<x for x in range(1<<m))
           for mon in monomials]
    return monomials,words

def monomial_exhaustion(lattice):
    names,words=polynomial_words()
    matrices=[lattice.sign(word) for word in words]
    eqs=[fixed_equations(S) for S in matrices]
    spaces=[()]
    histogram=Counter(); methods=Counter(); byrank={}; survivors=[]; worst=[]
    for mask in range(1<<len(words)):
        if mask:
            bit=mask&-mask; j=bit.bit_length()-1
            spaces.append(echelon((*spaces[mask^bit],*eqs[j])))
        selected=[matrices[j] for j in range(len(words)) if (mask>>j)&1]
        r=mask.bit_count()+1 # Include scalar negation, which fixes L/2L.
        rec=bound(lattice,selected,r,spaces[mask])
        histogram[rec['rank_bound']]+=1; methods[rec['method']]+=1
        byrank.setdefault(r,Counter())[rec['rank_bound']]+=1
        if rec['rank_bound']>=21:
            survivors.append({'mask':mask,**rec})
        if len(worst)<25 or rec['rank_bound']>worst[-1]['rank_bound']:
            worst.append({'mask':mask,**rec})
            worst.sort(key=lambda x:(-x['rank_bound'],x['mask'])); worst=worst[:25]
    return {'scope':'All spans of subsets of the 15 nonconstant degree-at-most-two coordinate monomials, with scalar negation adjoined.',
            'subspaces':1<<len(words),'monomials':names,'rank_bound_histogram':dict(sorted(histogram.items())),
            'methods':dict(methods),'by_image_rank':{r:dict(c) for r,c in byrank.items()},
            'survivors_for_rank21':survivors,'largest_bounds':worst}

def sampled_subspaces(lattice, ambient_words, counts, seed):
    rng=np.random.default_rng(seed)
    p=len(ambient_words); cache={}
    stats={}; survivors=[]; basis_records=[]
    for d,count in counts.items():
        hist=Counter(); unique=set()
        while len(unique)<count:
            rows=echelon(int(x) for x in rng.integers(1,1<<p,size=d))
            if len(rows)!=d:
                continue
            # Eliminate above pivots for a canonical row-space key.
            reduced=list(rows)
            for j in range(len(reduced)-1,-1,-1):
                pivot=1<<(reduced[j].bit_length()-1)
                for i in range(j):
                    if reduced[i]&pivot: reduced[i]^=reduced[j]
            key=tuple(reduced)
            if key in unique: continue
            unique.add(key)
            mats=[]
            for f in key:
                if f not in cache:
                    word=0
                    for j,w in enumerate(ambient_words):
                        if f>>j&1: word^=w
                    cache[f]=lattice.sign(word)
                mats.append(cache[f])
            # All calls use a nonconstant polynomial/sign basis independent of -I.
            rec=bound(lattice,mats,d+1)
            hist[rec['rank_bound']]+=1
            basis_records.append({'coefficient_basis':list(key),'rank_bound':rec['rank_bound']})
            if rec['rank_bound']>=21:
                survivors.append({'coefficient_basis':list(key),**rec})
        stats[d+1]={'samples':count,'bound_histogram':dict(sorted(hist.items()))}
    return {'seed':seed,'ambient_generator_words':ambient_words,'by_image_rank':stats,
            'survivors_for_rank21':survivors,'samples':basis_records}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--samples',type=int,default=200)
    args=parser.parse_args(); OUT.mkdir(exist_ok=True)
    bw=Lattice('BW32',*barnes_wall())
    result={'lattice':bw.record(),'monomial_exhaustion':monomial_exhaustion(bw)}
    (OUT/'bw_monomial_search.json').write_text(json.dumps(result,indent=2)+'\n')
    print('BW monomial:',result['monomial_exhaustion']['rank_bound_histogram'],
          'survivors',len(result['monomial_exhaustion']['survivors_for_rank21']),flush=True)
    _,words=polynomial_words()
    samples=sampled_subspaces(bw,words,{d:args.samples for d in range(4,15)},90532)
    (OUT/'bw_random_search.json').write_text(json.dumps(samples,indent=2)+'\n')
    print('BW random:',len(samples['samples']),'survivors',len(samples['survivors_for_rank21']),flush=True)
    records=[]
    for sizes in ([8,8,8,8],[8,8,16],[16,16],[32]):
        lattice=Lattice('+'.join('D%d+'%n for n in sizes),*block_lattice(sizes))
        # In each D_n^+ block the even coordinate sign group has rank n-1.
        # Omit one generator in one block to complement the global negation.
        words=[]; start=0
        for n in sizes:
            words += [(1<<start)|(1<<(start+j)) for j in range(1,n)]
            start+=n
        words.pop(0)
        counts={d:args.samples for d in (4,5,6,8,10,12,16,20,24) if d<len(words)}
        sample=sampled_subspaces(lattice,words,counts,90532+sum(n*n for n in sizes))
        records.append({'lattice':lattice.record(),'search':sample})
        print(lattice.name,len(sample['samples']),'survivors',len(sample['survivors_for_rank21']),flush=True)
    (OUT/'root_lattice_sign_search.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__': main()
