from physical_observables import *
from itertools import product
import importlib

def matrix(x):return np.array([[complex(z['real'],z['imag']) if isinstance(z,dict) else z for z in row] for row in x],complex)

def bloch_lower(d):
    edges,dens,T,p=literal(d);Lx,Ly=d['instance']['shape'];M=len(T);P=np.zeros_like(T);es=[];blocks=[]
    for kx,ky in product(range(Lx),range(Ly)):
      F=np.zeros((M,2),complex)
      for y in range(Ly):
       for x in range(Lx):
        for s in [0,1]:F[2*(y*Lx+x)+s,s]=np.exp(-2j*np.pi*(kx*x/Lx+ky*y/Ly))/np.sqrt(Lx*Ly)
      t=F.conj().T @ T @ F;center=np.trace(t).real/2;z=t-center*np.eye(2);rad=np.sqrt(np.trace(z @ z).real/2);projector=(np.eye(2)-z/rad)/2;P+=F @ projector @ F.conj().T;es.extend([center-rad,center+rad]);blocks.append({'k':[kx,ky],'matrix':t,'lower_energy':center-rad,'upper_energy':center+rad,'intertwiner_error':np.linalg.norm(T @ F-F @ t)})
    return P,T,sorted(es),blocks

# Stronger source compatibility check: native historical action in N1, no eigensolve and no arrays imported.
audit=[];hist=json.loads(Path('compatible_N1_records.json').read_text())
for r in hist:
    old=json.loads(Path(r['source']).read_text())['instance'];L=tuple(r['L']);new=definition(L=L);native=Hamiltonian(interpret(old));op,rows=native.sector([[0,1,2]]*(2*L[0]*L[1]),[1]);a,rr=dense_literal(new,1);assert np.array_equal(rows,rr)
    h0=number(old['instance']['parameters']['p4']);err=np.linalg.norm(op @ np.eye(len(rows))-h0*np.eye(len(rows))-a);assert err<1e-11
    agrees={key:old.get(key)==new.get(key) for key in ['lattice','domains','terms','assignment','reference_order']};P,T,es,blocks=bloch_lower(new);hist_err=np.max(abs(np.array(es)-r['energies_h0']))
    audit.append({'L':L,'historical_source':r['source'],'native_N1_action_error':err,'structural_agreement':agrees,'analytic_Bloch_spectrum_comparison':hist_err,'Bloch_blocks':blocks,'lower_projector_error':np.linalg.norm(P @ P-P)})
dump('N1_source_and_Bloch_audit.json',audit)
# Explicit ordinary microscopic permutations on 3x3; rotation around A, inversion around A-B midpoint.
d=definition(L=(3,3));H=Hamiltonian(interpret(d));edges,dens,T,p=literal(d)
destinations={}
for label in ['C3','inversion']:
    dest=[]
    for y in range(3):
     for x in range(3):
      for s in [0,1]:
       if label=='C3':xx,yy,ss=-x-y-s,x,s
       else:xx,yy,ss=-x,-y,1-s
       dest.append(2*((yy%3)*3+xx%3)+ss)
    destinations[label]=dest
sym=[]
for q in [2,8,9]:
    W,rows,ids=window('seed33_dilute',4,q)
    for label,dest in destinations.items():
      image,bas,rs=vectors.permute(W,H.basis,np.argsort(dest),indices=rows);assert np.array_equal(rs,rows)
      C=W.conj().T @ image;leak=np.linalg.norm(image-W @ C,axis=0);sym.append({'q':q,'operation':label,'destination_factors':dest,'coefficient_symmetry_error':np.linalg.norm(T[np.ix_(dest,dest)]-T),'matrix':C,'column_leakage':leak,'source_columns':ids})
# Complex antiunitary check on an independent random vector, not a solve.
a,rows=H.sector([[0,1,2]]*18,[4]);b,highrows=H.sector([[0,1,2]]*18,[32]);assert np.array_equal(highrows,3**18-1-rows[::-1]);rng=np.random.default_rng(30105);v=rng.normal(size=(len(rows),2))+1j*rng.normal(size=(len(rows),2));v/=np.linalg.norm(v,axis=0);anti=np.linalg.norm(b @ v[::-1].conj()-(a @ v)[::-1].conj());assert anti<1e-10
dump('microscopic_symmetry.json',{'operations':sym,'antiunitary_complex_N4_to_N32_error':anti,'warning':'Microscopic C3 and inversion, not modular S or T.'})
# Finite kinetic diagnostics on original complete physical states; projection only in measurement.
kin=[]
for path in sorted(Path('observations').glob('*.json')):
    r=json.loads(path.read_text())
    if 'rho_B' not in r:continue
    M=r['M'];L={8:(2,2),12:(3,2),18:(3,3)}[M];dd=definition(L=L);P,T,es,bl=bloch_lower(dd);rho=matrix(r['rho_B']);pair=matrix(r['rho_pair']);pop=float(np.trace(P @ rho.T).real);trace=float(np.trace(rho).real)
    kin.append({'source':str(path),'N':r['N'],'M':M,'q':r['q'],'physical_density':r['N']/M,'mean_Sz':r['N']/M-1,'Dtot':r['total_D'],'rho_B_trace':trace,'largest_B_occupation':max(r['rho_B_eigenvalues']),'coherence_fraction_of_B_trace':max(r['rho_B_eigenvalues'])/trace,'lower_coefficient_band_population':pop,'outside_lower_band_population':trace-pop,'pair_largest_occupation':max(r['rho_pair_eigenvalues']),'covariance_max_eigenvalue':max(r['connected_density_eigenvalues']),'density_range':[min(r['mean_n']),max(r['mean_n'])],'kinetic_energy_error':abs(np.trace(T @ rho.T).real-r['energy_contraction_trace']),'rho_trace_error':r['rho_trace_error'],'pair_trace_error':r['pair_trace_error'],'continuity_error':r['coherent_continuity_error']})
