"""Read physical pairs, undress them, and check induced controlled gates."""
import budget
import json
from collections import defaultdict,Counter
from itertools import product
from gauss import (R4,mat,diag,mm,lin,adj,Id,zero,one,imag,O,I,Q,mul,neg,
                   plus,scale,times)
from check import cell,mix,perm
from identity import d,add

records = iter(json.load(open('results/contacts.json')))
W = defaultdict(lambda:Id)
counts = Counter()
unique = set()
minus = (neg(I),O)

def read(t,w,role):
    a,b,c,rows = next(records)
    assert (a,b,c)==(t,w,role)
    A = mat(lambda i,j:tuple(tuple(map(Q,rows[i][j][k:k+8])) for k in (0,8)))
    unique.add(A)
    counts[role] += 1
    if any(any(x[1:]) for row in A for v in row for x in v):
        counts['outside Gaussian rationals']+=1
    if w[0]=='a': assert all(A[i][j]==zero for i in R4 for j in R4 if i!=j)
    return mm(adj(W[w]),mm(A,W[w]))

def reflection(s):
    if s in mix: return mat(lambda i,j:(mix[s][i][j],O))
    p = perm(s)
    return mat(lambda i,j:Id[i][p[j]])

for kind,t,*op in cell['path']:
    if kind=='frame':
        k,s = op
        W[k] = mm(W[k],adj(reflection(s)))
    if kind=='test':
        k,s = op
        E = read(t,k,'failure')
        assert adj(E)==E and mm(E,E)==E
        accept = lin(Id,minus,E)
        col = [I,I,I,O] if s=='uniform' else [I,d,O,O]
        if s in ('uniform','dim'):
            norm = O
            for x in col: norm = add(norm,mul(x,x))
            assert scale((norm,O),accept)==mat(lambda i,j:(mul(col[i],col[j]),O))
        else:
            assert accept==diag(lambda i:one if str(i) in s else zero)
    if kind=='controlled':
        c,p,k,s = op
        U,V = read(t,c,'control'),read(t,k,'target')
        assert all(U[i][j]==zero for i in R4 for j in R4 if i!=j)
        # Read both conditional target matrices directly from the hopping
        # pieces. The false branch is exactly the next target frame factor.
        B = reflection(s)
        factors = [lin(V,U[i][i],Id) for i in R4]
        target = next(f for i,f in enumerate(factors) if str(i) not in p)
        assert mm(adj(target),target)==Id
        for i,F in enumerate(factors):
            assert mm(adj(target),F)==(scale(imag,B) if str(i) in p else Id)
        W[k] = mm(W[k],target)
        W[c] = mm(W[c],diag(lambda i:imag if str(i) in p else one))
assert next(records,None) is None and all(mm(adj(w),w)==Id for w in W.values())
print('undressed all contacts:',dict(counts),'distinct matrices',len(unique))
