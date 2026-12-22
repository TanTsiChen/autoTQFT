"""Read the supplied hardware lists, with no builder imports. Test physical Clifford
words before extracting the two matter graphs and the CSS code, then audit all arms."""
import budget,json
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path

def multiply(a,b):
    i,s=a;j,t=b
    return ((i+j+2*sum(x>y for x in s for y in t))%4,s^t)
I=(0,frozenset())
def word(k,*labels):
    v=(k,frozenset())
    for a in labels:v=multiply(v,(0,{a}))
    return v
def fold(seq):
    a=I
    for b in seq:a=multiply(a,b)
    return a
D=word(1,*range(1,7))
def same(A,B):
    return A==B or A==multiply(B,D)
def neg(A):return multiply(word(2),A)
def rank(v):
    piv={}
    for x in v:
        while x:
            j=x.bit_length()-1
            if j not in piv:
                piv[j]=x
                break
            x^=piv[j]
    return len(piv)
# Simultaneous read error bounds. Each bound is dimensionless.
tau=F(1,16)
o,e,err=F(3,32),F(3,256),F(3,250)
assert tau**2*2 < o**2*(1-(4*tau)**2/2)**2
assert 4*tau*o/2==e and o*o+e*e<F(1,100)
alpha=F(3,2)
eps=F(9,1000)
assert alpha*tau*o<eps
assert 2*tau*(alpha*eps+4*e)+2*o*e+2*alpha*tau/100 < err
# exp(1) < 11/4 by the geometric tail beyond 1/4!.
assert 1+1+F(1,2)+F(1,6)+F(1,24)*F(5,4)<F(11,4)
gain=F(49,50)
assert F(1,22)-err>F(1,32)
assert (F(1,44)-err)*gain>F(1,128)
assert 4*gain*F(1,32)**3>F(11,32*4096)
assert F(11,8*64)<gain
print('read error <',err,'direct gain >',gain,'single gain covers 1/32, paired coordinates cover 1/128 after attenuation')

