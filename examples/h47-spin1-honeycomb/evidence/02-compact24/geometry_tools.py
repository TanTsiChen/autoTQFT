"""Same full-C3 honeycomb on a compact supercell; no projection or changed bonds.
The supercell columns in original integer cell coordinates are (1,1),(-1,2).
There are three original-cell representatives (r,0), r=0,1,2.
"""
import copy,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from autotqft.lattice import interpret
from autotqft.numerical import records,ed,vectors
from autotqft.numerical.hamiltonian import Hamiltonian
INPUT=Path('data/02-compact24/inputs')
HISTORY=INPUT/'history/completed-study'
SOURCE=json.loads((INPUT/'model.json').read_text())

def dump(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:json.dump(records.json_values(obj),f,indent=2,allow_nan=False);f.write('\n')

def reduce_cell(x,y):
    r=(x-y)%3
    return ((2*(x-r)+y)//3, (-(x-r)+y)//3),r

def definition(shape=(2,2),h=0):
    d=copy.deepcopy(SOURCE)
    # Exact Cartesian vectors: v1=a1+a2=(0,3), v2=-a1+2a2=(-3sqrt(3)/2,3/2).
    d['lattice']['vectors']=[[0,3],[{'multiply':[{'rational':[-3,2]},{'sqrt':3}]},{'rational':[3,2]}]]
    names=[f'c{r}b{s}' for r in range(3) for s in range(2)]
    d['lattice']['basis']=[{'id':f'c{r}b{s}','position':[{'multiply':[{'rational':[r,2]},{'sqrt':3}]},{'rational':[3*r+2*s,2]}]} for r in range(3) for s in range(2)]
    d['reference_order']={'axes':[1,0],'basis':names};d['assignment']={n:'h0' for n in names}
    domains={};terms=[]
    for r in range(3):
      for key,old in SOURCE['domains'].items():
        dom=copy.deepcopy(old)
        for pat in dom['patterns']:
          for m in pat['members'].values():
            dx,dy=m['offset'];cell,rr=reduce_cell(r+dx,dy)
            m['offset']=list(cell);m['basis']=f'c{rr}'+m['basis']
        domains[f'c{r}_{key}']=dom
      for old in SOURCE['terms']:
        term=copy.deepcopy(old);term['id']=f'c{r}_'+old['id'];term['domain']=f'c{r}_'+old['domain'];terms.append(term)
    d['domains']=domains;d['terms']=terms;d['instance']['shape']=list(shape);d['instance']['parameters']['p4']=h
    return d

def literal(d):
    Lx,Ly=d['instance']['shape'];p={k:(float(v['rational'][0])/v['rational'][1] if isinstance(v,dict) else float(v)) for k,v in d['instance']['parameters'].items()}
    M=6*Lx*Ly;edges=[];dens=[]
    def index(x,y,s):
        (u,v),r=reduce_cell(x,y)
        return 6*((v%Ly)*Lx+u%Lx)+2*r+s
    for v in range(Ly):
      for u in range(Lx):
       for r in range(3):
        x=u-v+r;y=u+2*v
        for kind,ds,t in [('D1',[(0,0),(-1,0),(0,-1)],p['p0']),('D3',[(-1,-1),(1,-1),(-1,1)],p['p2'])]:
          for dx,dy in ds:
            i=index(x,y,0);j=index(x+dx,y+dy,1);edges.append((i,j,complex(-t),kind,(x,y,dx,dy,0)))
            if kind=='D1':dens.append((i,j))
        for s in [0,1]:
          for dx,dy in [(1,0),(-1,1),(0,-1)]:
            edges.append((index(x,y,s),index(x+dx,y+dy,s),-p['p1']*np.exp((1 if s==0 else -1)*1j*np.pi*p['p3']),'D2',(x,y,dx,dy,s)))
    T=np.zeros((M,M),complex)
    for i,j,c,*_ in edges:T[j,i]+=c;T[i,j]+=np.conj(c)
    return edges,dens,T,p

def digits(rows,M):
    strides=3**np.arange(M-1,-1,-1,dtype=np.int64)
    return (np.asarray(rows)[:,None]//strides)%3

def count_charge(M,N):
    c=[1]
    for _ in range(M):c=[sum(c[n-s] for s in range(3) if 0<=n-s<len(c)) for n in range(len(c)+2)]
    return c[N]

def inspect_groups(energies,guard=np.inf,tol=1e-8):
    groups=[]
    for e in sorted(energies):
      if not groups or e-groups[-1]['min']>tol:groups.append({'min':e,'max':e,'multiplicity':1})
      else:groups[-1]['max']=e;groups[-1]['multiplicity']+=1
    for g in groups:g['guarded_complete']=bool(g['max']<guard-tol)
    return groups
