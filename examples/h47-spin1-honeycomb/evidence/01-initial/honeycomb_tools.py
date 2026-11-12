"""Independent literal honeycomb helpers; no historical arrays imported."""
import os,json,hashlib,copy,time
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from autotqft.lattice import interpret
from autotqft.numerical import records,ed,vectors
from autotqft.numerical.hamiltonian import Hamiltonian
INPUT=Path('data/01-initial/inputs')
SOURCE=json.loads((INPUT/'model.json').read_text())

def dump(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f: json.dump(records.json_values(obj),f,indent=2,allow_nan=False);f.write('\n')

def definition(L=(2,2),periodic=(True,True),h=0,U=0,V=0,t1=1,t2={'rational':[3,5]},t3={'rational':[-29,50]},phi_pi={'rational':[2,5]}):
    d=copy.deepcopy(SOURCE);d['instance']={'shape':list(L),'periodic':list(periodic),'parameters':dict(zip(['p0','p1','p2','p3','p4','p5','p6'],[t1,t2,t3,phi_pi,h,U,V]))};return d

def number(x):
    return float(x['rational'][0]/x['rational'][1]) if isinstance(x,dict) else float(x)

def literal(d):
    Lx,Ly=d['instance']['shape'];per=d['instance']['periodic'];p={k:number(v) for k,v in d['instance']['parameters'].items()}
    edges=[];dens=[];M=2*Lx*Ly
    def index(x,y,s):
        if (not per[0] and not 0<=x<Lx) or (not per[1] and not 0<=y<Ly):return None
        return 2*((y%Ly)*Lx+x%Lx)+s
    for y in range(Ly):
      for x in range(Lx):
        for kind,disps,t in [('D1',[(0,0),(-1,0),(0,-1)],p['p0']),('D3',[(-1,-1),(1,-1),(-1,1)],p['p2'])]:
          for dx,dy in disps:
            i=index(x,y,0);j=index(x+dx,y+dy,1)
            if j is not None:
              edges.append((i,j,complex(-t),kind,(x,y,dx,dy,0)))
              if kind=='D1':dens.append((i,j))
        for s in [0,1]:
          for dx,dy in [(1,0),(-1,1),(0,-1)]:
            i=index(x,y,s);j=index(x+dx,y+dy,s)
            if j is not None:edges.append((i,j,-p['p1']*np.exp((1 if s==0 else -1)*1j*np.pi*p['p3']),'D2',(x,y,dx,dy,s)))
    T=np.zeros((M,M),complex)
    for i,j,c,*_ in edges:T[j,i]+=c;T[i,j]+=np.conj(c)
    return edges,dens,T,p

def digits(rows,M):
    strides=3**np.arange(M-1,-1,-1,dtype=np.int64)
    return (np.asarray(rows)[:,None]//strides)%3

def charge_rows(M,N):
    def walk(pos,rem,val):
      if pos==M:
        if rem==0:yield val
      else:
        for s in range(max(0,rem-2*(M-pos-1)),min(2,rem)+1):yield from walk(pos+1,rem-s,3*val+s)
    return np.fromiter(walk(0,N,0),dtype=np.int64)

def dense_literal(d,N):
    edges,dens,T,p=literal(d);M=len(T);rows=charge_rows(M,N);occ=digits(rows,M);st=3**np.arange(M-1,-1,-1,dtype=np.int64)
    A=np.diag(p['p4']*occ.sum(1)+p['p5']*(occ==2).sum(1)+p['p6']*sum((occ[:,i]*occ[:,j] for i,j in dens),np.zeros(len(rows)))).astype(complex)
    for i,j,c,*_ in edges:
      for a,b,z in [(i,j,c),(j,i,np.conj(c))]:
        src=np.where((occ[:,a]>0)&(occ[:,b]<2))[0];dst=np.searchsorted(rows,rows[src]-st[a]+st[b]);A[dst,src]+=z
    return A,rows

def field_envelope(f):
    out=[];M=(len(f)-1)//2
    for N,e in enumerate(f):
      lows=[((e-f[m])/(m-N),m) for m in range(N+1,2*M+1)];ups=[((f[m]-e)/(N-m),m) for m in range(N)]
      lo,lc=max(lows) if lows else (-np.inf,None);hi,uc=min(ups) if ups else (np.inf,None)
      out.append(dict(N=N,f=e,h_lower=None if not np.isfinite(lo) else lo,h_upper=None if not np.isfinite(hi) else hi,lower_competitor=lc,upper_competitor=uc,has_open_interval=bool(lo<hi-1e-9)))
    return out

def reflect_energies(low,M,U,V=0):
    # Regular periodic degree-three D1 graph only when V != 0.
    f=np.empty(2*M+1);f[:M+1]=low
    for N in range(M):f[2*M-N]=f[N]+(U+6*V)*(M-N)
    return f

def inspect_groups(energies,guard=np.inf,tol=1e-8):
    es=sorted(energies);groups=[]
    for e in es:
      if not groups or e-groups[-1]['min']>tol:groups.append({'min':e,'max':e,'multiplicity':1})
      else:groups[-1]['max']=e;groups[-1]['multiplicity']+=1
    for g in groups:g['guarded_complete']=bool(g['max']<guard-tol)
    return groups