for model in (165,168):
    raw=json.loads(Path('results/r10/d%d.json'%model).read_text())
    assert F(raw['J/E'])==F(1,4096 if model==168 else 64)
    table={}
    for kind,R in raw['bilinears'].items():
        for k,pair in R.items():
            assert len(pair)==len(set(pair))==2 and set(pair)<=set(range(1,7))
            a=table[kind,k]=word(1,*pair)
            assert multiply(a,a)==I and multiply(a,D)==multiply(D,a)
            assert any(multiply(a,word(1,*b))==neg(multiply(word(1,*b),a)) for b in combinations(range(1,7),2))
        assert len(set(raw['probes'][kind]))==len(raw['probes'][kind])<=4
    def T(k):return table['T',k]
    if model==168:
        for a in 'XZ':
            assert same(multiply(T(a+'L'),T(a+'R')),T(2*a))
        for s,t in product('LR',repeat=2):
            l,r=T('X'+s),T('Z'+t)
            assert (multiply(l,r)==neg(multiply(r,l)))==(s==t)
    terms={};edges={};rings=[]
    for item in raw['terms']:
        a=item['ports']
        assert len({tuple(x[:3]) for x in a})==len(a)
        keys=tuple(sorted(map(tuple,a)))
        assert keys not in terms
        terms[keys]=item['k']
        for k,x,y,u in a:assert (k,u) in table
        assert a[0][:3]==['C',0,0]
        if len(a)==1:
            assert table['C',a[0][3]]==word(1,5,6) and item['k']==('g' if model==168 else 'rhoJ')
        elif len(a)==2:
            u,v=[raw['bilinears'][k][p] for k,x,y,p in a]
            # -P_i P_j = +i u c_i c_j on a positive bond.
            assert u[0:1]+v[0:1]==([1,2] if a[1][1]==2 else [3,4])
            assert u[1] in [5,6] and v[1] in [5,6]
            edges[tuple(a[1][1:3]),u[1]-5,v[1]-5]={'-J':2,'-J/2':1,'J/2':-1}[item['k']]
        else:
            assert len(a)==4 and item['k']=='g' and a[0][-1]=='q'
            assert all(k=='T' for k,_,_,_ in a[1:])
            rings.append(a[1:])
    assert edges=={((2,0),0,1):2,((0,1),0,0):1,((0,1),0,1):1,((0,1),1,0):-1,((0,1),1,1):-1}
    # Unit and SOC coefficients of 2T. Check two internal reflections and positivity.
    import sympy as S
    A=S.Matrix([[0,1],[-1,0]])
    M=[S.Matrix(2,2,lambda i,j:S.Rational(edges.get((step,i,j),0),2)) for step in [(2,0),(0,1)]]
    for R,H,G in [(S.Matrix([[0,1],[1,0]]),*M),(S.diag(1,-1),*reversed(M))]:
        assert R*A*R==-A and R*H.T*R==H and R*G*R==-G
        assert H-H.T==A and H+H.T==R and H*H==S.zeros(2)
        for B in (H*R,H.T*R):assert B==B.T and B*B==B and B.trace()==1
    # Horizontal step components. Compute sign of the product of all physical parities.
    cells=set(product(range(8),range(4)))
    def move(p,x,y):return ((p[0]+x)%8,(p[1]+y)%4)
    unseen=set(cells);components=[]
    while unseen:
        U={min(unseen)}
        while True:
            V=U|{move(p,*e) for p in U for e,_,_ in edges}
            if U==V:break
            U=V
        unseen-=U;components.append(U)
        def g(p,j):return 6*(p[0]*4+p[1])+j
        d=fold(word(1,*(g(p,i) for i in range(6))) for p in U)
        ux=fold(word(1,g(p,0),g(move(p,2,0),1)) for p in U)
        uy=fold(word(1,g(p,2),g(move(p,0,1),3)) for p in U)
        pf=fold(word(3,g(p,4),g(p,5)) for p in U)
        assert d==fold([ux,uy,pf])
    assert list(map(len,components))==[16,16]
    assert sum(-a*b for a,b in product([1,-1],repeat=2) if F(5,8)+a+b>0)==1
    if model==168:
        # Logical support from the actual ring. Compare to binary gradients on positively
        # oriented edges, placing L,R at the END of the respective e,f edge.
        def bit(p,k):return 1<<(2*(4*p[0]+p[1])+int(k=='R'))
        rows=Counter()
        for p in cells:
            for r in rings:
                axes={a[0] for *_,a in r}
                assert len(axes)==1
                bits=0
                for _,x,y,a in r:
                    for k in ('LR' if len(a)==2 and a[0]==a[1] else a[1]):bits^=bit(move(p,x,y),k)
                rows[axes.pop(),bits]+=1
        xchecks=[];zchecks=[]
        for p in cells:
            both=bit(p,'L')|bit(p,'R')
            xchecks.append(both|bit(move(p,1,0),'L')|bit(move(p,0,1),'R'))
            zchecks.append(both|bit(move(p,0,-1),'L')|bit(move(p,-1,0),'R'))
        assert all(rows['X',m]==2 for m in xchecks) and all(rows['Z',m]==1 for m in zchecks)
        assert len(rows)==64 and rank(xchecks)==rank(zchecks)==31
        assert all((a&b).bit_count()%2==0 for a in xchecks for b in zchecks)
        assert len(rings)==3
        for p in [(0,0),(1,0)]:
            labs=[(move(p,x,y),a) for r in rings for _,x,y,a in r[:1]]
            assert set(labs)=={(p,'XX'),(p,'ZZ'),(move(p,1,0),'XX')}
        print('32 cells, X and Z ranks 31+31, commute. Every X enters two opposite components.')
    # Reconstruct formal sine identity. Coefficients for odd subsets are the signed
    # winding products, including (-1)^((d-1)/2). Lower terms must vanish identically.
    recovered={};count=Counter()
    blocks=defaultdict(list)
    for a in raw['sine_arms']:
        src=tuple(a['source']);inputs=a['flux']
        assert a['sign'] in (-1,1)
        for s,knob,p in inputs:
            assert s in (-1,1)
            if p:assert p[3] in raw['probes'][p[0]]
        blocks[src,tuple((k,tuple(p) if p else None) for _,k,p in inputs)].append((a['sign'],[i[0] for i in inputs]))
    def put(a,k):
        key=tuple(sorted(a))
        assert key not in recovered
        recovered[key]=k
    for (src,ports),v in blocks.items():
        if len(ports)==3:
            for k in [1,3]:
                for J in combinations(range(3),k):
                    coeff=sum(t*S.prod(s[j] for j in J) for t,s in v)*(-1)**(k//2)
                    assert coeff==(4 if k==3 else 0)
            assert len(v)==4 and ports[0][0]=='rQ'
            assert [k for k,p in ports[1:]]==[p[3] for k,p in ports[1:]]
            put([src]+[p for _,p in ports],'g')
        else:
            sign,wind=v[0]
            assert len(v)==1 and wind==[1]*len(ports)
            if len(ports)==2:
                assert len(set(k for k,p in ports))==2
                for k,p in ports:put([src,p],'-J/2' if sign<0 else 'J/2')
            elif ports[0][1]:
                assert sign==-1
                put([src,ports[0][1]],'-J')
            else:
                assert sign==1
                put([src],'g' if model==168 else 'rhoJ')
    assert terms==recovered
    a=sum(map(len,raw['probes'].values()));b=len(raw['sine_arms'])
    assert (a,b)==((3,4) if model==165 else (8,16))
    print('D%d literal terms %d, independent parity constraints on 2 sheets, probes %d direct arms %d links %d'%(model,len(terms),a,b,a+b))
