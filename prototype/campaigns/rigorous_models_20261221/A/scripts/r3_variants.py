"""Translate the emitted bond list to the rational phase convention.
Also write the short-reservation and sparse number versions.
Verify incidence penalties on all possible one-particle mismatch sectors."""
import measure
measure.begin()
from r3_terms import *
from flint import fmpq
from fractions import Fraction as Q

def phase(entry):
    # File convention 'matrix' is the actual forward coefficient INCLUDING the minus.
    if entry['kind']!='hop':return entry
    new={}
    for k,(a,b) in entry.pop('D').items():
        z=Z(Poly([fmpq(x) for x in a]),Poly([fmpq(x) for x in b]))
        x=z*(-1-ii)/2
        assert x*2==z*(-1-ii)
        if x:new[k]=x.raw()
    entry.update(kind='forward',matrix=new)
    return entry

def density(f,*items):
    return dict(kind='density',support=[s for s,ls in items],factor=str(f),levels=[ls for s,ls in items])
def reserve47():
    out=[]
    for role,end in enumerate([1,2,4],1):
        t=('t'+str(role),[role])
        c=('c'+str(end//3),[end])
        out.extend((density(1,('c0',[0]),t),density(1,c),density(-1,c,t)))
    return out
def number(clock,sparse):
    site=[('c'+str(j),v) for j,v in enumerate(clock)]
    if sparse:
        assert len(clock)==19
        blocks=[[0],[1]]+[list(range(j,j+3)) for j in range(2,17,3)]+[[17,18]]
        assert sum(blocks,[])==list(range(19))
        marks=[b[len(b)//2] for b in blocks]
        pairs=[p for b in blocks+[marks] for p in combinations(b,2)]
        assert len(set(pairs))==len(pairs)==44
        mu,weight=Q(1,48),1
    else:
        pairs=list(combinations(range(len(site)),2))
        mu,weight=Q(1),2
    return [dict(kind='scalar',support=[],factor=str(mu))]+[density(-mu,i) for i in site]+[
        density(weight,site[j],site[k]) for j,k in pairs]
def check(terms,clock):
    N=len(clock)*3
    tree={}
    for b in terms:
        if b['kind']=='ends':
            a,z=b['levels']
        elif b['kind'] in ['reservation','transfer']:
            a=b['joint'][0][0]
            z=b['joint'][1][0 if b['kind']=='reservation' else 1]
        elif b['kind']=='single':
            a,z=b['uv']
        else:continue
        assert z not in tree
        tree[z]=a
    assert len(tree)==N-1
    def level_cost(s,owner):
        labels={'c'+str(j):s if s in g else -1 for j,g in enumerate(clock)}
        labels.update({'t'+str(j):j*owner[j-1] for j in (1,2,3)})
        return sum(Q(b['factor']) for b in terms if b['kind'] in ('density','scalar') and
                   all(labels[i] in v for i,v in zip(b['support'],b.get('levels',[]))))
    # Check the emitted diagonal, including zero number for one particle.
    for s in range(N):
        for owner in product(range(2),repeat=3):
            y=list(owner)
            exact=sum(y) if not s else (1-y[[1,2,4].index(s)] if s in (1,2,4) else 0)
            assert level_cost(s,owner)==exact
            mismatch=tuple(o-int(s>=k) for o,k in zip(y,(1,2,4)))
            if not any(mismatch):
                assert exact==0
                continue
            r=s
            while r and not (r in (1,2,4) and not y[[1,2,4].index(r)]):
                if r in (1,2,4):y[[1,2,4].index(r)]=0
                r=tree[r]
            assert (r==0 and any(y)) or r in (1,2,4)
            assert mismatch==tuple(o-int(r>=k) for o,k in zip(y,(1,2,4)))
            assert level_cost(r,y)>=1
    return 8*N
def make(base,dest,sparse=False):
    h=json.loads(Path('results/r3_'+base+'_terms.json').read_text())
    a53=base=='a53'
    rows=number(h['clock'],sparse)+reserve47()
    for term in h['entries']:
        if term['kind'] in ('density','scalar'):continue
        if term['kind']=='reservation' and term['joint'][1][0]==4 and not a53:
            assert term['ratio']=='1/3'
            term['ratio']='1'
        rows.append(phase(term))
    h['entries']=rows
    h['choices']=[base.upper(),'A44','A47']+([] if a53 else ['A46'])+(['A48'] if sparse else [])
    h['matrix_convention']='forward includes the minus, add adjoint. Density factors are exact fractions.'
    irr=[r for r in rows if r['kind'] in ('forward','test') and any(
        len(z)>1 for p in r.get('matrix',r.get('failure',{})).values() for z in p)]
    assert len(irr)==len(h['algebraic']) and not any(t['kind']=='character' for t in rows)
    assert all(len(t['support'])<=2 for t in rows)
    tests=check(rows,h['clock'])
    pairs=set(tuple(sorted(t['support'])) for t in rows if len(t['support'])==2)
    count=Counter(tuple(sorted(i[0] for i in q)) for q in pairs)
    print(dest,'incidence tests',tests,'distinct pairs including transfers',dict(count),'total',len(pairs),'irrational',len(irr))
    Path('results/r3_'+dest+'.json').write_text(json.dumps(h,separators=(',',':'))+'\n')
if __name__=='__main__':
    make('a43','fib23')
    make('a43','fib23_sparse',True)
    make('a54_24','fib24')
    make('a54_25','fib25')
    make('a53','tetra18')
