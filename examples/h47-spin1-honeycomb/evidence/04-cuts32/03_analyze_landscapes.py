"""Full CP1 (Bloch sphere) Renyi-2 extrema and unfitted physical overlaps."""
from cut_tools import *
from scipy.optimize import minimize, root, brentq
from scipy.linalg import null_space
start=time.monotonic()
labels=['strip16','strip8','termination16','diagonal16','rotated16','diagonal16_independent']
measure={s:read('measured_'+s+'.json') for s in labels}
ret=read('retained_pair_recheck.json');G=np.array(ret['primary_gram']);energies=np.array(ret['primary']['physical_energies'][:2])
sym=read(OLD/'N8_k00_symmetry_order.json');local=read(OLD/'N8_k00_coherent.json');U=np.array(sym['symmetry']['C3']['matrix'])
obs={r['name']:np.array(r['projected']['matrix']) for r in sym['order']}
for r in local['bond_current_representatives']:
 if r['kind']=='D1':
  direction=[(0,0),(-1,0),(0,-1)].index(tuple(r['lift'][2:4]));obs['D1_b'+str(direction)]=np.array(r['bond']['matrix'])
for r in local['density_representatives'][:1]:obs['density_A']=np.array(r['matrix'])
for r in local['double_representatives'][:1]:obs['double_A']=np.array(r['matrix'])

sigma=np.array([np.eye(2),[[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]]],complex)/2

def c_of(n):
 n=n/np.linalg.norm(n);z=np.clip(n[2],-1,1);c0=np.sqrt((1+z)/2)
 c=np.array([c0,(n[0]+1j*n[1])/(2*c0)],complex) if c0>1e-10 else np.array([0,1],complex)
 return c/np.linalg.norm(c)
def pof(T,c,g=G):return float(contract(T,c).real/(np.vdot(c,g @ c).real**2))
def expectation(M,c,g=G):return float((np.vdot(c,M @ c)/np.vdot(c,g @ c)).real)
def op_record(M):
 ev,V=np.linalg.eigh((M+M.conj().T)/2)
 return dict(matrix=M,eigenvalues=ev,eigenvectors=V,scalar_part=np.trace(M)/2,traceless_opnorm=float((ev[-1]-ev[0])/2))

def cut_operators(r):
 count=np.array(r['crossing_D1_direction_counts'],float);w=count-count.mean()
 B=sum(count[i]*obs['D1_b'+str(i)] for i in range(3))/count.sum()
 out={'cross_boundary_D1_mean':op_record(B)}
 if np.linalg.norm(w)>1e-12:
  w/=np.linalg.norm(w);O=sum(w[i]*obs['D1_b'+str(i)] for i in range(3));out['D1_geometry_anisotropy']={**op_record(O),'weights':w,'definition':'Sum_delta w_delta b_delta, w=(crossing_counts-mean)/Euclidean_norm. Fixed by boundary geometry, not fitted to entropy rays.'}
 return out

