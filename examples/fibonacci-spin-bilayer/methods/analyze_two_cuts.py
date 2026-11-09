"""Small-array full-Bloch-sphere landscape and unrepaired candidate overlaps."""
from pathlib import Path
import json,itertools,time
import numpy as np
from numpy.polynomial import Polynomial as Poly
from scipy import linalg,optimize
from autotqft.numerical import modular,records
from case_paths import MES as W
def decode(v):
 if isinstance(v,dict):
  if set(v)=={'real','imag'}:return complex(v['real'],v['imag'])
  return {k:decode(w) for k,w in v.items()}
 if isinstance(v,list):return [decode(w) for w in v]
 return v
def load(name):return decode(json.loads((W/name).read_text()))
def save(name,obj):(W/name).write_text(json.dumps(records.json_values(obj),indent=2,allow_nan=False)+'\n')
def coeff(r):
 if r[2]>-1+1e-10:return np.array([np.sqrt((1+r[2])/2),(r[0]+1j*r[1])/np.sqrt(2*(1+r[2]))])
 return np.array([(r[0]-1j*r[1])/np.sqrt(2*(1-r[2])),np.sqrt((1-r[2])/2)])
def bloch(c):return np.array([2*(c[0].conjugate()*c[1]).real,2*(c[0].conjugate()*c[1]).imag,abs(c[0])**2-abs(c[1])**2])
def canonical(c):
 j=np.flatnonzero(abs(c)>1e-12)[0]
 return c*np.exp(-1j*np.angle(c[j]))
def fibonacci(n):
 z=1-2*(np.arange(n)+.5)/n;phi=np.arange(n)*np.pi*(3-np.sqrt(5))
 return np.column_stack([np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z])
G=np.asarray(load('expansion_checks.json')['expanded_source_gram'])
results={};frames={};searches={}
for cut in ['row','column']:
 data=load(cut+'_independent_contraction.json');search=load(cut+'_search.json');searches[cut]=search
 a=data['purity_constant'];b=np.asarray(data['purity_linear']);D=np.asarray(data['purity_quadratic']);A=np.asarray(search['source_to_Q'])
 scale=max(np.linalg.norm(D),np.linalg.norm(b));d,U=linalg.eigh(D/scale);beta=U.T@b/scale
 # Secular polynomial, degree six for generic linear coefficients. Retain all roots.
 factors=[Poly([-di,1]) for di in d];poly=-np.prod([p*p for p in factors])
 for i in range(3):poly+=beta[i]**2/4*np.prod([factors[j]**2 for j in range(3) if j!=i])
 roots=poly.roots();starts=[]
 for rr in roots:
  if abs(rr.imag)<1e-7 and np.min(abs(rr.real-d))>1e-13:
   r=U@(beta/(2*(rr.real-d)));starts.append(np.r_[r,rr.real])
 # Independent multi-start stationarity solver, NOT constrained-complement searching.
 for r in fibonacci(384):starts.append(np.r_[r,r@(D@r+b/2)/scale])
 def fun(x):return np.r_[(D@x[:3]+b/2)/scale-x[3]*x[:3],(x[:3]@x[:3]-1)/2]
 def jac(x):return np.block([[D/scale-x[3]*np.eye(3),-x[:3,None]],[x[None,:3],np.zeros((1,1))]])
 stationary=[];attempts=[]
 for number,x0 in enumerate(starts):
  sol=optimize.root(fun,x0,jac=jac,tol=1e-11)
  residual=float(np.linalg.norm(fun(sol.x)));attempts.append(dict(start=x0,solution=sol.x,success=bool(sol.success),residual=residual,nfev=int(sol.nfev)))
  r=sol.x[:3]/np.linalg.norm(sol.x[:3])
  if residual<1e-8 and not any(np.linalg.norm(r-v['bloch'])<1e-6 for v in stationary):
   lam=float(r@(D@r+b/2));p=float(a+b@r+r@D@r);tangent=linalg.null_space(r[None,:]);curv=linalg.eigvalsh(-2*tangent.T@(D-lam*np.eye(3))@tangent/p)
   typ='minimum' if min(curv)>0 else 'maximum' if max(curv)<0 else 'saddle'
   c=canonical(A@coeff(r));stationary.append(dict(bloch=r,Q_coefficients=coeff(r),original_coefficients=c,purity=p,renyi2_nats=-np.log(p),lambda_multiplier=lam,tangent_S2_Hessian=curv,type=typ,stationarity_residual=np.linalg.norm(D@r+b/2-lam*r),global_max_purity_dual_margin=lam-linalg.eigvalsh(D)[-1]))
 stationary.sort(key=lambda v:v['renyi2_nats'])
 grid=fibonacci(20001);values=a+grid@b+np.einsum('ni,ij,nj->n',grid,D,grid)
 minima=[v for v in stationary if v['type']=='minimum'];C=np.column_stack([v['original_coefficients'] for v in minima]);frames[cut]=C
 apiC=np.asarray(search['coordinates']);apiR=np.array([bloch(c) for c in apiC.T]);basins=np.argmin([[np.linalg.norm(r-v['bloch']) for v in minima] for r in apiR],axis=1)
 api_distances=[float(np.linalg.norm(r-minima[k]['bloch'])) for r,k in zip(apiR,basins)]
 # Independent finite differences of purity in generic normalized complex coordinates.
 T=np.asarray(data['quartic_tensor']);rng=np.random.default_rng(731);quartic_differences=[]
 for _ in range(20):
  c=rng.normal(size=2)+1j*rng.normal(size=2);c/=np.linalg.norm(c);r=bloch(c)
  p0=np.einsum('i,j,k,l,ijkl->',c,c.conj(),c,c.conj(),T)
  quartic_differences.append(complex(p0-(a+b@r+r@D@r)))
 rec=dict(cut=cut,purity_constant=a,purity_linear=b,purity_quadratic=D,purity_quadratic_eigenvalues=linalg.eigvalsh(D),scale=scale,secular_polynomial_coefficients_ascending=poly.coef,secular_roots=roots,stationary_points=stationary,root_search_attempts=attempts,grid=dict(count=len(grid),minimum_S2=-np.log(max(values)),maximum_S2=-np.log(min(values))),API_basin_labels=basins,API_basin_counts=np.bincount(basins,minlength=len(minima)),API_bloch_distances=api_distances,quartic_vs_Bloch_differences=quartic_differences,candidate_coefficients_original=C,candidate_gram=C.conj().T@G@C,all_stationary_scope='Numerical roots of the complete quadratic-purity stationary equations on CP1, with independent 384-seed root search; not a rigorous interval certificate. Tangent curvatures use unit Bloch-angle coordinates.',coefficient_gauge='First nonzero original source coefficient positive real; labels in ascending S2 order; no anyon/vacuum identification.')
 save(cut+'_landscape.json',rec);results[cut]=rec
 print(cut,json.dumps(records.json_values({k:v for k,v in rec.items() if k in ['purity_constant','purity_linear','purity_quadratic','stationary_points','API_basin_counts','candidate_coefficients_original','candidate_gram']}),indent=2),flush=True)
