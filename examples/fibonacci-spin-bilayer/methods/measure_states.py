"""Magnetic observables of the actual new-H states; no parent-frame overlaps."""
from bilinear_common import *

def pair_products(model,layer0,layer1,dx,dy):
 pp=[]
 for y in range(3):
  for x in range(3):
   i=2*(3*y+x)+layer0;j=2*(3*((y+dy)%3)+(x+dx)%3)+layer1
   assert i!=j
   mat=lambda k,o:np.asarray(model.spaces[model.assignment[k]].matrix(o),complex)
   for coef,a,b in [(1.,'o4','o4'),(.5,'o0','o1'),(.5,'o1','o0')]:
    pp.append((coef/9,tuple(sorted([(i,mat(i,a)),(j,mat(j,b))]))))
 return pp

def measure(M,code,label):
 start=time.time();E=np.load(WORK/(label+'_energies.npy'));V=np.load(WORK/(label+'_vectors.npy'))
 assert V.dtype==np.complex128
 raw,model,H,products,dense,parts,audit=prepare();c=coordinates(M,code)
 n=np.sum(abs(V)**2,axis=0);rec=dict(energies=E,total_M=M,momentum=c.momenta,norms_squared=n,gram=V.conj().T@V,model_sha256=digest(WORK/'model_lambda1_3x3.json'),precision='complex128/float64',state_source=label+'_vectors.npy')
 def emit(stage,**kw):print(json.dumps(records.json_values(dict(stage=stage,label=label,elapsed=time.time()-start,**kw))),flush=True)
 def observe_products(pp):
  Y=action(pp,c)@V
  means=np.sum(V.conj()*Y,axis=0)/n
  return Y,means
 emit('start',count=len(E))
 for name,fun,phase in [('Tx',lambda x,y:((x+1)%3,y),np.exp(2j*np.pi*c.momenta[0]/3)),('Ty',lambda x,y:(x,(y+1)%3),np.exp(2j*np.pi*c.momenta[1]/3))]:
  Y=symmetry_action(H,c,fun)(V)
  rec[name]=dict(matrix=V.conj().T@Y,assigned_eigenvalue=phase,eigenray_residuals=np.linalg.norm(Y-phase*V,axis=0)/np.sqrt(n))
 if code=='00':
  rot=symmetry_action(H,c,lambda x,y:((-y)%3,x));Y=rot(V)
  mu=np.sum(V.conj()*Y,axis=0)/n;roots=np.array([1,1j,-1,-1j]);chosen=roots[np.argmin(abs(mu[:,None]-roots),axis=1)]
  rec['C4']=dict(matrix=V.conj().T@Y,expectations=mu,nearest_roots=chosen,eigenray_residuals=np.linalg.norm(Y-chosen*V,axis=0)/np.sqrt(n),fourth_power_residuals=np.linalg.norm(rot(rot(rot(Y)))-V,axis=0)/np.sqrt(n))
 else:rec['C4']=dict(scope='Four-member momentum star, no single-ray C4 eigenvalue')
 Y,mu=observe_products(spin_products(model));S=np.rint((np.sqrt(1+4*np.maximum(0.,mu.real))-1)/2).astype(int)
 rec['total_spin']=dict(spin2_means=mu,nearest_integer_S=S,spin2_eigenray_residuals=np.linalg.norm(Y-V*(S*(S+1)),axis=0)/np.sqrt(n),centered_norm_squared=np.linalg.norm(Y-V*mu,axis=0)**2/n,projected_S2=V.conj().T@Y)
 emit('spin',total_spin=rec['total_spin'])
 for name,sites in [('SA2',range(0,18,2)),('SB2',range(1,18,2))]:
  Y,mu=observe_products(spin_products(model,sites));rec[name]=dict(means=mu,centered_norm_squared=np.linalg.norm(Y-V*mu,axis=0)**2/n,residual_to_layer_spin_half=np.linalg.norm(Y-.75*V,axis=0)/np.sqrt(n))
 energy={}
 for name in ['HA','HB','V']:
  Y,mu=observe_products(parts[name]);energy[name]=dict(means=mu,centered_norm_squared=np.linalg.norm(Y-V*mu,axis=0)**2/n)
 rec['Hamiltonian_parts']=energy
 rec['parts_energy_sum_minus_E']=sum(energy[name]['means'] for name in energy)-E
 corr={};displacements=[(1,0),(0,1),(1,1),(1,2)]
 for name,layer,onsite in [('AA',0,3.75),('BB',1,.75)]:
  vals=np.empty((9,len(E)),complex);vals[0]=onsite
  for dx,dy in displacements:
   Y,mu=observe_products(pair_products(model,layer,layer,dx,dy));vals[3*dy+dx]=mu;vals[3*((-dy)%3)+(-dx)%3]=mu
  corr[name]=vals
 vals=np.empty((9,len(E)),complex)
 for dy in range(3):
  for dx in range(3):
   Y,mu=observe_products(pair_products(model,0,1,dx,dy));vals[3*dy+dx]=mu
 corr['AB']=vals
 rec['correlations']=dict(definition='C_XY(r)=(1/9) sum_i <J_X(i).J_Y(i+r)>; no disconnected subtraction, physical spin matrices, r=y*3+x',values=corr)
 sf={};qs=[(qx,qy) for qy in range(3) for qx in range(3)]
 fourier=np.array([[np.exp(2j*np.pi*(qx*x+qy*y)/3) for y in range(3) for x in range(3)] for qx,qy in qs])
 for name in corr:sf[name]=fourier@corr[name]
 sf['total']=sf['AA']+sf['BB']+2*sf['AB'].real
 rec['structure_factors']=dict(definition='S_XY(q)=(1/9)<J_X(q).J_Y(-q)>=sum_r exp(+i q.r) C_XY(r), J(q)=sum_i exp(-i q.i) J(i); total means both layers added per rung',momenta=qs,values=sf)
 filt=np.array([np.cos(np.pi*qx/3)**2*np.cos(np.pi*qy/3)**2 for qx,qy in qs])
 groups={'uniform':[0],'axis':[1,2,3,6],'diagonal':[4,5,7,8]}
 transfer={name:sum(filt[i]*sf['AB'][i] for i in ix) for name,ix in groups.items()}
 rec['interlayer_transfer_expectations']=dict(definition='V_group=sum_q_in_group cos²(qx/2) cos²(qy/2) S_AB(q); q is internal transfer, not total state momentum',values=transfer,V0=transfer['uniform'],Vperp=transfer['axis']+transfer['diagonal'])
 rec['consistency']=dict(SA2_from_correlations_minus_direct=9*sf['AA'][0]-rec['SA2']['means'],SB2_from_correlations_minus_direct=9*sf['BB'][0]-rec['SB2']['means'],S2_from_correlations_minus_direct=9*sf['total'][0]-rec['total_spin']['spin2_means'],V_fourier_minus_direct=sum(transfer.values())-energy['V']['means'],max_correlation_imaginary=max(maxabs(a.imag) for a in corr.values()))
 rec['elapsed_seconds']=time.time()-start
 save(WORK/(label+'_measurements.json'),rec)
 emit('complete',energies=E,spin=rec['total_spin']['nearest_integer_S'],SA2=rec['SA2']['means'],SB2=rec['SB2']['means'],energy_parts={name:energy[name]['means'] for name in energy},transfer=transfer)
 return rec
