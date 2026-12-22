"""Exact degenerate perturbation series on one oriented Z3 clock square.
The link energies are measured in units of U and each oriented hop has amplitude -t."""
import budget,json
from fractions import Fraction as Q
from itertools import product,permutations,combinations
from collections import Counter,defaultdict
from pathlib import Path
# A_i B_j weak links. First and third are X. Second and fourth are Y=X^-1 Z^-1.
edges=[(0,1),(1,2),(3,2),(0,3)]
ops=list(product(range(4),[1,-1]))
# Coefficients in Q[omega], basis 1,omega.
def inc(row,p,w):
    a,b=((1,0),(0,1),(-1,-1))[p%3]
    row[0]+=a*w;row[1]+=b*w
def word(path):
    x=[0]*8
    z=[0]*8
    phase=0
    coeff=Q(-1)  # k negative perturbations and k-1 negative resolvents
    for j,(e,s) in enumerate(path):
        a,b=edges[e]
        for t in [2*a,2*b+1]:
            if e%2==0:x[t]+=s
            else:
                phase+=int(s<0)-s*x[t]
                x[t]-=s
                z[t]-=s
        cost=sum(bool((x[i]+x[i+1])%3) for i in range(0,8,2))
        if j+1<len(path):
            if not cost:return
            coeff/=cost
        elif cost:return
    return tuple(a%3 for a in x[::2]),tuple((a-b)%3 for a,b in zip(z[::2],z[1::2])),phase%3,coeff
data={}
for k in (1,2,3,4):
    rows=defaultdict(lambda:[Q(),Q()])
    counts=Counter()
    for path in product(ops,repeat=k):
        item=word(path)
        if not item:continue
        x,z,p,w=item
        support=tuple(sorted(set(e for e,s in path)))
        if len(support)<4:
            assert not any(x+z)
            key=''.join(map(str,support))
        else:
            assert k==4
            # The positive circulation is W=Z^-1, D, Z, D^dagger. D=X^-1 Z^-1.
            if x==(0,2,0,1):
                assert z==(2,2,1,1)
                p-=1
                key='W'
            else:
                assert x==(0,1,0,2) and z==(1,1,2,2)
                p-=1  # D^dagger at slot 1 instead of 3
                key='W*'
        inc(rows[key],p,w)
        counts[key]+=1
    if k==4:
        # P V R^2 V P = 1/2 per bond. - P V R V P = 1 per bond.
        for a,b in product(range(4),repeat=2):rows[''.join(map(str,sorted(set([a,b]))))][0]+=Q(1,2)
    clean={key:tuple(map(str,w)) for key,w in sorted(rows.items())}
    print('order',k,'coefficient (1,omega)',clean,'unfolded returns',dict(counts),flush=True)
    data[k]=clean
    if k==4:
        assert rows['02']==rows['13']==[0,0] and rows['01']==rows['23'] and rows['03']==rows['12']
        total=[2*rows['0'][i]+4*rows['01'][i]+2*rows['03'][i] for i in range(2)]
        print('fourth scalar per bulk dimer',list(map(str,total)))
        data['bulk_scalar_4']=list(map(str,total))
Path('results/r10/clock.json').write_text(json.dumps(data,indent=1)+'\n')
# True integer charge transfer, arbitrary static central exchange phases.
# Reordering ratios for the four oriented edge operators sample all 3^6 choices.
pairs=list(combinations(range(4),2))
classes=Counter()
for phases in product(range(3),repeat=6):
    row=[Q(),Q()]
    for p in permutations(range(4)):
        charge=[0]*4;weight=Q(-1)
        for i in p[:-1]:
            charge[i]-=1;charge[(i+1)%4]+=1
            weight/=sum(a*a for a in charge)
        phase=sum(k for (i,j),k in zip(pairs,phases) if p.index(j)<p.index(i))
        inc(row,phase,weight)
    if phases==(0,)*6:assert row==[Q(-5,2),0]
    classes[tuple(row)]+=1
print('charge loop: commuting value -5/2, phase patterns',sum(classes.values()),
      'distinct amplitudes',len(classes),'zeros',classes[0,0])
