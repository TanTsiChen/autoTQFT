"""Classical support and transport closure in small wall candidates."""
import measure
from itertools import product,combinations
measure.begin()
def unpack(rule):return list(map(int,rule.split()[0])),*rule.split()[1:]
def move(w,r):
    I,a,b=unpack(r)
    d=''.join(w[i] for i in I)
    if d in (a,b):
        u=list(w)
        for i,j in zip(I,b if d==a else a):u[i]=j
        return ''.join(u)
def audit(W,rules):
    n=len(next(iter(W)))
    def allowed(w):return all(any((v[i],v[j])==(w[i],w[j]) for v in W) for i,j in combinations(range(n),2))
    rules=rules+['2 1 2']
    # test intended edge actions
    for w in W:
        for r in rules:
            v=move(w,r)
            assert not v or v in W,(w,r,v)
    rest=set(''.join(w) for w in product('012',repeat=n) if allowed(w))-set(W)
    print('extras',sorted(rest))
    while rest:
        new={w for w in rest if all(not move(w,r) or move(w,r) in rest for r in rules)}
        if rest==new:break
        rest=new
    assert len(rest)==9
    print('survive',sorted(rest))
# p q s n t
audit(['01000','21000','11100','11200','02100','02200','12000','10010','00110','00210','10020','10001','10002'],
    ['02 20 11','12 12 20','01 11 02','13 20 01','03 11 12','34 20 01'])
