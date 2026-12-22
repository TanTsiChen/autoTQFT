"""Independent Clifford reduction and literal star commutators, no many-body matrices."""
import budget,json
from pathlib import Path
from itertools import product,combinations
from collections import Counter
rows=json.loads(Path('results/r11/d187.json').read_text())['rows']
# binary symplectic bits with raw Z after X and powers of i
def times(a,b):
    x,z,r=a; y,w,s=b
    return x^y,z^w,(r+s+2*(z&y).bit_count())%4
def mul(*factors):
    v=(0,0,0)
    for a in factors:v=times(v,a)
    return v
def cliff(*s):
    # abstract Gamma product represented by a sorted set of occupied indices
    w=d=0
    for i in s:
        d+=2*(w>>i).bit_count()
        w^=1<<(i-1)
    return w,d%4
def normal(w,d):
    if w&32:
        # multiply on right by i gamma1 ... gamma6 = 1
        other,h=cliff(*[i+1 for i in range(6) if w>>i&1],*range(1,7))
        return other,(h+d+1)%4
    return w,d%4
def red(letters,phase):
    w,r=cliff(*letters)
    return normal(w,r+phase)
# decode using -i (23),(31),(12) etc. for each spin.
states={}
for a,b in product(range(4),repeat=2):
    seq=[];x=z=phase=0
    for j,s in enumerate([a,b]):
        if s:
            seq.extend(3*j+i for i in ((2,3),(3,1),(1,2))[s-1])
            phase-=1
            if s in [1,2]:x|=1<<j
            if s in [2,3]:z|=1<<j
    w,r=red(seq,phase)
    assert w not in states
    states[w]=(x,z,((x&z).bit_count()-r)%4)
def read(code):
    w,r=red([int(i) for i in code],1)
    x,z,d=states[w]
    return x,z,(d+r)%4
assert read('41')==(3,0,0) and read('21')==(0,1,0) and read('54')==(0,2,0)
assert read('65')==(2,0,0) and read('32')==(1,0,0)
assert len({read(k)[:2] for k in map(''.join,combinations('123456',2))})==15
def add(table,op,w):
    x,z,r=op
    key=x,z
    r=(r-(x&z).bit_count())%4
    assert r%2==0
    q=table.get(key,0)+w*(-1 if r else 1)
    if q:table[key]=q
    else:table.pop(key,None)