def landscape(label):
 m=measure[label];T=np.array(m['left_cut_tensor']);g=np.array(m['gram']);Hraw=np.einsum('uab,vcd,abcd->uv',sigma,sigma,T);H=(Hraw.real+Hraw.real.T)/2;Q=H[1:,1:];a=H[0,1:];ev,V=np.linalg.eigh(Q)
 p=lambda n:float(H[0,0]+2*a @ n+n @ Q @ n)
 seed=[s*V[:,i] for i in range(3) for s in [-1,1]]
 for k in range(512):
  z=1-2*(k+.5)/512;phi=k*np.pi*(3-np.sqrt(5));seed.append(np.array([np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z]))
 stationary=[];failures=[];candidates=0
 def equations(x):
  n=x[:3];lam=x[3];return np.r_[Q @ n+a-lam*n,np.dot(n,n)-1]
 def collect(n,source):
  x=root(equations,np.r_[n,n @ (Q @ n+a)],tol=1e-12);n=x.x[:3];lam=x.x[3]
  if np.linalg.norm(equations(x.x))>1e-10 or abs(np.linalg.norm(n)-1)>1e-8:return False
  n/=np.linalg.norm(n)
  if any(np.linalg.norm(n-r['bloch_vector'])<1e-6 for r in stationary):return True
  b=null_space(n[None,:]);curv=np.linalg.eigvalsh(2*b.T @ (Q-lam*np.eye(3)) @ b);c=c_of(n);purity=pof(T,c,g)
  tp='entropy_local_minimum' if max(curv)<-1e-10 else 'entropy_local_maximum' if min(curv)>1e-10 else 'saddle_or_degenerate'
  oo={k:expectation(M,c,g) for k,M in obs.items()}
  nem=np.array([oo['D1_nematic_x'],oo['D1_nematic_y']]);geometry_ops=cut_operators(m['cut'])
  stationary.append(dict(bloch_vector=n,coefficients=c,physical_norm=np.vdot(c,g @ c),type=tp,purity=purity,S2_nats=-np.log(purity),energy=float(np.sum(abs(c)**2*energies)),tangent_stationarity_residual=float(np.linalg.norm(Q @ n+a-lam*n)),purity_tangent_curvatures=curv,entropy_tangent_curvatures=-curv/purity,lagrange_multiplier=lam,global_purity_maximum_certificate_margin=lam-ev[-1],global_purity_minimum_certificate_margin=ev[0]-lam,projected_observables=oo,nematic_magnitude=np.linalg.norm(nem),nematic_angle_radians=np.arctan2(nem[1],nem[0]),geometry_operator_comparison={k:dict(expectation=expectation(o['matrix'],c,g),eigenvector_overlaps=np.array(o['eigenvectors']).conj().T @ c,overlap_abs_squared=abs(np.array(o['eigenvectors']).conj().T @ c)**2) for k,o in geometry_ops.items()},found_by=source))
  return True
 for sign in [-1,1]:
  for j,n0 in enumerate(seed):
   opt=minimize(lambda n:sign*p(n),n0,jac=lambda n:sign*2*(a+Q @ n),method='SLSQP',constraints=[dict(type='eq',fun=lambda n:np.dot(n,n)-1,jac=lambda n:2*n)],options=dict(ftol=1e-14,maxiter=400))
   candidates+=1
   if not collect(opt.x/np.linalg.norm(opt.x),f'sphere optimization sign={sign}, start={j}'):failures.append(dict(sign=sign,start=j,message=str(opt.message)))
 # Root searches additionally expose saddles; they do not presume a count.
 for j,n0 in enumerate(seed):collect(n0,f'stationarity root start={j}')
 stationary.sort(key=lambda r:r['S2_nats']);mins=[r for r in stationary if r['type']=='entropy_local_minimum'];maxs=[r for r in stationary if r['type']=='entropy_local_maximum']
 assert mins and maxs
 globalmin=min(mins,key=lambda r:r['S2_nats']);globalmax=max(maxs,key=lambda r:r['S2_nats'])
 assert globalmin['global_purity_maximum_certificate_margin']>-1e-10 and globalmax['global_purity_minimum_certificate_margin']>-1e-10
 C=np.stack([r['coefficients'] for r in mins],axis=1)
 # Equal-weight circle only; stationary phases are found without treating it
 # as the whole coherent space.
 def phip(phi):return p(np.array([np.cos(phi),np.sin(phi),0]))
 def dphi(phi):return 2*(-a[0]*np.sin(phi)+a[1]*np.cos(phi))+(Q[1,1]-Q[0,0])*np.sin(2*phi)+2*Q[0,1]*np.cos(2*phi)
 phis=np.linspace(0,2*np.pi,8193);roots=[]
 for lo,hi in zip(phis[:-1],phis[1:]):
  if dphi(lo)*dphi(hi)<0:
   z=brentq(dphi,lo,hi,xtol=1e-14)
   if not any(abs(z-x)<1e-8 for x in roots):roots.append(z)
 phase=[dict(phi=z,purity=phip(z),S2_nats=-np.log(phip(z))) for z in roots]
 mix=float(np.einsum('ab,cd,abcd->',np.eye(2)/2,np.eye(2)/2,T).real/(np.trace(g).real/2)**2)
 random=np.random.default_rng(20116).normal(size=(200,3));random/=np.linalg.norm(random,axis=1)[:,None]
 quadratic_error=max(abs(pof(T,c_of(n),g)-p(n)) for n in random)
 result=dict(label=label,source='measured_'+label+'.json',cut=m['cut'],gram=g,left_cut_tensor=T,purity_Bloch_quadratic=H,Bloch_Q_eigenvalues=ev,Bloch_Q_eigenvectors=V,raw_Bloch_imaginary_error=np.max(abs(Hraw.imag)),quadratic_vs_tensor_max_error=quadratic_error,search=dict(Bloch_sphere_starts=len(seed),optimization_signs=[-1,1],objective_tolerance=1e-14,stationarity_refinement='root on Qn+a=lambda n and n.n=1',root_tolerance=1e-12,unresolved_optimizations=failures,scope='Full CP1, not fixed-weight phase scan. All distinct stationary points found from covering starts are retained. Numeric global certificates identify global extrema; no formal interval proof or imposed minimum count.'),stationary_points=stationary,entropy_local_minima=mins,entropy_local_maxima=maxs,global_entropy_minimum=globalmin,global_entropy_maximum=globalmax,full_space_entropy_contrast=globalmax['S2_nats']-globalmin['S2_nats'],minimum_Gram=C.conj().T @ g @ C,eigenray_S2_nats=[-np.log(pof(T,np.eye(2,dtype=complex)[:,j],g)) for j in range(2)],equal_weight_phase_stationary_points=phase,equal_weight_phase_S2_min=min(r['S2_nats'] for r in phase),equal_weight_phase_S2_max=max(r['S2_nats'] for r in phase),equal_incoherent_mixture_reduced_purity=mix,equal_incoherent_mixture_reduced_S2_nats=-np.log(mix),mixture_scope='Reduced entropy of mixed total state, NOT pure-state entanglement.',geometry_projected_operators=cut_operators(m['cut']))
 dump('landscape_'+label+'.json',result)
 print('LANDSCAPE',label,'mins',[(r['S2_nats'],r['bloch_vector'].tolist(),r['nematic_angle_radians']) for r in mins],'max',globalmax['S2_nats'],'Gram',abs(C.conj().T @ g @ C).tolist(),flush=True)
 return result

