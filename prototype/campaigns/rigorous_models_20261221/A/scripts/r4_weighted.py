"""Nonuniform fork and transfer estimates. All constants rational, no eigenvalue test."""
from r4_gap import cost,Q,Path,json
from r4_planes import check,Z,ii
import measure
if __name__=='__main__':measure.begin()
def wall(N,special,stem,normalized):
    p=list(range(-1,5))
    w=[Q(1)]
    R=[Q(1)]
    for v in stem:
        w.append(w[-1]/v)
        R.append(1+Q(1,v*v) if normalized else Q(1))
    for i in range(1,N+1):
        a=len(p)
        x,b=(32,10) if i in special else (8,5)
        if i<N:
            p.extend(a+j for j in (-1,0,1,1,1,4,4,3))
            R.extend([2,2,x,b,2,x,b,2])
        else:
            p.extend([a-1,a,a])
            R.extend([2,x,b])
    if not normalized:R[6:]=[Q(y,2) for y in R[6:]]
    M=len(p)
    w.extend([w[-1]]*(M-len(w)))
    d=cost(p,w,[5,M-1],18,[[0,1]],(1,3,5),resistance=R)
    assert 2*sum(d['tail'])<1
    assert d['bound']>=6
    d['R']=R
    return d
def bounds():
    old=(3,3,3,3,1)
    return {'A64':wall(35,(),old,False),'A70':wall(35,(),old,True),
            'A74':wall(31,(4,11,18,25),(4,4,3,1,1),True)}
if __name__=='__main__':
    # 1/2 (r*r + ||s-Dr||^2) - |s|^2/5 >= (1/2 - 1/3)|r|^2
    assert Q(1,2)-Q(1,3)>=Q(1,8)
    for t,d in check(ii,Z(1),-ii,-ii)[1]:
        # The diagonal x-entry is 1/2 when the target equation does not
        # use x and 1 otherwise. Both alternatives checked by r4_switch.
        assert t/d<=14
    b=bounds()
    for name,v in b.items():
        print(name,'n',v['n'],'raw',2*sum(v['tail']),'beta',v['beta'],'d',*[str(y) for y in v['d']],'bound',v['bound'])
    Path('results/r4_weighted.json').write_text(json.dumps(b,indent=2,default=str)+'\n')
