"""Reproducible additional Kneser neighbours of BW and E8 tensor seeds."""
from pathlib import Path
import json
import random
import argparse
import sympy as sp
from algebra import bits,pack,rank,echelon,reduce
from lattices import Lattice,bw,construction_a,even_neighbor
from witnesses import rm_one
from search_codes import FastLattice,exact_glue

ROOT=Path(__file__).resolve().parents[1]


def refine_root_obstruction(out):
    """Apply K11 to the restricted image <-1,s_alpha,s_beta>.

    The toral kernel is unchanged on restriction; additional image
    generators do not weaken the two independent linear toral costs.
    """
    for rec in out['records']:
        if rec['screen']['excluded'] or not rec['seed'].startswith('E8_power_'):continue
        model=rec['lattice'];n=model['n'];B=sp.Matrix([[sp.Rational(x) for x in row] for row in model['B']])
        G=sp.Matrix(model['G']);basis=echelon(rec['masks'])
        assert reduce((1<<n)-1,basis)==0 and reduce(1,basis)==0 and reduce(1<<8,basis)==0
        roots=[]
        for j in [0,8]:
            v=sp.zeros(1,n);v[j]=2;a=v*B.inv()
            assert all(x.q==1 for x in a) and (a*G*a.T)[0]==2
            roots.append(a)
        assert (roots[0]*G*roots[1].T)[0]==0
        independent=rank([pack(x) for x in roots])==2
        rec['root_obstruction']={'root_coordinates':[[int(x) for x in a] for a in roots],
             'independent_mod_2L':independent,'restricted_image_rank':3,
             'toral_rank_upper':n//2-2 if independent else None,
             'source':'K11 orthogonal roots and scalar negation theorem, applied to the inverse image of the rank-three image'}
        if independent:
            rec['screen']['k_upper']=min(rec['screen']['k_upper'],n//2-2)
            rec['screen']['r_upper']=rec['screen']['b']+rec['screen']['k_upper']
            rec['screen']['excluded']=rec['screen']['r_upper']<=5*n//8
        else:rec['screen']['excluded']=True
        assert rec['screen']['excluded']
    out['excluded']=sum(x['screen']['excluded'] for x in out['records'])
    out['unresolved']=sum(not x['screen']['excluded'] for x in out['records'])
    (ROOT/'results/neighbor_trials.json').write_text(json.dumps(out,indent=2)+'\n')
    print('After restricted-root obstruction:',out['excluded'],'excluded;',out['unresolved'],'unresolved',flush=True)


def main():
    rng=random.Random(9051319);E=construction_a('E8',rm_one(3),8);BW=bw()
    seeds=[]
    affine=[(1<<32)-1]+[sum(((j>>i)&1)<<j for j in range(32)) for i in range(5)]
    seeds.append((BW,affine,16))
    # Use common Euclidean scale 1/8, multiplying the E8 basis by two.
    L40=Lattice('BW32_plus_E8',sp.diag(BW.B,2*E.B),sp.Rational(1,8))
    seeds.append((L40,affine+[((1<<8)-1)<<32],16))
    for t in [4,5]:
        L=Lattice(f'E8_power_{t}',sp.diag(*[E.B for _ in range(t)]),E.scale)
        masks=[255<<(8*i) for i in range(t)]+[1,1<<8]
        seeds.append((L,masks,8))
    records=[]
    for L,masks,count in seeds:
        S=[L.sign(x) for x in masks]
        F=L.fixed_binary(S);used=set()
        for trial in range(count):
            while True:
                v=0
                for x in F:
                    if rng.getrandbits(1):v^=x
                if not v or v in used:continue
                row=sp.Matrix(1,L.n,bits(v,L.n))
                if (row*L.G*row.T)[0]%4==0:break
            used.add(v);N,T=even_neighbor(L,v)
            retained=[]
            for mask in [(1<<L.n)-1]+masks:
                if rank(retained+[mask])==len(retained):continue
                try:N.sign(mask)
                except AssertionError:continue
                retained.append(mask)
            screen=FastLattice(N).screen(retained)
            rec={'seed':L.name,'c':L.n,'trial':trial,'singular_residue':v,'masks':retained,
                 'lattice':N.serialize(),'glue':exact_glue(N,retained),'screen':screen}
            if not screen['excluded']:
                sol=N.phase_system([N.sign(x) for x in retained[1:]])
                rec['phase_system']=sol
                if not sol['consistent']:screen['excluded']=True;screen['reason']='Inconsistent full normalized phase equations'
            records.append(rec)
        print(L.name,'trials',count,'total unresolved',sum(not x['screen']['excluded'] for x in records),flush=True)
    out={'seed':9051319,'trials':len(records),'excluded':sum(x['screen']['excluded'] for x in records),
         'unresolved':sum(not x['screen']['excluded'] for x in records),'records':records}
    refine_root_obstruction(out)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--refine',action='store_true');args=parser.parse_args()
    if args.refine:refine_root_obstruction(json.loads((ROOT/'results/neighbor_trials.json').read_text()))
    else:main()
