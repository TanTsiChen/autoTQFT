from honeycomb_tools import *
from equal_ladder_fast import action
f={0:0.,1:min(json.loads(Path('compatible_N1_43.json').read_text())['energies_h0'])};coverage=[]
for N in range(2,8):
    folder='torus43' if N<7 else 'torus43_charge7';r=json.loads(Path(f'{folder}/N{N:02d}_coverage.json').read_text());f[N]=min(e for b in r['blocks'] for e in b['energies']);coverage.append({'N':N,'physical_dimension':r['physical_dimension'],'sum_block_dimensions':r['sum_block_dimensions'],'native_residual_max':max(b['native_lowest_residual'] for b in r['blocks']),'counts':[len(b['energies']) for b in r['blocks']],'complete_ground_multiplicity_claimed':N<7 and r['groups'][0]['guarded_complete'],'blocks':[{'momentum':b['momentum'],'energies':b['energies'],'diagnostic':b['diagnostic'],'complete_block':b['complete_block']} for b in r['blocks']]})
M=24;lam=f[1];eta=1e-7;bounds=[];kinds=[]
for N in range(2*M+1):
    hole=2*M-N
    if N in f:bound=f[N]-(eta if N>=3 else 1e-11);kind=f'direct N{N}'
    elif hole in f:bound=f[hole]-(eta if hole>=3 else 1e-11);kind=f'antiunitary direct N{hole}'
    else:
      opts=[((lam-1e-12)*min(N,hole),'one-particle Gram')]
      for r in range(2,8):
        gamma=min(f[r]-eta,(lam-1e-12)*(r-1))
        for q,label in [(N,'particles'),(hole,'holes')]:
          if q>=r:opts.append((q*gamma/r,f'auxiliary r={r} {label}'))
      bound,kind=max(opts)
    bounds.append(bound);kinds.append(kind)
h=2.3;best=min(f,key=lambda n:f[n]+h*n);E=f[best]+h*best;energies=np.array(bounds)+h*np.arange(2*M+1);unknown=[n for n in range(2*M+1) if n!=best and energies[n]<=E+eta];lo,lc=max(((f[best]+eta-bounds[n])/(n-best),n) for n in range(best+1,2*M+1));hi,uc=min(((bounds[n]-f[best]-eta)/(best-n),n) for n in range(best));gap,competitor=min((f[n]+h*n-E,n) for n in f if n!=best);out={'N':best,'M':M,'h':h,'E':E,'known_f':f,'lambda':lam,'gamma7':min(f[7],6*lam),'all_f_lower_estimates':bounds,'all_E_lower_estimates':energies,'bound_source':kinds,'unresolved_other_charges':unknown,'charge_gap_numerical':gap,'charge_gap_competitor':competitor,'unknown_charge_gap_lower_estimate':min(energies[n]-E for n in range(2*M+1) if min(n,2*M-n)>7),'sufficient_field_interval':[lo,hi],'limiting_bound_charges':[lc,uc],'energy_allowance':eta,'pair_binding':f[2]-2*f[1],'scope':'All49 charge competition at h2.3; central minima only bounded. Exact auxiliary algebra conditional on numerical lowest-state assignments, allowance1e-7 not rigorous enclosure. N7 requested1 per block: no complete neutral multiplicity claim.'};dump('torus43_global_field.json',out);dump('torus43_spectral_quality.json',coverage);print('GLOBAL43',out,flush=True)
# Independent random-action comparison at the new largest coordinate size.
d=definition(L=(4,3));H=Hamiltonian(interpret(d));rng=np.random.default_rng(74543);checks=[]
for N,k in [(6,(0,0)),(7,(3,2))]:
    t=time.time();space=H.translations([0,1],charges=[[0,1,2]]*48 if False else [[0,1,2]]*24,target=[N]);native,c=space.sector(k);fast=action(d,c,N);v=rng.normal(size=(native.shape[0],2))+1j*rng.normal(size=(native.shape[0],2));v/=np.linalg.norm(v,axis=0);av=native @ v;fv=fast @ v;err=np.linalg.norm(av-fv);assert err<1e-10;checks.append({'N':N,'momentum':k,'physical_dimension':len(space.indices),'block_dimension':native.shape[0],'random_column_native_fast_error':err,'Hermitian_bilinear_error':abs(np.vdot(v[:,0],fv[:,1])-np.vdot(fv[:,0],v[:,1])),'seconds':time.time()-t});print('LARGE_ACTION',checks[-1],flush=True)
dump('large_action_audit43.json',checks)
