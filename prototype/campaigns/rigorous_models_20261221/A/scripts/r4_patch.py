"""Symbolic face amplitudes on 0, 2 and 3 consecutive external strings.
Keep the positive channel angle and the two digon ratios unconstrained here."""
import measure
if __name__=='__main__':measure.begin()
import sympy as S
from itertools import product
u,v,d,s=S.symbols('u v d s',positive=True)
def ok(a,b,c):return a+b+c!=1
def good(a,b):return all(ok(a[i],b[i-1],b[i]) for i in range(6))
def vector(a):
    cols=[]
    for start in product(range(2),repeat=3):
        # Inverse recoupling only between legal trees
        r={start+(a[-1],)+xz:k for xz,k in ([((0,1),1),((1,0),1),((1,1),s)] if a[-1] else [((0,0),1),((1,1),d)])}
        for j in range(3,-1,-1):
            out={}
            for b0,coeff in r.items():
                h,b,c,z,x=b0[-1],(b0[j-1] if j else a[0]),a[j+1],b0[j+1],b0[j]
                if not ok(b,c,x) or not ok(h,z,x):continue
                for y in (0,1):
                    if ok(h,b,y) and ok(c,z,y):
                        row=b0[:j]+(y,)+b0[j+1:]
                        f=(((u,v),(v,-u))[x][y] if h*b*c*z else 1)
                        out[row]=out.get(row,0)+coeff*f
            r=out
        if r:cols.append(r)
    assert len(cols)==1
    return cols[0]
def word(b):return ''.join(map(str,b))
if __name__=='__main__':
    for k in (0,2,3,4):
        for j in range(6 if k else 1):
            a=tuple(int((i-j)%6 in (0,2) if k==4 else (i-j)%6<k) for i in range(6))
            V=vector(a)
            assert all(good(a,b) for b in V)
            print(word(a),' '.join(word(b[j:]+b[:j])+'='+str(S.factor(c)) for b,c in sorted(V.items())))

def run():
    # Three cells P=0, Q=f, R=f-e. Four outer edges in each arc are equal.
    # In order P,Q,R the letters of an edge word are outer arcs and then PQ,PR,QR.
    def sub(c,i):
        p,q,r,x,y,z=c
        # P shares b0 with Q, b1 with R. Q shares b2 with R and b3 with P.
        # R shares b4 with P and b5 with Q.
        b=[(x,y,p,p,p,p),(q,q,z,x,q,q),(r,r,r,r,y,z)]
        a=[(q,z,r,0,0,0),(0,0,r,y,p,0),(q,0,0,0,p,x)]
        return a[i],b[i]
    def ratio(i,b,c):
        left,x=sub(b,i)
        right,y=sub(c,i)
        assert left==right and x!=y and b[5-i]==c[5-i]
        assert all(sub(b,j)[1][(2*j+2)%6]==sub(c,j)[1][(2*j+2)%6] for j in range(3) if j!=i)
        assert good(left,x) and good(right,y)
        mat=vector(left)
        return S.factor(S.sympify(mat[y])/mat[x])
    labels=['000000','100110','010101','001011','110011','110111','101101','101111','011110','011111','111011','111101']
    w=lambda k:tuple(map(int,labels[k]))
    E,P,Q,R,PQ,X,PR,Y,QR,Z,A,B=map(w,range(len(labels)))
    assert all(all(good(*sub(w(k),i)) for i in range(3)) for k in range(len(labels)))
    assert [ratio(i,E,r) for i,r in enumerate((P,Q,R))]==[d]*3
    assert ratio(0,R,PR)==d*u and ratio(2,P,PR)==1
    assert ratio(0,R,Y)==d*v and ratio(2,P,Y)==s
    assert ratio(0,Q,PQ)==d*u and ratio(2,Q,QR)==1
    assert ratio(2,Q,Z)==s
    assert ratio(0,Z,A)==d*v**2
    assert ratio(2,PQ,A)==v/u
    assert ratio(0,Z,B)==d*u
    print('triad word order p q r x=PQ y=PR z=QR')
    for i,b,c in [(0,R,PR),(2,P,PR),(0,R,Y),(2,P,Y),(0,Q,PQ),(2,Q,QR),
                  (2,Q,Z),(0,Z,A),(2,PQ,A),(0,Z,B)]:
        print('PQR'[i], word(b), word(c), str(ratio(i,b,c)))
    print('du=1, dv=s and d v^2=1 from two paths to 111011. With u^2+v^2=1, u^2+u=1.')
if __name__=='__main__':run()
