"""Certification of the summed diagonal inequalities. No approximations."""
import measure
measure.begin()
from r4_score import Q,words,rows,bad,prepare,certify,psd,D,p,P,product

def verify(weights,denom,target,tab=rows):
    assert min(map(sum,zip(*weights[::2])))>=target
    assert min(map(sum,zip(*weights[1::2])))>=target
    assert sum(max(0,*row) for row in weights)<=denom
    f=[tuple(Q(x,denom) for x in row) for row in weights]
    tabs=prepare(tab)
    assert certify(tabs,f)==None
    # Independent Schur complement with V on invalid words only.
    nonzero=0
    for a in words:
        data=tab(a,True)
        A=[[P() for j in range(8)] for i in range(8)]
        for y,r in data.items():
            bc=[j for j in range(6) if bad(a,y,j)]
            if not bc:continue
            nonzero+=int(any(r))
            score=sum(f[j][((a[j],y[j],y[j-1]).index(1)+j//2)%3] for j in bc)
            assert score<=1
            if score==1:assert not any(r)
            else:
                for i,s in enumerate(r):
                    for k,z in enumerate(r): A[i][k]+=((s*z)%p)/(1-score)
        assert psd([[((D if i==j else P())-z)%p for j,z in enumerate(row)] for i,row in enumerate(A)])
    print('weights',weights,'denominator',denom,'minimum',target,'exteriors',len(tabs),
          'nonzero invalid rows',nonzero,'both Schur tests certified')
if __name__=='__main__':
    verify([(6,6,0),(-5,)*3,(-4,-4,1),(-5,)*3,(-1,-1,0),(11,)*3],18,1)
