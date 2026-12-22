"""Lower bounds on patch commutator ranks, by a single exact residue field."""
import budget
from c138_read import C,L,arms,lega,E,product,one,Q
from collections import defaultdict
p=101
u=next(i for i in range(2,p) if (i**4-i*i-1)%p==0)
def val(x):return sum(a*u**k for k,a in enumerate(x))%p
def cornerlabel(star):
    (a,m,_),(b,r,n),(c,_,_)=star
    return (m,c,n,a,b,r)
def edgeword(e,i):return e[i:i+4]
class Equations:
    def __init__(self,name):
        self.name=name;self.cols={};self.basis={}
    def local(self,states,restriction): # all local matrix units
        groups=defaultdict(list)
        for x in states:
            outside,inside=restriction(x)
            groups[outside].append((x,inside))
        terms={}
        for outside,ls in groups.items():
            for x,f in ls:terms[x]={y:self.cols.setdefault((f,g),len(self.cols)) for y,g in ls}
        return terms
    def add(self,vec):
        vec={k:v%p for k,v in vec.items() if v%p}
        while vec:
            k=min(vec)
            if k not in self.basis:
                inv=pow(vec[k],-1,p)
                self.basis[k]={j:(v*inv)%p for j,v in vec.items()}
                return
            a=vec[k]
            for j,v in self.basis[k].items():
                z=(vec.get(j,0)-v*a)%p
                if z:vec[j]=z
                else:vec.pop(j,None)
    def commute(self,terms,operators):
        for op in operators:
            for x,l in terms.items():
                if len(self.basis)==len(self.cols)-2:break
                vals=defaultdict(lambda:defaultdict(int))
                for y,j in l.items():
                    for z,w in op[y].items():vals[z][j]+=val(w)
                for y,w in op[x].items():
                    for z,j in terms[y].items():vals[z][j]-=val(w)
                for row in vals.values():self.add(row)
    def show(self):print(self.name,len(self.cols),len(self.basis),'nullity',len(self.cols)-len(self.basis))
def cro(s):return ((s[0][1:],s[1][2],s[2]),cornerlabel(s))
def ero(e,i):return ((e[:i+1],e[i+3:]),edgeword(e,i))
cs=Equations('corner')
es=[Equations('inner'),Equations('outer')]
G=[s for s in C[0] if lega(*[w[0] for w in s])]
cs.commute(cs.local(G,cro),C[1:])
for j,eq in enumerate(es):
    eq.commute(eq.local(E,lambda x:ero(x,j)),[L[1-j],L[3-j]])
for pos in (0,1):
    X={};Y=[{} for _ in range(4)]
    for e in E:
        for x,y in product(arms,repeat=2):
            s=list((x,y));s.insert(pos,e[:3]);s=tuple(s)
            if s not in G:continue
            k=(s,e[3:])
            X[k]={(a,e[3:]):b for a,b in C[0][s].items()}
            for i in range(4):
                w={}
                for t,c in L[i][e].items():
                    a=list(s);a[pos]=t[:3];w[tuple(a),t[3:]]=c
                Y[i][k]=w
    def cr(z):
        a,b=cro(z[0]);return (a,z[1]),b
    def er(z):
        s,e=z;a,b=ero(s[pos]+e,j)
        return (a,s[1-pos],s[2]),b
    cs.commute(cs.local(X,cr),[Y[1-pos],Y[3-pos]])
    j=1-pos
    es[j].commute(es[j].local(X,er),[X])
print('p,u',p,u)
for eq in [cs,*es]:eq.show()
for eq in [cs,*es]:assert len(eq.cols)-len(eq.basis)==2
# Larger dictionary: allow the whole multislot vertex and also all
# height variables at one end of the edge.
star=Equations('whole vertex')
def bigv(s):return tuple(p[2] for p in s),s
star.commute(star.local(G,bigv),C[1:])
all_edges=[Equations('end near'),Equations('end far')]
def bige(e):return ((e[0],e[4:]),e[:5])
for j,eq in enumerate(all_edges):
    eq.commute(eq.local(E,bige),[L[1-j],L[3-j]])
for pos in range(3):
    X={};Y=[{} for _ in range(4)]
    for s in G:
        for e in E:
            if s[pos]!=e[:3]:continue
            k=(s,e[3:])
            X[k]={(a,e[3:]):b for a,b in C[0][s].items()}
            for i in range(4):
                w={}
                for t,c in L[i][e].items():
                    a=list(s);a[pos]=t[:3];w[tuple(a),t[3:]]=c
                Y[i][k]=w
    star.commute(star.local(X,lambda z:((bigv(z[0])[0],z[1]),z[0])),[y for l,y in enumerate(Y) if l%2!=pos])
    def be(z):
        s,e=z;a,b=bige(s[pos]+e)
        return (a,s[:pos]+s[pos+1:]),b
    for j,eq in enumerate(all_edges):
        if j!=pos:eq.commute(eq.local(X,be),[X])
for eq in [star,*all_edges]:eq.show()
for eq in [star,*all_edges]:assert len(eq.cols)-len(eq.basis)==2
def addops(*args):
    out={}
    from c138_read import plus,clean,zero
    for s in args[0]:
        line=defaultdict(lambda:zero)
        for op in args:
            for z,w in op[s].items():line[z]=plus(line[z],w)
        out[s]=clean(line)
    return out
st=Equations('whole vertex, two neighboring energies')
sop=[]
for target in (1,2):
    def project(pos,initial,final,remote):
        result={}
        for s in G:
            w={}
            e=s[pos]+(initial,remote,1,1)
            if e in E:
                for t,c in addops_one[e].items():
                    if t[3]!=final:continue
                    a=list(s);a[pos]=t[:3];w[tuple(a)]=c
            result[s]=w
        return result
    di=[{x:C[target][x] for x in G}]
    for i in range(2):
        pos=(target+i)%3
        addops_one=addops(L[i],L[i+2])
        base=project(pos,1,1,1);di.append(base)
        sop.extend([project(pos,0,1,1),project(pos,1,0,1)])
    sop.append(addops(*di))
st.commute(st.local(G,bigv),sop)
st.show()
for j in (0,1):
    pos=1-j;eq=Equations('whole edge end '+str(j)+', one neighboring energy')
    X={};Y=[{} for i in range(4)]
    for s in G:
        for e in E:
            if s[pos]!=e[:3]:continue
            k=(s,e[3:])
            X[k]={(a,e[3:]):b for a,b in C[0][s].items()}
            for i in range(4):
                w={}
                for t,c in L[i][e].items():
                    a=list(s);a[pos]=t[:3];w[tuple(a),t[3:]]=c
                Y[i][k]=w
    eq.commute(eq.local(X,be),[addops(X,Y[pos],Y[pos+2])])
    eq.show()
    assert len(eq.cols)==47 and len(eq.basis)==45
assert len(st.cols)==1165 and len(st.basis)==1163
