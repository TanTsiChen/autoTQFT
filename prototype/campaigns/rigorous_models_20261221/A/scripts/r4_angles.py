"""Independent positive rotations on each of the four recouplings."""
import measure
if __name__=='__main__':measure.begin()
from r4_rigid_explore import A,B,W,S,columns
from r4_patch import good
from itertools import product
from sympy import factor,sympify

def word(a):return ''.join(map(str,a))
def local(a):
    cols=[]
    for col in columns(a):
        x={b:c for b,c in col.items() if good(a,b)}
        if x:
            assert len(x)==len(col)
            cols.append(x)
    assert len(cols)==1
    return cols[0]
if __name__=='__main__':
    for n in (2,3):
        for i in range(6):
            a=tuple(int((k-i)%6<n) for k in range(6))
            col=local(a)
            print(word(a),*(word(b[i:]+b[:i])+'='+str(factor(c)) for b,c in sorted(col.items())))

def triad(t):
    states=list(product((0,1),repeat=6))
    def data(w,j):
        p,q,r,x,y,z=w
        b=[(x,y,p,p,p,p),(q,q,z,x,q,q),(r,r,r,r,y,z)][j]
        a=[(q,z,r,0,0,0),(0,0,r,y,p,0),(q,0,0,0,p,x)][j]
        rot=lambda k:k[-t:]+k[:-t] if t else k
        return rot(a),rot(b)
    states=[w for w in states if all(good(*data(w,j)) for j in range(3))]
    print('rotation',t,len(states))
    edges=[]
    for w in states:
        for j in range(3):
            a,x=data(w,j)
            col=local(a)
            for v in states:
                if v==w or v[5-j]!=w[5-j] or any(v[i]!=w[i] for i in range(3) if i!=j):continue
                b,y=data(v,j)
                assert a==b and x in col and y in col
                edges.append((w,v,j,factor(sympify(col[y])/col[x])))
    steps={states[0]:1}
    for w in sorted(states,key=lambda w:(sum(w[:3]),sum(w))):
        for left,right,j,fac in edges:
            if right!=w or left not in steps:continue
            if not all(left[i]<=right[i] for i in range(3)) or left[:3]==right[:3]:continue
            new=factor(steps[left]*fac)
            print(word(w),word(left),'PQR'[j],fac,'->',new)
            if w not in steps:steps[w]=new
if __name__=='__main__':
    triad(0);triad(1)
