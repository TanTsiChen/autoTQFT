from physical_observables import *
from itertools import combinations,product
start=time.time();checks=[]
# Auxiliary hard-core action and exact triplet embedding, independently constructed small reference.
d=definition();edges,dens,T,p=literal(d);hist=json.loads(Path('compatible_N1_records.json').read_text());lam22=min(hist[0]['energies_h0']);ref=json.loads(Path('torus22/summary.json').read_text())['all_f']
for r in [2,3]:
    masks=sorted(sum(1<<i for i in c) for c in combinations(range(16),r));lookup={a:i for i,a in enumerate(masks)};K=np.zeros((len(masks),len(masks)),complex)
    for col,m in enumerate(masks):
      for i in range(8):
       for j in range(8):
        if i==j or abs(T[i,j])<1e-14:continue
        for a in [2*i,2*i+1]:
         for b in [2*j,2*j+1]:
          if ((m>>b)&1) and not ((m>>a)&1):K[lookup[m^(1<<a)^(1<<b)],col]+=T[i,j]/2
    physical,rows=dense_literal(d,r);occ=digits(rows,8);J=np.zeros((len(masks),len(rows)))
    for col,o in enumerate(occ):
      doubles=sum((3<<(2*i)) for i,n in enumerate(o) if n==2);singles=[i for i,n in enumerate(o) if n==1]
      for picks in product([0,1],repeat=len(singles)):
        m=doubles+sum(1<<(2*i+a) for i,a in zip(singles,picks));J[lookup[m],col]=2.**(-len(singles)/2)
    err=np.linalg.norm(K @ J-J @ physical);assert err<1e-10
    g=eigh(K,eigvals_only=True,subset_by_index=(0,0))[0];gamma=min(ref[r],lam22*(r-1));test=[ref[N]-N*gamma/r for N in range(r,17)];assert min(test)>-1e-9
    checks.append({'r':r,'aux_dimension':len(masks),'physical_dimension':len(rows),'triplet_intertwiner_error':err,'isometry_error':np.linalg.norm(J.T @ J-np.eye(len(rows))),'g_aux':g,'physical_f_r':ref[r],'singlet_sector_lower_bound':lam22*(r-1),'gamma':gamma,'all_N_physical_minus_bound':test})
dump('few_particle_bound_checks.json',checks)
# Current original33 results must exist before this command is submitted.
sum33=json.loads(Path('seed33_dilute/field_summary.json').read_text());f={int(k):v for k,v in sum33['known_f'].items()};lam=sum33['lambda'];delta=sum33['coefficient_mode_gap'];eta=1e-7
b=[];kinds=[]
for N in range(37):
    hole=36-N
    if N in f:bound=f[N]-(eta if N>=3 else 1e-11);kind=f'direct N{N}'
    elif hole in f:bound=f[hole]-(eta if hole>=3 else 1e-11);kind=f'antiunitary direct N{hole}'
    else:
      options=[(lam*min(N,hole)-1e-10,'lambda bound')]
      for r in range(2,7):
        gamma=min(f[r]-eta,(lam-1e-12)*(r-1))
        for q,label in [(N,'particles'),(hole,'holes')]:
          if q>=r:options.append((q*gamma/r,f'auxiliary r={r} {label}'))
      bound,kind=max(options)
    b.append(bound);kinds.append(kind)
