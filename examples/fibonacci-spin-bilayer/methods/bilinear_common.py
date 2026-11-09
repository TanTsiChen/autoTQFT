"""First full-H plaquette solve. No historical entrypoint or couplings imported.
Reuses only granted coordinate arrays; complete local products; maintained action.
"""
import json, math, hashlib, time
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.sparse.linalg import LinearOperator
from autotqft.lattice import interpret
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical import hamiltonian, local_products, product_rows, ed, records
from autotqft.numerical.translations import MomentumBasis
from autotqft.numerical.basis import reordered_indices
from case_paths import SPECTRUM as WORK, CASE as INPUT, COORD_M0 as R0, COORD_M1 as R1
DIMS=(4,2)*9
STRIDES=[math.prod(DIMS[i+1:]) for i in range(18)]
def load(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).write_text(json.dumps(records.json_values(x),indent=2,allow_nan=False)+'\n')
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
 return h.hexdigest()
def maxabs(x):return float(np.max(abs(x))) if np.size(x) else 0.
def dense_groups(products):
 out={}
 for coef,fs in products:
  key=tuple(i for i,_ in fs);a=np.ones((1,1),complex)
  for _,m in fs:a=np.kron(a,m)
  if key not in out:out[key]=np.zeros_like(a)
  out[key]+=coef*a
 return out

def prepare():
 raw=load(INPUT/'model.json');raw['instance']['shape']=[3,3]
 assert raw['instance']==dict(parameters={'p0':1},periodic=[True,True],shape=[3,3])
 assert load(INPUT/'physical_conditions.json')=={'charges':[]}
 model=interpret(raw);assert resolve_charges(model,load(INPUT/'physical_conditions.json')) is None
 H=hamiltonian.Hamiltonian(model)
 assert tuple(H.basis.dimensions)==DIMS
 mat={i:{op:np.asarray(model.spaces[model.assignment[i]].matrix(op),complex) for op in ['o0','o1','o2','o3','o4']} for i in range(18)}
 cart=[];products=[];parts={'HA':[],'HB':[],'V':[]};occ=Counter();counts=Counter()
 for t in model.terms:
  assert not t.generated_adjoint and not any(o.adjoint for o in t.operators)
  c=complex(t.coefficient.evalf());fs=tuple(o.factor for o in t.operators);ops=tuple(o.operator for o in t.operators)
  cart.append((c,tuple(sorted((o.factor,mat[o.factor][o.operator]) for o in t.operators))))
  occ[tuple(sorted(zip(fs,ops)))]+=t.coefficient
  domain=t.source[1];counts[domain]+=1
  pp=[]
  if ops==('o2','o2'):
   i,j=fs
   pp=[(c,tuple(sorted([(i,mat[i]['o4']),(j,mat[j]['o4'])]))),(.5*c,tuple(sorted([(i,mat[i]['o0']),(j,mat[j]['o1'])]))),(.5*c,tuple(sorted([(i,mat[i]['o1']),(j,mat[j]['o0'])])))]
  elif ops==('o2','o3','o4'):
   # Exact chi=(i/2) sum_cyclic (J_i+ J_j- - J_i- J_j+) J_kz.
   for z in range(3):
    i,j,k=fs[z:]+fs[:z]
    pp.extend([(.5j*c,tuple(sorted([(i,mat[i]['o0']),(j,mat[j]['o1']),(k,mat[k]['o4'])]))),(-.5j*c,tuple(sorted([(i,mat[i]['o1']),(j,mat[j]['o0']),(k,mat[k]['o4'])])))])
  products.extend(pp);parts['V' if domain=='d5' else ('HA' if domain in ('d0','d1','d2') else 'HB')].extend(pp)
 dc=dense_groups(cart);dp=dense_groups(products);assert dc.keys()==dp.keys()
 errs=dict(cartesian_ladder_max_difference=max(maxabs(dc[k]-dp[k]) for k in dc),local_Hermiticity_max_defect=max(maxabs(x-x.conj().T) for x in dc.values()))
 comm={o:0. for o in ['o2','o3','o4']}
 for key,m in dc.items():
  for op in comm:
   total=np.zeros_like(m)
   for p,i in enumerate(key):
    x=np.ones((1,1),complex)
    for q,j in enumerate(key):x=np.kron(x,mat[j][op] if p==q else np.eye(DIMS[j]))
    total+=x
   comm[op]=max(comm[op],maxabs(m@total-total@m))
 assert max([*errs.values(),*comm.values()])<1e-12
 sym={}
 for name,fun in [('Tx',lambda x,y:((x+1)%3,y)),('Ty',lambda x,y:(x,(y+1)%3)),('C4',lambda x,y:((-y)%3,x))]:
  moved=Counter()
  for key,c in occ.items():
   kk=[]
   for i,o in key:
    rung,layer=divmod(i,2);y,x=divmod(rung,3);xx,yy=fun(x,y);kk.append((2*(3*yy+xx)+layer,o))
   moved[tuple(sorted(kk))]+=c
  sym[name]=moved==occ;assert sym[name]
 audit=dict(instance=raw['instance'],physical_conditions={'charges':[]},physical_factors=H.basis.factors,local_dimensions=DIMS,full_dimension=8**9,
  Cartesian_occurrences=len(cart),ladder_products=len(products),source_domain_counts=dict(counts),local_supports=len(dc),construction=H.construction,
  validation=errs,local_SU2_commutator_max_entries=comm,exact_complete_occurrence_symmetries=sym,
  full_H='HA+HB+V at lambda=1, E0 units; unchanged mothers, no subtraction of V0 or other mixed term',
  momentum_convention='active Tx,Ty eigenvalues exp(+2 pi i k_mu/3)',
  momentum_stars={'00':[[0,0]],'10':[[1,0],[0,1],[2,0],[0,2]],'11':[[1,1],[2,1],[2,2],[1,2]]},
  computational_scope='M=0 represents every integer total spin, with no S, layer, rung, or parent-frame projection',
  method='Complete conserved ladder products validated supportwise against explicit Cartesian terms; maintained local_products/product_rows matrix-free action')
 assert counts==dict(d0=54,d1=54,d2=216,d3=54,d4=216,d5=432)
 return raw,model,H,products,dc,parts,audit

