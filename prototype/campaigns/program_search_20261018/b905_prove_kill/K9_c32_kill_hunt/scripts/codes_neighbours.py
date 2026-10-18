"""All 85 archived Type II codes, five extremal-code neighbours, E8^4 neighbours."""
from pathlib import Path
from collections import Counter
import itertools
import json
import re
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
from binary import span, rank, pack, echelon
from lattices import Lattice, integer_matrix, block_lattice
from search_lattices import sampled_subspaces, bound, fixed_equations

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'

def read_codes():
    raw=(OUT/'sources'/'32-II.magma').read_text()
    codes=[]
    for body in re.findall(r'LinearCode<GF\(2\),32\|(.*?)>',raw,re.S):
        rows=[]
        for line in re.findall(r'\[([^\[\]]+)\]',body):
            values=list(map(int,re.findall(r'\d+',line)))
            assert len(values)==32 and set(values)<={0,1}
            rows.append(sum(x<<i for i,x in enumerate(values)))
        assert len(rows)==16 and rank(rows)==16
        codes.append(rows)
    assert len(codes)==85
    return codes

def neighbour(basis,scale,v):
    """Even 2-neighbour; v is a row of integral coordinates in this basis."""
    G=scale*basis*basis.T; v=sp.Matrix([list(v)])
    pairing=list(G*v.T)
    assert all(x.q==1 for x in pairing)
    j=next(i for i,x in enumerate(pairing) if x%2)
    norm=(v*G*v.T)[0]
    assert norm%4==0
    if norm%8:
        v[0,j]+=2 # toggles norm/4 modulo 2
    assert (v*G*v.T)[0]%8==0
    pairing=list(G*v.T)
    K=sp.eye(len(pairing)); K[j,j]=2
    for i in range(len(pairing)):
        if i!=j and pairing[i]%2: K[i,j]=1
    candidates=sp.Matrix.vstack(2*K,v)
    coefficient_basis=hermite_normal_form(candidates.T).T/2
    assert abs(coefficient_basis.det())==1
    result=Lattice('neighbour',coefficient_basis*basis,scale)
    return result,{'neighbour_vector_coordinates':list(map(int,v)),
                   'index_two_kernel_basis':[[int(x) for x in row] for row in K.tolist()],
                   'neighbour_change_of_basis':[[str(x) for x in row]
                                               for row in coefficient_basis.tolist()]}

def subset_search(lattice,words):
    """All basis-subset images in a complement to scalar negation."""
    matrices=[lattice.sign(w) for w in words]
    eqs=[fixed_equations(S) for S in matrices]; spaces=[()]
    hist=Counter(); survivors=[]
    for mask in range(1<<len(words)):
        if mask:
            bit=mask&-mask; j=bit.bit_length()-1
            spaces.append(echelon((*spaces[mask^bit],*eqs[j])))
        rec=bound(lattice,[S for i,S in enumerate(matrices) if mask>>i&1],
                  mask.bit_count()+1,spaces[mask])
        hist[rec['rank_bound']]+=1
        if rec['rank_bound']>=21: survivors.append({'mask':mask,**rec})
    return {'basis_generator_words':words,'subspaces':1<<len(words),
            'bound_histogram':dict(sorted(hist.items())),'survivors_for_rank21':survivors}

def complement_to_ones(rows):
    full=(1<<32)-1
    selected=[full]
    for row in rows:
        if rank(selected+[row])>len(selected): selected.append(row)
    assert len(selected)==len(rows)
    return selected[1:]

