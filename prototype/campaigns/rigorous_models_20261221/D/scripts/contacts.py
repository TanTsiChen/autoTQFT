"""Expand all data-dependent forward labels and failure matrices."""
import budget
import json
from collections import defaultdict
from gauss import R4,mat,diag,mm,scale,lin,adj,Id,zero,one,imag,phase,O,I,Q,mul,neg

def q(a,b=0,c=0):
    return (Q(a),Q(b),0,0,Q(c),0,0,0)

v = (0,0,1,0,0,0,0,0)
x,u = q(2,-1),q(1,1)
x = tuple(a/3 for a in x)
u = tuple(a/6 for a in u)
ym,yp = [tuple(a/12 for a in q(5,-1,j)) for j in (-1,1)]

def reflect(name):
    if name in ('F4','F3'):
        def ent(i,j):
            if max(i,j)<3:
                return ((x if name=='F4' else u,ym,yp)[(i+j)%3],O)
            if name=='F3': return one if i==j else zero
            return (mul(v,v) if i==j else v,O)
        return mat(ent)
    perm = list(R4)
    for s in name.split():
        a,b = map(int,s)
        perm[a],perm[b] = b,a
    return mat(lambda i,j:Id[perm[i]][j])

def success(name):
    if name=='uniform':
        return mat(lambda i,j:(q(Q(1,3)),O) if max(i,j)<3 else zero)
    if name=='dim':
        col = [I,q(Q(3,2),Q(1,2)),O,O]
        inv = q(Q(1,2),Q(-3,26))
        return mat(lambda i,j:(mul(mul(col[i],col[j]),inv),O))
    return diag(lambda i:one if str(i) in name else zero)

W = defaultdict(lambda:Id)
records = []
def emit(t,w,tag,A):
    phys = mm(mm(W[w],A),adj(W[w]))
    records.append([t,w,tag,[[list(map(str,re+im)) for re,im in row] for row in phys]])

for kind,t,*args in json.load(open('results/cell.json'))['path']:
    if kind=='frame':
        w,s = args
        W[w] = mm(W[w],reflect(s))
    if kind=='test':
        w,s = args
        emit(t,w,'failure',lin(Id,(neg(I),O),success(s)))
    if kind=='controlled':
        c,p,k,b = args
        A = diag(lambda i:(neg(I),O) if str(i) in p else one)
        B = reflect(b)
        emit(t,c,'control',scale(phase,A))
        emit(t,k,'target',scale((phase[0],phase[0]),B))
        W[c] = mm(W[c],diag(lambda i:imag if str(i) in p else one))
        W[k] = mm(W[k],scale(phase,lin(Id,imag,B)))
print('matrices',len(records))
with open('results/contacts.json','w') as f:
    json.dump(records,f,separators=(',',':'))
