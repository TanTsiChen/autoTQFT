"""New retained-pair S2 search. No Hamiltonian actions or eigensolves.
Maintained API search plus an independent octal-rung/charge coefficient construction.
"""
from pathlib import Path
import json,time,gc,resource
import numpy as np
from scipy import linalg
from autotqft.numerical import mes,schmidt,records
from autotqft.numerical.basis import ProductBasis
from case_paths import MES as W, SPECTRUM as O, COORD_M0 as C
t0=time.time()
def save(name,obj):
 (W/name).write_text(json.dumps(records.json_values(obj),indent=2,allow_nan=False)+'\n')
def emit(stage,**kw):print(json.dumps(records.json_values(dict(stage=stage,elapsed=time.time()-t0,**kw))),flush=True)
audit=json.loads((W/'saved_input_audit.json').read_text())
basis=ProductBasis(**audit['basis']);geom=json.loads((W/'cut_geometry.json').read_text())
idx=np.load(C/'M0_indices.npy',mmap_mode='r')
V=np.asarray(np.load(O/'M0_k00_vectors.npy',mmap_mode='r')[:,:2]).copy()
with np.load(C/'k00_coordinates.npz') as z:
 col=z['columns'];amp=z['amplitudes']
psi=np.zeros((len(idx),2),np.complex128)
for a in range(0,len(idx),250000):
 b=min(a+250000,len(idx)); good=col[a:b]>=0
 psi[a:b][good]=amp[a:b][good,None]*V[col[a:b][good]]
del col,amp
source_gram=psi.conj().T@psi
save('expansion_checks.json',dict(source_momentum_gram=V.conj().T@V,expanded_source_gram=source_gram,expanded_rows=len(idx),precision='complex128/float64',expansion='psi[p]=amplitudes[p]*V[columns[p],0:2], invalid columns zero; physical product index idx[p]',source_files=audit['manifest'][:4],resource_plan=dict(memory_bytes=8000000000,threads=8,description='Input/state maps <1 GB; physical two-column QR/frame <1.5 GB; Schmidt graph/sorts/block construction estimated <3 GB; direct contractions and native scratch <1 GB; allowance to 8 GB. Sequential cuts, not simultaneous.')))
del V
rng=np.random.default_rng(210021)
initial=np.column_stack([np.array([1,0]),np.array([0,1]),np.array([1,1]),np.array([1,-1]),np.array([1,1j]),np.array([1,-1j]),rng.normal(size=(2,14))+1j*rng.normal(size=(2,14))]).astype(complex)
initial/=np.linalg.norm(initial,axis=0)
save('search_initial_coefficients.json',dict(seed=210021,coefficients_original_columns=initial,description='six Pauli-axis rays and fourteen independent complex Gaussian starts; same physical starts at both cuts',n=2,gradient_tolerance=1e-10,max_iterations=600))
emit('expanded',source_gram=source_gram)

