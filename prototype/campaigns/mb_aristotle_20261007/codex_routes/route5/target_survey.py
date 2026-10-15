"""Explicitly bounded, non-exhaustive selection of the large target branches."""
import argparse
import json
from pathlib import Path

from izumi_experiment import Branch, run_branch, trivial_branch


def from_blocks(n,blocks,epsilon=1,beta=1,refinement=0):
    charges,roots,bars,signs = [],[],[],[]
    for q,c,size in blocks:
        off=len(charges)
        if size==1:
            charges.append(q); roots.append(c); bars.append(off); signs.append(1)
        else:
            charges.extend((q,(-q)%n)); roots.extend((c,c))
            bars.extend((off+1,off)); signs.extend((1,epsilon))
    return Branch(n,tuple(charges),tuple(roots),tuple(bars),tuple(signs),epsilon,beta,refinement)


def selected(case):
    if case=='5_8':
        blocks=[(1,0,2),(1,1,2),(2,0,2),(2,1,2)]
        for beta,epsilon in [(1,1),(2,1),(1,-1),(2,-1)]:
            yield from_blocks(5,blocks,epsilon,beta)
        yield from_blocks(5,[(0,0,1),(0,1,1),(1,0,2),(1,1,2),(2,0,2)])
    elif case=='5_6':
        for beta in (1,2):
            yield from_blocks(5,[(0,0,1),(0,1,1),(1,0,2),(2,0,2)],beta=beta)
            yield from_blocks(5,[(1,0,2),(1,1,2),(2,0,2)],epsilon=-1,beta=beta)
    elif case=='6_4':
        for refinement in (0,1):
            for root in (0,1,2):
                if refinement or root:
                    yield trivial_branch(6,4,root,refinement=refinement)
            yield from_blocks(6,[(0,0,1),(3,0,1),(1,0,2)],refinement=refinement)
            yield from_blocks(6,[(1,0,2),(2,0,2)],refinement=refinement)
            yield from_blocks(6,[(0,0,2),(1,0,2)],epsilon=-1,refinement=refinement)
    elif case=='5_3':
        for root in (0,1,2):
            yield trivial_branch(5,3,root)
        yield from_blocks(5,[(0,0,1),(1,0,2)])
    elif case=='6_4_survivors':
        for refinement in (0,1):
            yield from_blocks(6,[(0,0,1),(0,0,1),(2,0,2)],refinement=refinement)
            yield from_blocks(6,[(0,0,1),(0,1,1),(2,1,2)],refinement=refinement)
            yield from_blocks(6,[(0,0,1),(0,0,1),(3,0,1),(3,0,1)],refinement=refinement)
            yield from_blocks(6,[(0,0,1),(0,1,1),(3,0,1),(3,1,1)],refinement=refinement)
            yield from_blocks(6,[(0,0,2),(2,0,2)],epsilon=-1,refinement=refinement)
            yield from_blocks(6,[(0,0,2),(3,1,2)],epsilon=-1,refinement=refinement)
    elif case=='3_4':
        for root in (0,1,2):
            yield trivial_branch(3,4,root)
        yield from_blocks(3,[(0,0,1),(0,1,1),(1,0,2)])
    else:
        raise ValueError(case)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=['5_8','5_6','6_4','6_4_survivors','5_3','3_4'])
    parser.add_argument('--starts',type=int,default=8)
    parser.add_argument('--max-nfev',type=int,default=160)
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    out=Path('results/targets_'+args.case)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'search.jsonl').open('w') as file:
        for j,br in enumerate(selected(args.case)):
            if args.limit is not None and j>=args.limit: break
            print('starting '+br.label(),flush=True)
            r=run_branch(br,args.starts,246810+j,args.max_nfev,out)
            file.write(json.dumps(r)+'\n');file.flush()
            print(json.dumps({'label':br.label(),'dim':r['affine_real_dim'],'seconds':r['seconds'],
                'gram_l2':min((s['gram_l2'] for s in r['starts']),default=None),
                'p10':r.get('best',{}).get('p10'),'status':r['status']}),flush=True)


if __name__=='__main__':
    main()