def code_neighbours():
    summary=[]; extrema=[]
    for index,rows in enumerate(read_codes(),1):
        words=span(rows); weights=Counter(w.bit_count() for w in words)
        assert all(w%4==0 for w in weights)
        assert all((u&v).bit_count()%2==0 for u in rows for v in rows)
        minimum=min(w for w in weights if w)
        summary.append({'database_index':index,'minimum_weight':minimum,
                        'weight_enumerator':dict(sorted(weights.items()))})
        if minimum!=8: continue
        C=sp.Matrix([[(w>>i)&1 for i in range(32)] for w in rows])
        B=hermite_normal_form(sp.Matrix.vstack(C,2*sp.eye(32)).T).T
        A=Lattice('A2 code '+str(index),B,sp.Rational(1,2))
        v=integer_matrix(sp.ones(1,32)*B.inv())[0]
        L,construction=neighbour(B,sp.Rational(1,2),v)
        L.name='extremal code neighbour '+str(index)
        gen=complement_to_ones(rows)
        exact=subset_search(L,gen)
        samples=sampled_subspaces(L,gen,{d:100 for d in range(4,15)},905000+index)
        record={'database_index':index,'binary_generator_words':rows,'lattice':L.record(),
                'construction':construction,'minimum_norm':4,
                'minimum_proof':'integer branch: no weight-4 codewords and coordinate roots fail sum(x)=0 mod 4; half branch has norm >=32/8=4, attained by the half-all-ones vector.',
                'basis_subset_search':exact,'random_search':samples}
        (OUT/('code_neighbour_%d.json'%index)).write_text(json.dumps(record,indent=2)+'\n')
        extrema.append({'database_index':index,'basis_subset_histogram':exact['bound_histogram'],
                        'basis_subset_survivors':len(exact['survivors_for_rank21']),
                        'samples':len(samples['samples']),
                        'sample_survivors':len(samples['survivors_for_rank21'])})
        print('code',index,'subsets',exact['bound_histogram'],'survivors',len(exact['survivors_for_rank21']),flush=True)
    result={'codes':summary,'codes_checked':len(summary),'extremal_codes':extrema,
            'binary_A2_has_norm_two_roots':True}
    (OUT/'code_neighbours.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

def e8_neighbours():
    B,scale=block_lattice([8]*4); base=Lattice('E8^4',B,scale)
    summaries=[]
    for nonsingular in (0,2,4):
        for singular in range(5-nonsingular):
            if not nonsingular+singular: continue
            kinds=['N']*nonsingular+['S']*singular+['0']*(4-nonsingular-singular)
            physical=[]; signwords=[]
            for j,kind in enumerate(kinds):
                physical+= {'N':[1,-1,0,0,0,0,0,0],
                            'S':[2,0,0,0,0,0,0,0], '0':[0]*8}[kind]
                local=([3]+[(1<<2)|(1<<i) for i in range(3,8)] if kind=='N'
                       else [1|(1<<i) for i in range(1,8)])
                signwords += [w<<(8*j) for w in local]
            v=base.coordinates(physical)
            L,construction=neighbour(B,scale,v); L.name='E8^4 neighbour '+''.join(kinds)
            signwords.pop(0)
            samples=sampled_subspaces(L,signwords,{d:60 for d in (4,5,6,8,10,12,16,20,24)
                                                  if d<len(signwords)},906000+10*singular+nonsingular)
            record={'orbit_types':kinds,'lattice':L.record(),'construction':construction,'search':samples}
            (OUT/('e8_neighbour_'+''.join(kinds)+'.json')).write_text(json.dumps(record,indent=2)+'\n')
            summaries.append({'orbit_types':kinds,'samples':len(samples['samples']),
                              'unexcluded_images':len(samples['survivors_for_rank21'])})
            print(L.name,'samples',len(samples['samples']),'unexcluded',len(samples['survivors_for_rank21']),flush=True)
    (OUT/'e8_neighbours.json').write_text(json.dumps({'orbits':summaries,
        'orbit_coverage':'all nonzero singular-vector orbits of E8^4/2E8^4 under O(E8) wr S4; not all automorphism groups or iterated neighbours.'},indent=2)+'\n')

if __name__=='__main__':
    code_neighbours(); e8_neighbours()