def qtable(n):
 a=np.arange(8**n,dtype=np.int64);out=np.zeros(len(a),dtype=int)
 for k in range(n):
  digit=(a//8**k)%8;out+=2-digit//2-digit%2
 return out

def independent_blocks(rungs,A):
 # Physical integer indices are octal rung digits, each digit=2*A_local+B_local.
 # Partition by the *known computational support* M_A+M_B=0, not a new ensemble.
 complement=[r for r in range(9) if r not in rungs]
 ql,qr=qtable(len(rungs)),qtable(len(complement))
 pl=np.zeros(len(ql),dtype=np.int64);pr=np.zeros(len(qr),dtype=np.int64)
 blocks={}
 for charge in range(-2*len(rungs),2*len(rungs)+1):
  left=np.flatnonzero(ql==charge);right=np.flatnonzero(qr==-charge)
  pl[left]=np.arange(len(left));pr[right]=np.arange(len(right))
  blocks[charge]=np.zeros((len(left),len(right),2),np.complex128)
 for start in range(0,len(idx),250000):
  end=min(start+250000,len(idx));ii=idx[start:end]
  il=np.zeros(len(ii),np.int64);ir=np.zeros(len(ii),np.int64)
  for r in rungs:il=8*il+(ii//8**(8-r))%8
  for r in complement:ir=8*ir+(ii//8**(8-r))%8
  charges=ql[il];assert np.all(charges+qr[ir]==0)
  values=psi[start:end]@A
  for charge,block in blocks.items():
   mask=charges==charge;block[pl[il[mask]],pr[ir[mask]]]=values[mask]
 return blocks

for cut in ['row','column']:
 emit('api_start',cut=cut)
 def observer(e):
  if e['event'] in ['start','completed']:emit('api_'+e['event'],cut=cut,**{k:v for k,v in e.items() if k!='event'})
 result=mes.minimize_entropy(psi,basis,region=geom[cut]['region_factors'],indices=idx,initial=initial,gradient_tolerance=1e-10,max_iterations=600,observer=observer,contraction='cached',n=2)
 Q=result.pop('frame');cross=psi.conj().T@Q;A=linalg.solve(source_gram,cross,assume_a='her')
 difference=0.
 for a in range(0,len(idx),250000):difference+=np.linalg.norm(Q[a:a+250000]-psi[a:a+250000]@A)**2
 result['source_to_Q']=A;result['frame_relation']='Q = original_expanded_columns @ source_to_Q; ordinary pivoted QR only, not orthogonalization of MES candidates'
 result['QR_reconstruction_residual_frobenius']=float(np.sqrt(difference));result['QR_gram']=Q.conj().T@Q;result['original_source_gram']=source_gram
 result['original_coefficients']=A@result['coordinates'];result['candidate_gram_physical']=result['original_coefficients'].conj().T@source_gram@result['original_coefficients']
 result['physical_cut']=geom[cut];result['precision']='complex128/float64';result['initial_coefficients_file']='search_initial_coefficients.json'
 save(cut+'_search.json',result)
 np.save(W/(cut+'_Q_to_source.npy'),A)
 coords=result['coordinates'];selected=[]
 for j in np.argsort([a['entropy_nats'] for a in result['attempts']]):
  if not any(abs(np.vdot(coords[:,j],coords[:,k]))>1-1e-10 for k in selected):selected.append(int(j))
 emit('api_finished',cut=cut,distinct_ray_representatives=selected,entropies=[result['attempts'][j]['entropy_nats'] for j in selected])
 del Q;gc.collect()
 # Independent factor arithmetic and charge grouping checks physical index contraction,
 # while source-to-Q carries precisely the API's ordinary coordinate choice.
 blocks=independent_blocks([i//2 for i in geom[cut]['region_factors'][::2]],A)
 rho_blocks={};T=np.zeros((2,2,2,2),complex);constant=0.;linear=np.zeros(3);quadratic=np.zeros((3,3));trace=np.zeros((2,2),complex)
 for charge,b in blocks.items():
  R=np.empty((2,2,b.shape[0],b.shape[0]),complex)
  for i in range(2):
   for j in range(2):R[i,j]=b[:,:,i]@b[:,:,j].conj().T
  rho_blocks['charge_'+str(charge)]=R;trace+=np.trace(R,axis1=2,axis2=3)
  T+=np.einsum('ijab,klba->ijkl',R,R,optimize=True)
  ops=[(R[0,0]+R[1,1])/2,(R[0,1]+R[1,0])/2,(-1j*R[0,1]+1j*R[1,0])/2,(R[0,0]-R[1,1])/2]
  constant+=np.vdot(ops[0],ops[0]).real
  for i in range(3):
   linear[i]+=2*np.vdot(ops[0],ops[i+1]).real
   for j in range(3):quadratic[i,j]+=np.vdot(ops[i+1],ops[j+1]).real
 np.savez(W/(cut+'_cross_rdm_blocks.npz'),**rho_blocks)
 # Direct SVDs at distinct returned candidates and two non-optimized controls.
 check_coeff=[coords[:,j] for j in selected]+[linalg.solve(A,np.array([1,0],complex)),np.array([.37,.72+.33j])]
 checks=[]
 for k,c in enumerate(check_coeff):
  c=c/np.linalg.norm(c)
  data=schmidt.schmidt_block_data([b@c for b in blocks.values()],tolerance=1e-8)
  p=float(np.einsum('i,j,k,l,ijkl->',c,c.conj(),c,c.conj(),T).real)
  checks.append(dict(label=('candidate_attempt_'+str(selected[k]) if k<len(selected) else ['source_column_0','generic_control'][k-len(selected)]),Q_coefficients=c,purity_quartic=p,quartic_minus_SVD_entropy=-np.log(p)-data['renyi2_nats'],**data))
  emit('svd_check',cut=cut,label=checks[-1]['label'],S2=data['renyi2_nats'],S1=data['entropy_nats'],difference=checks[-1]['quartic_minus_SVD_entropy'])
 # Same cache evaluated at all API attempts: independent construction vs API direct checks.
 agreement=[]
 for j,c in enumerate(coords.T):
  p=float(np.einsum('i,j,k,l,ijkl->',c,c.conj(),c,c.conj(),T).real)
  agreement.append(-np.log(p)-result['attempts'][j]['entropy_nats'])
 save(cut+'_independent_contraction.json',dict(method='Independent octal-rung digit scatter into total-magnetization Schmidt blocks; cross-RDM products and native SVD. No original index/translation map regeneration.',block_shapes={str(k):b.shape for k,b in blocks.items()},source_to_Q=A,cross_rdm_trace_matrix=trace,quartic_tensor=T,bloch_convention='c=(cos(theta/2),exp(i phi)sin(theta/2)); r=(2 Re conj(c0)c1,2 Im conj(c0)c1,|c0|^2-|c1|^2); purity=a+b.r+r.D.r',purity_constant=constant,purity_linear=linear,purity_quadratic=quadratic,API_entropy_differences=agreement,svd_checks=checks,cross_rdm_file=cut+'_cross_rdm_blocks.npz'))
 del blocks,rho_blocks,result;gc.collect()
 emit('cut_complete',cut=cut,independent_max_difference=max(abs(np.array(agreement))),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
emit('complete')