C1,C2=frames['row'],frames['column'];X=C2.conj().T@G@C1
orig=load('saved_input_audit.json');R=np.asarray(orig['recorded_C4']['matrix']);Gs=np.asarray(orig['source_gram']);B=C1.conj().T@R@C1
# Physical projection of C4 source images into source span is G^-1 R, not idealized +/-i.
K=linalg.solve(Gs,R,assume_a='her');images=K@C1
match=[]
for perm in itertools.permutations(range(C2.shape[1])):
 pairs=[];phases=[];dist=[]
 for j,k in enumerate(perm):
  ov=np.vdot(C2[:,k],G@images[:,j]);phase=ov/abs(ov);phases.append(phase)
  dif=images[:,j]-phase*C2[:,k];dist.append(np.sqrt(max(0.,np.vdot(dif,G@dif).real)));pairs.append(ov)
 match.append(dict(permutation=perm,overlaps=pairs,phases=phases,projected_ray_residuals=dist,projected_residual_frobenius=np.linalg.norm(dist)))
match.sort(key=lambda x:x['projected_residual_frobenius']);best=match[0];C2aligned=C2[:,best['permutation']]*np.array(best['phases'])[None,:];Xaligned=C2aligned.conj().T@G@C1
fix=[]
for row in range(len(X)):
 for column in range(len(X)):
  fix.append(dict(anchor_row=row,anchor_column=column,**modular.phase_fixed_overlap(X,row=row,column=column)))
GA=C1.conj().T@G@C1;GB=C2.conj().T@G@C2
raw_candidates=np.asarray(searches['column']['original_coefficients']).conj().T@G @ np.asarray(searches['row']['original_coefficients'])
rec=dict(X21=X,X21_magnitudes=abs(X),source_gram=G,row_candidate_gram=GA,column_candidate_gram=GB,raw_all_attempts_X21=raw_candidates,raw_all_attempts_X21_magnitudes=abs(raw_candidates),X21_unitarity_defect=np.linalg.norm(X.conj().T @ X-np.eye(len(X))),metric_identity_defect=np.linalg.norm(X.conj().T @ linalg.solve(GB,X)-GA),X21_singular_values=linalg.svdvals(X),phase_fixed_branches=fix,phase_fixing_scope='All anchor rows and columns retained; no vacuum/Abelian label chosen. Finite nonorthogonality unchanged.',recorded_C4=orig['recorded_C4'],recorded_source_gram=Gs,active_C4_in_row_frame=B,active_C4_adjoint=B.conj().T,C4_cut_ray_matches=match,matched_X21=Xaligned,matched_X21_minus_active_adjoint=Xaligned-B.conj().T,matching_scope='Column rays independently optimized, then phase/permutation matched to projected recorded C4 images. Full C4 image error bounded by inherited eigenray residuals; no new action executed.',source_to_candidate_coefficients=frames,scope='Raw finite span observations, not an imposed MES basis, S, T, or complete ground projector.')
save('two_cut_overlap_analysis.json',rec)
print('OVERLAP',json.dumps(records.json_values({k:v for k,v in rec.items() if k not in ['raw_all_attempts_X21','raw_all_attempts_X21_magnitudes','recorded_C4']}),indent=2),flush=True)
