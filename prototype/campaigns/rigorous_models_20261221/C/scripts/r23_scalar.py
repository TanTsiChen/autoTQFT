"""Scalar occupied blocks of the fourth-order collision magnet. All in J units."""
from itertools import product
# All scalar inversions use SymPy rational matrices.
from sympy import Matrix, eye, Rational as R
# letters a,c,d below denote the populated orientation, d here for the third, ab
# in the paper we use r for ab to avoid confusion with the unused top edge.
W = [''.join(x) for x in product('0ae','0cf','0r')]
G = ['0','x','y','z']
def links(which):
    if which=='G':
        return [('0','x','v'),('0','y','v'),('x','z','v'),('y','z','v')]
    edges=[]
    for l,m,r in W:
        if l=='0':
            edges += [('0'+m+r,k+m+r,'w') for k in 'ae']
        if m=='0':
            edges.append((l+'0'+r,l+'c'+r,'w'))
        if r=='0':
            edges.append((l+m+'0',l+m+'r','w'))
        if m+r=='f0':edges.append((l+'f0',l+'0r','h'))
        if l+m=='ac':edges.append(('ac'+r,'ef'+r,'p'))
    return edges
def scalar(which,x,det=2,j=1,h=1):
    states=G if which=='G' else W
    S=Matrix.diag(*[det*(len(y)-y.count('0')) for y in states])
    for a,b,k in links(which):
        u,v=states.index(a),states.index(b)
        S[u,v]=S[v,u]=-dict(w=x,v=x,h=h,p=j)[k]
    return S[1:,1:],-S[1:,0]
def moments(which,x,m=0,**kw):
    S,v=scalar(which,x,**kw)
    M=(S-m*eye(S.rows)).inv()
    q=M*v
    return [(v.T*q)[0],(q.T*q)[0],2*(q.T*M*q)[0]]
