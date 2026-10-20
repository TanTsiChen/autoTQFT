"""Full split/cross semispin proof arithmetic; see round6_semispin.tex.

The inherited master code inequality and VOA/group reductions are mathematical
inputs. Finite case arithmetic is exported, not substituted for those inputs.
"""
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def product_profiles(N):
    rows = []
    for s in range(N.bit_length()):
        for eps in (0, 1):
            d = 2**(s+eps)
            if d == 1 or N % d:
                continue
            loss = 2*s+eps
            if d == 2:
                bound, method = loss+N//4-1, 'hyperbolic quotient absorption'
            elif d == 4 and N == 32:
                bound, method = loss+N//4-2, 'linear spectator master bound'
            else:
                bound, method = loss+N//d-1, 'ordinary quotient projection'
            assert bound <= 5*N//16
            rows.append(dict(s=s, epsilon=eps, d=d, rank_cost=bound, method=method))
    return rows


def block_quadratic(N, d):
    m = N//d
    if d == 2:
        assert m % 8 == 4
        return dict(dimension=m-1, polar_rank=m-2, radical_linear=False, arf=1)
    return dict(dimension=m, polar_rank=0, radical_linear=d == 4, arf=0)


def combined_index(q1, q2):
    dim = q1['dimension']+q2['dimension']
    half = (q1['polar_rank']+q2['polar_rank'])//2
    delta = 1 if q1['radical_linear'] or q2['radical_linear'] else q1['arf']^q2['arf']
    return dim-half-delta


def crossed(c, k):
    A, B, T = 2*k, 2*(c-k), 5*c//8
    rows = []
    for da, db in product((2, 4, 8), repeat=2):
        q1, q2 = block_quadratic(A, da), block_quadratic(B, db)
        w = combined_index(q1, q2)
        bound = 2*((da.bit_length()-1)+(db.bit_length()-1))+w-2
        assert bound <= T
        rows.append(dict(case='independent', d1=da, d2=db, index=w, bound=bound))
    for d in (2, 4, 8):
        w = combined_index(block_quadratic(A,d), block_quadratic(B,d))
        bound = 2*(d.bit_length()-1)+w-1
        assert bound <= T
        rows.append(dict(case='equal_nonzero', d1=d, d2=d, index=w, bound=bound))
    for label, X, Y in [('first_only', A, B), ('second_only', B, A)]:
        for d in (2, 4, 8):
            bound = (X//4+2 if d in (2,4) else X//8+5)+5*Y//16
            assert bound <= T
            rows.append(dict(case=label, d=d, bound=bound,
                             master_linear_refinement=d == 4))
    exchange = None
    if A == B:
        exchange = max([A//2+2]+[r['bound']+1 for r in rows if r['case']=='equal_nonzero'])
        assert exchange <= T
    return dict(c=c, support=k, N1=A, N2=B, all_sign_bound=T,
                profiles=rows, exchange_bound=exchange, full_rank_upper=T)


def discriminant():
    # Bits: v=1, s=2, c=3. Pairing is the symplectic form.
    def pair(x,y):
        return ((x&1)*((y>>1)&1)+((x>>1)&1)*(y&1))%2
    H = {(0,0),(2,1),(1,2),(3,3)}
    annihilator = [(x,y) for x,y in product(range(4), repeat=2)
                   if all((pair(x,a)+pair(y,b))%2==0 for a,b in H)]
    assert set(annihilator)==H
    flip = (0,1,3,2)
    preserving = []
    for f,g in product((0,1), repeat=2):
        image = {(flip[x] if f else x,flip[y] if g else y) for x,y in H}
        if image == H: preserving.append([f,g])
    assert preserving == [[0,0]]
    assert {(y,x) for x,y in H} == H
    return dict(glue=sorted(H), annihilator=annihilator,
                diagram_flips_preserving_glue=preserving, exchange_preserves_glue=True)


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    old=json.loads((ROOT/'results/neighbours_round5.json').read_text())
    records=[]
    cross=[]
    for row in old['D_inner_classes']:
        if row['status']=='excluded': continue
        c,k=row['c'],row['support']
        kind='split' if k%8==0 else 'crossed'
        if kind=='crossed': cross.append(crossed(c,k))
        records.append(dict(class_id=f'D{c}:k{k}', c=c, base_rank=5*c//8,
                            target=row['target'], kind=kind, gain_bound=0,
                            full_rank_exact=5*c//8, verdict='excluded: exact rank',
                            certificate=f'round6_semispin.tex: roundsix{ "split" if kind=="split" else "cross" }'))
    assert len(records)==22
    assert sum(r['kind']=='split' for r in records)==12
    assert len(cross)==10
    ordinary=[]
    for N in range(32,129,16):
        vals=[N//2]
        for s in range(N.bit_length()):
            for eps in (0,1):
                d=2**(s+eps)
                if d==1 or N%d: continue
                b=2*s+eps+(N//2-1 if d==2 else N//d)
                vals.append(b)
        assert max(vals)<=N//2+1
        for v in range(1,5): assert N//2+1+v<=5*N*2**v//16
        ordinary.append(dict(N=N, compression_bound=max(vals), safe_bound=N//2+1))
    sources=['inputs/COMBINATORIAL_CORE.md','inputs/K10_REPORT.tex',
             'inputs/K11_REPORT.tex','results/neighbours_round5.json','round6_semispin.tex']
    out=dict(status='PASS finite arithmetic; proof dependencies explicit',
             new_exact_classes=22, records=sorted(records,key=lambda r:(-r['c'],r['class_id'])),
             product_profiles={str(N):product_profiles(N) for N in range(32,129,16)},
             ordinary_profiles=ordinary, crossed_profiles=cross, discriminant=discriminant(),
             source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources})
    (ROOT/'results/semispin_round6.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PASS: 22 semispin classes; 12 split, 10 crossed; all full ranks exact')


if __name__=='__main__': main()