h=2.3;bestN=min(f,key=lambda N:f[N]+h*N);E=f[bestN]+h*bestN;lower=np.array(b)+h*np.arange(37);exclude=[N for N in range(37) if N!=bestN and lower[N]>E+eta]
lo,lc=max(((f[bestN]+eta-b[m])/(m-bestN),m) for m in range(bestN+1,37));hi,uc=min(((b[m]-f[bestN]-eta)/(bestN-m),m) for m in range(bestN))
charge_gap=min(f[n]+h*n-E for n in f if n!=bestN)
rec={'N':bestN,'M':18,'h':h,'E':E,'known_f':f,'all_f_lower_estimates':b,'bound_source':kinds,'all_E_lower_estimates':lower,'excluded_other_charges':exclude,'unresolved_other_charges':[n for n in range(37) if n!=bestN and n not in exclude],'energy_allowance':eta,'charge_gap_numerical':charge_gap,'charge_gap_competitor':min((n for n in f if n!=bestN),key=lambda n:f[n]+h*n),'sufficient_field_interval':[lo,hi],'limiting_bound_charges':[lc,uc],'coverage_qualification':'Auxiliary bound exact as algebra; f_r numerical lowest-state assignments with 1e-7 allowance, not rigorous spectral enclosures.'};dump('seed33_global_field.json',rec);print('GLOBAL33',rec,flush=True)
# Analytic onset states and numerical neutral coverage; no N1 eigensolve.
d=definition(L=(3,3));edges,dens,T,p=literal(d);M=18;va=np.zeros(M,complex);vb=va.copy()
for y in range(3):
 for x in range(3):
  va[2*(3*y+x)]=np.exp(-2j*np.pi*(2*x+y)/3)/3
  vb[2*(3*y+x)+1]=np.exp(-2j*np.pi*(x+2*y)/3)/3
H=Hamiltonian(interpret(d));A,rows=H.sector([[0,1,2]]*18,[2]);oc=digits(rows,18);psi=np.zeros(len(rows),complex)
for r,o in enumerate(oc):
 sites=np.where(o==1)[0]
 if len(sites)==2:
  i,j=sites;psi[r]=va[i]*vb[j]+vb[i]*va[j]
psi/=np.linalg.norm(psi);V,basis,rr=vectors.load('seed33_dilute/N02_k00_states.npz');analytic={'lambda':lam,'delta':delta,'A_mode_momentum':[2,1],'B_mode_momentum':[1,2],'one_particle_residuals':[np.linalg.norm(T @ v-lam*v) for v in [va,vb]],'N2_residual':np.linalg.norm(A @ psi-2*lam*psi),'N2_overlap_ED_abs':abs(np.vdot(V[:,0],psi)),'sufficient_N2_field_interval':[-lam-delta/9,-lam],'midpoint_field':-lam-delta/18,'midpoint_charge_gap':delta/18,'onset_charge_multiplicities':{'0':1,'1':2,'2':1},'saturation_charge_multiplicities':{'34':1,'35':2,'36':1}};dump('seed33_exact_onset_checks.json',analytic)
# Physical contraction of ground doublet, complete low-eight and low-nine groups, plus exact N2.
obs=[]
for N,q in [(2,1),(4,1),(4,2),(4,8),(4,9)]:
    W,rows,ids=window('seed33_dilute',N,q);r=measure(d,W,rows,{'source_columns':ids,'selected_N':N,'q':q,'ground_status':'true complete ground group' if (N,q)==(4,2) else ('one ray in degenerate ground group' if (N,q)==(4,1) else 'explicit neutral or field window')})
    dump(f'observations/seed33_N{N:02d}_q{q}.json',r);obs.append({k:r[k] for k in ['identity','q','N','M','total_D','mean_Sz2','density_scalar_defect','D_scalar_defect','max_bond_scalar_defect','max_current_scalar_defect','rho_B_eigenvalues','rho_pair_eigenvalues','connected_density_eigenvalues','coherent_continuity_error','rho_trace_error','pair_trace_error','energy_contraction_trace']});print('OBS33',N,q,r['density_scalar_defect'],r['max_bond_scalar_defect'],flush=True)
# Balanced fields are actually selected by completed all-charge envelopes; no fresh solve.
for folder,N in [('torus22',8),('torus32',12)]:
    dd=json.loads(Path(folder+'/instance.json').read_text())
    if folder=='torus22':W,bas,rows=vectors.load('torus22/N08_states.npz');W=W[:,:1];ids={'file':'torus22/N08_states.npz','column':0}
    else:W,rows,ids=window(folder,N,1)
    r=measure(dd,W,rows,{'field':0,'source_columns':ids,'all_charge_selected_N':N});dump(f'observations/{folder}_balanced.json',r);obs.append({k:r[k] for k in ['identity','N','M','total_D','mean_Sz2','rho_B_eigenvalues','rho_pair_eigenvalues','connected_density_eigenvalues','coherent_continuity_error','energy_contraction_trace']})
dump('observations/seed_and_balanced_summary.json',{'observations':obs,'seconds':time.time()-start})
