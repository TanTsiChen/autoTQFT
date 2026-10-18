"""Exact full phase and cubic-anomaly data at elementary d=9..16.

Refine character decompositions of the connected D4 graph lattices by
individual orthogonal-root reflections. These are actual fixed lattices,
not relaxed count points. The output retains failures or unsplit cubics.
"""
from pathlib import Path
import argparse
import json
import sympy as sp
from lattices import Lattice
from search_codes import exact_glue
from anomaly import exact_polynomial,split_cubic

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--c',type=int,default=32);parser.add_argument('--max-d',type=int,default=16)
    args=parser.parse_args();n=args.c;h=n//4
    graphs=json.loads((ROOT/'results/graph_glue.json').read_text())
    base=next(x for x in graphs if x['n']==n and x['glue']['d']==h)
    B=sp.Matrix([[sp.Rational(x) for x in row] for row in base['B']])
    R=sp.diag(*[sp.Matrix([[1,1,0,0],[1,-1,0,0],[0,0,1,1],[0,0,1,-1]]) for _ in range(h)])
    L=Lattice(f'D4graph_c{n}_root_frame',B*R.inv(),sp.Rational(2))
    results=[]
    for d in range(h+1,args.max_d+1):
        count=d-h
        masks=[(1<<n)-1]+[15<<(4*i) for i in range(h-1)]+[1<<(4*i) for i in range(count)]
        signs=[L.sign(x) for x in masks]
        sol=L.phase_system(signs[1:])
        rec={'c':n,'d':d,'masks':masks,'glue':exact_glue(L,masks),'phase_system':sol}
        assert rec['glue']['d']==d
        if sol['consistent']:
            F=L.fixed_binary(signs)
            phases=[[0]*n]+sol['generator_phases']
            print('c',n,'d',d,'phase quotient',sol['section_quotient_dimension'],'computing anomaly',flush=True)
            poly,checks=exact_polynomial(L,masks,phases,F)
            decomp=split_cubic(poly,len(masks)+len(F))
            rec.update({'toral_basis':F,'anomaly_polynomial':poly,'coefficient_checks':checks,'cubic_analysis':decomp})
            print('c',n,'d',d,'analysis',{k:v for k,v in decomp.items() if not isinstance(v,list)},flush=True)
        results.append(rec)
        (ROOT/'results'/f'refined_glue_c{n}.json').write_text(json.dumps({'lattice':L.serialize(),'records':results},indent=2)+'\n')


if __name__=='__main__':main()