def check_swap():
    t={}
    add(t,(0,0,0),1)
    for k in ('41','52','63'):add(t,read(k),1)
    for b in range(4):
        f=[0]*4
        for (x,z),r in t.items():f[b^x]+=r*(-1)**((b&z).bit_count()+(x&z).bit_count()//2)
        assert f==[2*int(i==((b%2)*2+b//2)) for i in range(4)]
check_swap()
def loc(box,x,y):
    return 2*('ABOI'.index(box)+4*((x%4)+4*(y%4)))
def at(box,x,y,k):
    t=loc(box,x,y)
    u,v,w=read(k)
    return (u<<t,v<<t,w)
def op(row,i=0,j=0):
    return mul(*(at(b,i+x,j+y,k) for b,x,y,k in row['ports']))
def literal(group,i=0,j=0):
    t={}
    for r in group:add(t,op(r,i,j),r['k'] if type(r['k'])==int else 1)
    assert len(t)==len(group)
    return t
def get(f):return [r for r in rows if r['family']==f]
assert len(rows)==84 and Counter(len(r['ports']) for r in rows)=={1:2,2:35,4:47}
assert set(r['k'] for r in rows)=={1,-1,'mJ','-D'}
for r in rows:
    assert len({tuple(u[:3]) for u in r['ports']})==len(r['ports'])
    assert all(len(k)==2 and 1<=int(k[0])<=6 and 1<=int(k[1])<=6 and k[0]!=k[1] for *_,k in r['ports'])
    assert (r['k']=='-D')==(r['family']=='midpoint')
    assert (r['k']=='mJ')==(r['family']=='field')
    if len(r['ports'])==4:assert abs(r['k'])==1
assert len(literal(rows))==len(rows)
def perm(u,changes):
    def flip(v):
        for a,b in changes:
            if ((v>>a)^(v>>b))&1:v^=(1<<a)|(1<<b)
        return v
    x,z,s=u
    return flip(x),flip(z),s
def mat(a,k,i=0,j=0):
    b='AB'[a];r=loc(b,i,j)
    return perm(at(b,i,j,k),[(r,r+1)] if a else [])
def swap(i,j,method='native'):
    s=loc('A',i,j)
    pairs=[(s,s+3),(s+1,s+2)]
    if method=='bare':pairs=[(s,s+2),(s+1,s+3)]
    if method=='partial':pairs=pairs[:1]
    t={}
    for letters in product(range(4),repeat=len(pairs)):
        v=[]
        for (h,k),a in zip(pairs,letters):
            for q in (h,k):
                v.append(((1<<q) if a in (1,2) else 0,(1<<q) if a in (2,3) else 0,int(a==2)))
        add(t,mul(*v,at('O',i,j,'41'),at('I',i,j,'41')),-1)
    return t
star=literal(get('star'))
assert star==swap(0,0)
assert len(star)==16
def multiply(t,u):
    v=Counter()
    for (x,z),a in t.items():
        for (y,w),b in u.items():v[x^y,z^w,((x&z).bit_count()+(y&w).bit_count())%2]+=(-1)**(((x&z).bit_count()+(y&w).bit_count())//2)*a*b*(-1)**((z&y).bit_count())
    return {k:c for k,c in v.items() if c}
def comm(t,u):return multiply(t,u)==multiply(u,t)
assert multiply(star,star)=={(0,0,0):16}
# recover a routed transport by projecting the two endpoint bits independently
def routing(u,s):
    x,y=[(1,0),(0,1)][u]
    kw=('21','54')[u]
    z=mul(at('O',0,0,kw),at('I',x,y,kw))
    t={}
    for r in get('xy'[u]):
        v=op(r)
        if len(r['ports'])==4:v=mul(v,z)
        add(t,v,r['k']*(s if len(r['ports'])==4 else 1))
    expect={}
    # physical b1,b2 line rotation, then the two independent matter angles
    H=[[(1,1),(2,1)],[(2,1),(1,-1)],[(3,1)],[(4,1)]]
    V=[[(5,1)],[(6,1)],[(5,1),(6,-1)],[(5,1),(6,1)]]
    def port(r,a,i,j):
        return [(mat(a,str(b)+str(c),i,j),l*h) for (b,l),(c,h) in product(H[r],V[r])]
    for a in (0,1):
        for (v,l),(w,h) in product(port(2*u,a,0,0),port(2*u+1,a^(s<0),x,y)):
            add(expect,mul(v,w),-2*l*h)
    assert t==expect and len(t)==8
for u,s in product(range(2),[-1,1]):routing(u,s)
field={}
for a in range(2):add(field,mat(a,'56'),1)
assert field==literal(get('field'))
for i,(x,y) in enumerate(((1,0),(0,1))):
    f=('32','65')[i]
    assert op(get('midpoint')[i])==mul(at('O',0,0,f),at('I',x,y,f))
# Exact universal incidences: all translations of one star against each group, and vice versa.
groups=[get(f) for f in ['x','y','field','star']]+[[r] for r in get('midpoint')]
for i,j in product(range(4),repeat=2):
    for group in groups:
        h=literal(group,i,j)
        for g in groups[-3:]:assert comm(literal(g),h)
print('84 distinct contacts, 2 fields, 35 pairs, 47 individual four-parity rings in units J/4.')
print('Clifford quotient, both W matrices, mirrored spin pairs, full interchange, field and both routing signs verified.')
print('G^2=1. Every star and midpoint commutes with all translated energy groups on 4x4 by translation.')
bare=literal([r for r in get('star') if len(r['ports'])==2])
trunc=literal([r for r in get('star') if len(r['ports'])==4])
half={}
add(half,at('O',0,0,'32'),1)
for key,g in [('bare flips',bare),('no identity',trunc),('partial swap',swap(0,0,'partial')),
              ('wrong port orientation',swap(0,0,'bare')),('single half flip',half)]:
    assert not comm(g,literal(get('x'))),key
    print('adverse control fails x',key)
# The gauge block's traceless matter flattening is a signed permutation.
pick=[(x%4,z%4,(x//4)%4,(z//4)%4) for x,z in trunc]
assert len(set(t[:2] for t in pick))==len(set(t[2:] for t in pick))==15
print('rank of the 15x15 traceless exchange tensor = 15')