def coordinate_paths(M,code):
 return (R0/'M0_indices.npy',R0/f'k{code}_coordinates.npz') if M==0 else (R1/'M1_indices.npy',R1/f'M1_k{code}_coordinates.npz')
def coordinates(M,code):
 ip,cp=coordinate_paths(M,code);inds=np.load(ip,mmap_mode='r')
 with np.load(cp) as z:
  return MomentumBasis(inds,z['columns'],z['amplitudes'],z['representatives'],z['sizes'],tuple(z['momenta']))
def action(products,c):
 f=product_rows.compile_action(local_products.row_products(products),c.indices,STRIDES,np.dtype('complex128'),coordinates=c)
 assert f is not None;n=len(c.sizes)
 def apply(v):return f(np.asarray(v,np.complex128).reshape(n,-1)).reshape(v.shape)
 return LinearOperator((n,n),dtype=np.dtype('complex128'),matvec=apply,matmat=apply)

def selected_cartesian_rows(dense,c,v,positions):
 out=np.zeros(len(positions),complex)
 for ii,pos in enumerate(positions):
  row=int(c.indices[pos]);total=0j
  for key,m in dense.items():
   dims=[DIMS[i] for i in key];digits=[(row//STRIDES[i])%DIMS[i] for i in key]
   loc=np.ravel_multi_index(tuple(digits),tuple(dims))
   for col in np.flatnonzero(m[loc]):
    nd=np.unravel_index(col,tuple(dims));dest=row+sum((int(d)-old)*STRIDES[i] for i,d,old in zip(key,nd,digits))
    pp=int(np.searchsorted(c.indices,dest))
    if pp==len(c.indices) or c.indices[pp]!=dest:continue
    jj=int(c.columns[pp])
    if jj>=0:total+=m[loc,col]*c.amplitudes[pp]*v[jj]
  out[ii]=total
 return out

def spin_products(model,sites=None):
 sites=list(range(18)) if sites is None else list(sites)
 pp=[(sum(((DIMS[i]-1)/2)*((DIMS[i]+1)/2) for i in sites),())]
 plus={i:np.asarray(model.spaces[model.assignment[i]].matrix('o0'),complex) for i in sites}
 z={i:np.asarray(model.spaces[model.assignment[i]].matrix('o4'),complex) for i in sites}
 for ii,i in enumerate(sites):
  for j in sites[ii+1:]:
   pp.extend([(2.,((i,z[i]),(j,z[j]))),(1.,((i,plus[i]),(j,plus[j].conj().T))),(1.,((i,plus[i].conj().T),(j,plus[j])))])
 return pp

def symmetry_action(H,c,fun):
 lookup={v:i for i,v in enumerate(H.basis.factors)};order=np.empty(18,np.int64)
 for src,(cell,b) in enumerate(H.basis.factors):order[lookup[(tuple(fun(*cell)),b)]]=src
 moved,sgn=reordered_indices(H.basis.dimensions,H.basis.parities,c.representatives,np.argsort(order))
 pos=np.searchsorted(c.indices,moved);assert np.array_equal(c.indices[pos],moved)
 cols=c.columns[pos];assert np.all(cols>=0)
 weights=sgn*np.sqrt(c.sizes.astype(np.float64))*c.amplitudes[pos]
 return lambda V: weights[:,None]*V[cols] if V.ndim==2 else weights*V[cols]

def solve(M,code,count,label,seed,initial_label=None,method='gd'):
 start=time.time()
 def emit(stage,**kw):print(json.dumps(records.json_values(dict(stage=stage,label=label,unix=time.time(),elapsed=time.time()-start,**kw))),flush=True)
 emit('initializing')
 raw,model,H,products,dense,parts,audit=prepare();assert raw==load(WORK/'model_lambda1_3x3.json')
 c=coordinates(M,code);op=action(products,c)
 z=np.zeros(len(c.sizes),np.complex128);t=time.time();op@z;del z
 emit('solve_start',dimension=len(c.sizes),warmup_seconds=time.time()-t,solver_workspace_bytes=ed.solver_workspace_bytes(len(c.sizes),count,np.dtype('complex128'),method=method))
 def observer(event):
  text=json.dumps(records.json_values(dict(unix=time.time(),elapsed=time.time()-start,**event)))
  print(text,flush=True)
  with (WORK/(label+'_progress.jsonl')).open('a') as f:f.write(text+'\n')
 initial=None if initial_label is None else np.load(WORK/(initial_label+'_vectors.npy'))
 E,V,diag=ed.solve(op,count,initial=initial,method=method,residual_tolerance=1e-8,max_iterations=1400,seed=seed,observer=observer,stop_requested=(WORK/(label+'.stop')).exists)
 np.save(WORK/(label+'_energies.npy'),E);np.save(WORK/(label+'_vectors.npy'),V)
 ip,cp=coordinate_paths(M,code)
 rec=dict(instance=raw['instance'],physical_conditions={'charges':[]},total_M=M,momentum=c.momenta,dimension=len(c.sizes),requested_count=count,returned_count=len(E),energies=E,diagnostic=diag,
  gram=V.conj().T@V,precision='complex128/float64',physical_factors=H.basis.factors,model_file='model_lambda1_3x3.json',model_sha256=digest(WORK/'model_lambda1_3x3.json'),
  storage=dict(vectors=label+'_vectors.npy',energies=label+'_energies.npy',physical_indices=str(ip),coordinates=str(cp),expansion='psi[indices[p]]=amplitudes[p]*V[columns[p]], invalid columns zero'),
  search=dict(method=method,seed=seed,initial_label=initial_label,preconditioner=None),elapsed_seconds=time.time()-start,
  coverage='Numerical minimum-index evidence, not rigorous spectral enclosure. M=0 contains every integer S multiplet; 00/10/11 span momentum stars by checked C4 symmetry.')
 save(WORK/(label+'_spectrum.json'),rec);emit('saved_spectrum',energies=E,diagnostic=diag)
 # Return native arrays before any later formatting or magnetic measurement.
 return E,V
