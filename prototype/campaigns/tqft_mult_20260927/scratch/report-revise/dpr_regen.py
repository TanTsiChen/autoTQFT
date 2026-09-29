import json,sys,itertools as it,math
from fractions import Fraction as Q
from functools import lru_cache
import sympy as s
from sympy import QQ,Poly

def log(**v):print(json.dumps(v),file=sys.stderr,flush=True)
def find(v,k):
 if isinstance(v,dict):
  if k in v:return v
  for w in v.values():
   q=find(w,k)
   if q is not None:return q
 return None
class Field:
 def __init__(self,m):
  self.m=m;self.x=s.Symbol('x');self.K=QQ.alg_field_from_poly(Poly(s.cyclotomic_poly(m,self.x),self.x));self.z=self.K([1,0]);self.O=self.K.one;self.Z=self.K.zero
 @lru_cache(None)
 def ph(self,q):
  v=Q(q)*self.m;assert v.denominator==1;return self.z**(int(v)%self.m)
 @lru_cache(None)
 def cj(self,v):
  w=self.Z
  for c in v.to_list():w=w*self.z**(self.m-1)+self.K(c)
  return w
 def sqrt(self,n):
  a=math.prod(int(p)**(int(e)//2) for p,e in s.factorint(n).items());d=math.prod(int(p) for p,e in s.factorint(n).items() if e%2)
  if d==1:return self.K(a)
  D=d if d%4==1 else 4*d;v=sum((self.K(int(s.kronecker_symbol(D,j)))*self.ph(Q(j,D)) for j in range(D)),self.Z)*self.K(a)/self.K(1 if D==d else 2);assert v*v==self.K(n);return v
 def mm(self,A,B):return [[sum((a*b for a,b in zip(row,col)),self.Z) for col in zip(*B)] for row in A]
def intvalue(v):
 cs=v.to_list();assert len(cs)<=1;q=cs[0] if cs else QQ(0);assert q.denominator==1 and q>=0;return int(q)
def ringcheck(N,ds,K=None):
 r=len(ds)
 for a,b in it.product(range(r),repeat=2):
  v=ds[a]*ds[b]-sum((N[a][b][c]*ds[c] for c in range(r)),0 if K is None else K.zero)
  assert (s.simplify(v)==0 if K is None else not v),'dimension character'
 for a,b,c,d in it.product(range(r),repeat=4):assert sum(N[a][b][e]*N[e][c][d] for e in range(r))==sum(N[b][c][e]*N[a][e][d] for e in range(r)),'associativity'
 assert all(N[0][a][b]==N[a][0][b]==int(a==b) for a,b in it.product(range(r),repeat=2))

def double(group,kk):
 h,n=(3,2) if group=='S3' else (4,3);size=h*n;E=Field(36);K=E.K;Z=E.Z;O=E.O;M=36;pw=[E.z**i for i in range(M)]
 def act(v,t):
  if h==3:return v*((-1)**(t%2))%3
  for _ in range(t%3):v=[0,2,3,1][v]
  return v
 def mul(a,b):
  v=(a%h+act(b%h,a//h))%h if h==3 else (a%h)^act(b%h,a//h)
  return v+h*((a//h+b//h)%n)
 G=[[mul(a,b) for b in range(size)] for a in range(size)];iv=[next(b for b in range(size) if G[a][b]==G[b][a]==0) for a in range(size)];phi=[a//h for a in range(size)]
 om=lambda a,b,c:M*kk*phi[a]*((phi[b]+phi[c])//n)//n%M
 gam=lambda x,a,b:M*kk*phi[x]*((phi[a]+phi[b])//n)//n%M
 for a,b,c,d in it.product(range(size),repeat=4):assert G[G[a][b]][c]==G[a][G[b][c]] and (om(G[a][b],c,d)+om(a,b,G[c][d])-om(a,b,c)-om(a,G[b][c],d)-om(b,c,d))%M==0
 def order(a):
  b=0
  for j in range(1,size+1):
   b=G[b][a]
   if b==0:return j
 def ordinary(C):
  if all(G[a][b]==G[b][a] for a in C for b in C):
   maps=[{0:0}];sub={0}
   while sub!=set(C):
    a=min(set(C)-sub);new=[]
    for ch in maps:
     for k in range(order(a)):
      vals=dict(ch);todo=list(vals);ok=True;gens=list(ch)+[a];ge=[ch[b] for b in ch]+[M*k//order(a)]
      while todo and ok:
       b=todo.pop()
       for c,e in zip(gens,ge):
        d=G[b][c];v=(vals[b]+e)%M
        if d in vals:
         if vals[d]!=v:ok=False;break
        else:vals[d]=v;todo.append(d)
      if ok:new.append(vals)
    maps=new;sub=set(maps[0])
   maps.sort(key=lambda a:tuple(a[c] for c in C));assert len(maps)==len(C)
   return [{'p':{a:[0] for a in C},'e':{a:[ch[a]] for a in C},'dim':1} for ch in maps]
  assert len(C)==size;reps=[{'p':{a:[0] for a in C},'e':{a:[M*k*phi[a]//n%M] for a in C},'dim':1} for k in range(n)];P={};ex={}
  for a in C:
   P[a]=[(j+phi[a])%n for j in range(n)];ex[a]=[(M*act(a%h,-P[a][j])//3 if h==3 else M//2*(act(a%h,-P[a][j])&1))%M for j in range(n)]
  return reps+[{'p':P,'e':ex,'dim':n}]
 seen=set();mods=[]
 for g in range(size):
  if g in seen:continue
  C=[a for a in range(size) if G[a][g]==G[g][a]];ts=[];grades=[]
  for a in range(size):
   gg=G[G[a][g]][iv[a]]
   if gg not in grades:grades.append(gg);ts.append(a)
  seen.update(grades);ix={gg:i for i,gg in enumerate(grades)}
  for rep in ordinary(C):
   dd=rep['dim'];gg=[v for v in grades for i in range(dd)];P=[];ex=[]
   for a in range(size):
    ps=[];es=[]
    for v,t in zip(grades,ts):
     vv=G[G[a][v]][iv[a]];tt=ts[ix[vv]];u=G[G[iv[tt]][a]][t]
     for i in range(dd):ps.append(ix[vv]*dd+rep['p'][u][i]);es.append((rep['e'][u][i]+M*kk*phi[g]*phi[a]//(n*n))%M)
    P.append(ps);ex.append(es)
   mods.append({'g':gg,'p':P,'e':ex})
 r=len(mods);ds=[len(v['g']) for v in mods];assert sum(d*d for d in ds)==size*size;chars=[]
 for A in mods:
  ch={}
  for a in range(size):
   for i,g in enumerate(A['g']):
    if A['p'][a][i]==i:ch[g,a]=ch.get((g,a),Z)+pw[A['e'][a][i]]
  for a,b in it.product(range(size),repeat=2):
   for i,g in enumerate(A['g']):assert A['p'][a][A['p'][b][i]]==A['p'][G[a][b]][i] and (A['e'][b][i]+A['e'][a][A['p'][b][i]]-A['e'][G[a][b]][i]-om(g,a,b)-om(a,b,g)+om(a,g,b))%M==0
  chars.append({t:v for t,v in ch.items() if v})
 def inner(a,b):return sum((v*E.cj(b.get(t,Z)) for t,v in a.items()),Z)/K(size)
 assert all(inner(chars[a],chars[b])==K(int(a==b)) for a,b in it.product(range(r),repeat=2))
 by=[[[(g,v) for (g,x),v in c.items() if x==a] for a in range(size)] for c in chars];N=[[[0]*r for _ in range(r)] for _ in range(r)]
 for a,b in it.product(range(r),repeat=2):
  cc={}
  for x in range(size):
   for g,v in by[a][x]:
    for hh,w in by[b][x]:t=(G[g][hh],x);cc[t]=cc.get(t,Z)+pw[gam(x,g,hh)]*v*w
  for c in range(r):N[a][b][c]=intvalue(inner(cc,chars[c]))
 ringcheck(N,ds);mx=max(v for row in N for col in row for v in col);gap=size*size-r+2-mx*mx-mx
 return N,ds