dump('finite_kinetic_diagnostics.json',kin)
# Compact complete-group/field tables and accuracy/coverage audit.
field_rows=[];digest={};quality=[]
for folder in ['torus22','torus32','controls/Uminus3','controls/t3zero','controls/cylinder22']:
    file=folder+('/field_summary.json' if folder=='torus32' else '/summary.json');r=json.loads(Path(file).read_text());f=r['all_f'];M=(len(f)-1)//2;h=r['h'];N=r['selected_N'];environment=r['envelope'];seq=[x['N'] for x in environment if x['has_open_interval']]
    for x in environment:field_rows.append({'instance':folder,**x})
    digest[folder]={'N':N,'M':M,'h':h,'E':f[N]+h*N,'charge_gap':r['charge_gap'],'sequence_decreasing_h':seq,'selected_interval':environment[N],'pair_binding':f[2]-2*f[1]}
    ng=min(N,2*M-N)
    if folder=='torus32':g=json.loads(Path(f'{folder}/N{ng:02d}_coverage.json').read_text())['groups']
    else:g=json.loads(Path(f'{folder}/N{ng:02d}.json').read_text())['groups']
    digest[folder]['first_neutral_groups']=g[:5];digest[folder]['neutral_gap']=g[1]['min']-g[0]['max'] if len(g)>1 else None
    digest[folder]['other_charge_gaps']={n:f[n]+h*n-f[N]-h*N for n in range(2*M+1) if n!=N}
for folder in ['torus32','seed33_dilute']:
    for path in sorted(Path(folder).glob('N*_coverage.json')):
      r=json.loads(path.read_text());rs=[];grams=[];partial=[]
      for x in r['blocks']:
        dg=x['diagnostic'];rs.extend(dg.get('absolute_residual_norms',[dg.get('residual_max',0)]));grams.append(dg.get('orthonormality_frobenius_error',dg.get('gram_error',0)))
        if not x['complete_block'] and len(x['energies'])!=4:partial.append(x['momentum'])
      quality.append({'instance':folder,'N':r['N'],'dimension':r['physical_dimension'],'sum_momentum_dimensions':r['sum_block_dimensions'],'max_residual':max(rs),'max_gram_error':max(grams),'partial_blocks':partial,'complete_ground_group':r['groups'][0]['guarded_complete'],'complete_first_neutral_group':r['groups'][1]['guarded_complete'] if len(r['groups'])>1 else False,'guard':r['guard']})
r=json.loads(Path('seed33_global_field.json').read_text());g=json.loads(Path('seed33_dilute/N04_coverage.json').read_text());f=r['known_f'];E4=f['4'];levels=sorted(e for b in g['blocks'] for e in b['energies']);windows=[]
for q in [2,8,9]:windows.append({'q':q,'width':levels[q-1]-levels[0],'same_charge_exterior_gap':levels[q]-levels[q-1],'unrestricted_exterior_gap':min(levels[q]+2.3*4,min(v+2.3*int(n) for n,v in f.items() if n!='4'))-(levels[q-1]+2.3*4),'all_block_guard_margin':g['guard']-levels[q-1]})
digest['seed33']={'global':r,'first_neutral_groups':g['groups'][:7],'windows':windows,'neutral_gap':levels[2]-levels[1]}
for folder,N in [('torus22',8),('torus32',12)]:
    rr=json.loads(Path(folder+('/field_summary.json' if folder=='torus32' else '/summary.json')).read_text());f=rr['all_f'];gg=json.loads(Path(f'{folder}/N{N:02d}'+('_coverage.json' if folder=='torus32' else '.json')).read_text())['groups'];digest[folder+'_balanced']={'N':N,'h':0,'E':f[N],'charge_gap':min(np.delete(f,N))-f[N],'neutral_gap':gg[1]['min']-gg[0]['max'],'first_groups':gg[:4]}
dump('finite_result_digest.json',digest);dump('spectral_quality.json',quality)
with Path('field_intervals.tsv').open('x') as file:
 keys=['instance','N','f','h_lower','h_upper','lower_competitor','upper_competitor','has_open_interval'];file.write('\t'.join(keys)+'\n')
 for r in field_rows:file.write('\t'.join(str(r[k]) for k in keys)+'\n')
# Immutable scientific bindings, excluding mutable command/progress directories.
roots=['source_originals','torus22','torus32','seed33_dilute','controls','observations'];files=[p for root in roots for p in Path(root).rglob('*') if p.is_file()];files += [p for p in Path('.').iterdir() if p.is_file() and p.suffix in ['.py','.json','.md','.tsv'] and not p.name.startswith('checkpoint_')]
bind={str(p):{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'kind':'native physical state array' if p.suffix=='.npz' else 'completed scientific text'} for p in files}
modules=['autotqft.numerical.'+x for x in ['hamiltonian','ed','translations','product_rows','slepc_solver','vectors','records']]+['autotqft.lattice.'+x for x in ['model','geometry','operators','couplings','physical_conditions']]
for name in modules:
    mod=importlib.import_module(name);p=Path(mod.__file__);bind[name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'original_source':str(p)}
dump('evidence_bindings.json',bind)
print('DIGEST', {k:{a:v[a] for a in ['N','E','charge_gap','neutral_gap'] if a in v} for k,v in digest.items()},flush=True)
print('QUALITY',max(r['max_residual'] for r in quality),'PARTIAL',[r for r in quality if r['partial_blocks']],flush=True)