results={s:landscape(s) for s in labels}
comparisons=[]
for l in labels[:-1]:
 A=np.stack([r['coefficients'] for r in results[l]['entropy_local_minima']],axis=1)
 for r in labels[:-1]:
  B=np.stack([z['coefficients'] for z in results[r]['entropy_local_minima']],axis=1);X=A.conj().T @ G @ B
  onleft=[-np.log(pof(np.array(results[l]['left_cut_tensor']),c)) for c in B.T]
  comparisons.append(dict(bra_cut=l,ket_cut=r,raw_overlap=X,abs_overlap=abs(X),abs_squared_overlap=abs(X)**2,ket_minima_S2_on_bra_cut=onleft,ket_global_minimum_excess_over_bra_global_minimum=onleft[0]-results[l]['global_entropy_minimum']['S2_nats']))
# Symmetry is a consistency control, not independent inequivalent geometry.
T=np.array(results['strip16']['left_cut_tensor']);adj=U.conj().T
predicted=np.einsum('ia,jb,kc,ld,ijkl->abcd',adj,adj.conj(),adj,adj.conj(),T)
rot_error=np.max(abs(predicted-np.array(results['rotated16']['left_cut_tensor'])))
A=np.stack([r['coefficients'] for r in results['strip16']['entropy_local_minima']],axis=1);B=np.stack([r['coefficients'] for r in results['rotated16']['entropy_local_minima']],axis=1)
I=np.stack([r['coefficients'] for r in results['diagonal16_independent']['entropy_local_minima']],axis=1);D=np.stack([r['coefficients'] for r in results['diagonal16']['entropy_local_minima']],axis=1)
ind_overlap=D.conj().T @ np.array(ret['phase_aligned_cross_overlap']) @ I
state_check=dict(tensor_max_difference=np.max(abs(np.array(results['diagonal16_independent']['left_cut_tensor'])-np.array(results['diagonal16']['left_cut_tensor']))),raw_minimum_overlap=ind_overlap,global_minimum_S2_difference=results['diagonal16_independent']['global_entropy_minimum']['S2_nats']-results['diagonal16']['global_entropy_minimum']['S2_nats'],global_maximum_S2_difference=results['diagonal16_independent']['global_entropy_maximum']['S2_nats']-results['diagonal16']['global_entropy_maximum']['S2_nats'],same_label_minimum_coefficient_distance=[np.linalg.norm(I[:,j]-D[:,j]*np.vdot(D[:,j],I[:,j])/abs(np.vdot(D[:,j],I[:,j]))) for j in range(min(I.shape[1],D.shape[1]))])
dump('cross_cut_comparisons.json',dict(overlap_convention='row=bra minimum, column=ket minimum; minima ordered by increasing S2 on their own cut; c0 nonnegative real gauge. No orthogonalization or unitary/target fitting.',comparisons=comparisons,C3_control=dict(projected_action=U,source=str(OLD/'N8_k00_symmetry_order.json'),predicted_vs_direct_rotated_tensor_error=rot_error,direct_minima_bra_transport_of_original_minima=B.conj().T @ G @ U @ A,symmetry_leakage=sym['symmetry']['C3']['unretained_component_norm']),independent_state_check=state_check,scope='Raw nonorthogonal minima and actual same-physical-frame ray overlaps. A basis change is not ray stability or modular identification.'))
with Path('cut_summary.tsv').open('x') as f:
 f.write('cut\tminimum_index\tS2_nats\tenergy\tz\tnematic_x\tnematic_y\tnematic_magnitude\tnematic_angle\tglobal_S2_max\tcontrast\teigenray0_S2\teigenray1_S2\tphase_scan_min\tphase_scan_max\tmixed_reduced_S2\n')
 for label in labels:
  r=results[label]
  for j,m in enumerate(r['entropy_local_minima']):
   vals=[label,j,m['S2_nats'],m['energy'],m['bloch_vector'][2],m['projected_observables']['D1_nematic_x'],m['projected_observables']['D1_nematic_y'],m['nematic_magnitude'],m['nematic_angle_radians'],r['global_entropy_maximum']['S2_nats'],r['full_space_entropy_contrast'],*r['eigenray_S2_nats'],r['equal_weight_phase_S2_min'],r['equal_weight_phase_S2_max'],r['equal_incoherent_mixture_reduced_S2_nats']]
   f.write('\t'.join(map(str,vals))+'\n')
print('SYMMETRY_TENSOR_ERROR',rot_error,'INDEPENDENT_CHECK',state_check,flush=True)
print('ANALYSIS_DONE',time.monotonic()-start,flush=True)
