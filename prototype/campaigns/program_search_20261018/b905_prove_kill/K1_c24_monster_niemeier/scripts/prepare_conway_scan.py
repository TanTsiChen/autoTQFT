"""Write the exhaustive mixed-image parameter space for the C++ scanner."""
import sys,json,itertools,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import Xsp2_Co1
from gf2 import basis,reduce,combine

def subspaces(n):
    """Each binary subspace once, by its unique reduced echelon basis."""
    for mask in range(1<<n):
        pivots=[i for i in range(n) if (mask>>i)&1]
        choices=[]
        for p in pivots:
            free=[i for i in range(p) if not ((mask>>i)&1)]
            choices.append([(1<<p)^combine(v,[1<<i for i in free]) for v in range(1<<len(free))])
        yield from itertools.product(*choices)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--sylow-classes',action='store_true',help='Bypass all M24 fusion and cover all 752 S-classes.')
    args=parser.parse_args()
    prefix='conway_sylow_scan' if args.sylow_classes else 'conway_scan'
    reps=json.loads((ROOT/'results/conway_cocycles.json').read_text())['representatives']
    fusion=list(range(len(reps))) if args.sylow_classes else json.loads((ROOT/'results/mathieu_fusion.json').read_text())['representative_indices']
    cases=[];pgens={}
    for ri in fusion:
        r=reps[ri]; b=r['rank']
        if not b:continue
        for pn in r['permutation_numbers']:
            if pn not in pgens:pgens[pn]=len(pgens)
        mats=r['sign_matrices']; Dfix=r['sign_fixed_basis']
        cob=[sum((mats[i][j]^(1<<j))<<(11*i) for i in range(b)) for j in range(11)]
        for coords in subspaces(len(Dfix)):
            U=[combine(v,Dfix) for v in coords]
            known=basis(cob+[u<<(11*i) for u in U for i in range(b)])
            quotient=[]
            for v in r['H1_basis']:
                if reduce(v,known):quotient.append(v);known=basis(list(known)+[v])
            cases.append(dict(B_representative=ri,rank_B=b,sign_U=U,
                              permutation_numbers=r['permutation_numbers'],cocycle_basis=quotient))
    (ROOT/'results'/f'{prefix}_cases.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
    with (ROOT/'results'/f'{prefix}_input.txt').open('w') as f:
        print(2048,len(pgens),len(cases),file=f)
        for a in range(2048):
            print(*map(int,Xsp2_Co1('y',a).as_compressed_Co1_bitmatrix()),file=f)
        for pn in pgens:
            print(pn,*map(int,Xsp2_Co1('p',pn).as_compressed_Co1_bitmatrix()),file=f)
        for i,c in enumerate(cases):
            b=c['rank_B'];u=len(c['sign_U']);h=len(c['cocycle_basis'])
            print(i,c['B_representative'],b,u,h,*c['sign_U'],
                  *[pgens[n] for n in c['permutation_numbers']],
                  *[(v>>(11*j))&2047 for v in c['cocycle_basis'] for j in range(b)],file=f)
    stats=dict(B_classes_including_trivial=len(fusion),fusion_used=not args.sylow_classes,kernel_cases=len(cases),
               graphs_to_check=sum(1<<len(c['cocycle_basis']) for c in cases),
               maximum_quotient_cocycle_dimension=max(len(c['cocycle_basis']) for c in cases),
               subspace_counts={str(n):sum(1 for _ in subspaces(n)) for n in range(8)})
    (ROOT/'results'/f'{prefix}_preparation.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))

if __name__=='__main__':main()
