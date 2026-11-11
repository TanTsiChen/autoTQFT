from honeycomb_tools import *
from itertools import product
import importlib,sys

def arr(x):
    if isinstance(x,dict) and set(x)=={'real','imag'}:return complex(x['real'],x['imag'])
    if isinstance(x,list):return np.array([arr(z) for z in x])
    return x

out={}
# Coherent physical observations, distinguishing rays and full windows.
obs=[]
for path in sorted(Path('observations').glob('*.json')):
    r=json.loads(path.read_text())
    if 'rho_B' not in r:continue
    o={k:r[k] for k in ['N','M','q','total_D','mean_Sz2','density_scalar_defect','D_scalar_defect','max_bond_scalar_defect','max_current_scalar_defect','coherent_continuity_error','gram_error']};o['source']=str(path);o['density_range']=[min(r['mean_n']),max(r['mean_n'])];o['largest_B_occupation']=max(r['rho_B_eigenvalues']);o['largest_pair_occupation']=max(r['rho_pair_eigenvalues']);o['largest_density_covariance_eigenvalue']=max(r['connected_density_eigenvalues']);o['rho_trace_error']=r['rho_trace_error'];o['pair_trace_error']=r['pair_trace_error']
    if r['M']==24:
      dd=definition(L=(4,3));_,_,T,_=literal(dd);P=np.zeros_like(T)
      for kx,ky in product(range(4),range(3)):
        F=np.zeros((24,2),complex)
        for y in range(3):
         for x in range(4):
          for s in [0,1]:F[2*(4*y+x)+s,s]=np.exp(-2j*np.pi*(kx*x/4+ky*y/3))/np.sqrt(12)
        t=F.conj().T @ T @ F;center=np.trace(t).real/2;z=t-center*np.eye(2);rad=np.sqrt(np.trace(z @ z).real/2);P+=F @ ((np.eye(2)-z/rad)/2) @ F.conj().T
      rho=arr(r['rho_B']);o['outside_lower_coefficient_band_population']=np.trace((np.eye(24)-P) @ rho.T).real;o['coefficient_energy_check']=abs(np.trace(T @ rho.T).real-r['energy_contraction_trace']);o['projector_error']=np.linalg.norm(P @ P-P)
    obs.append(o)
out['coherent_observations']=obs
# Complete neutral windows and actual exterior INCLUDING charge changes.
windows=[]
for folder,N,qs,gap in [('torus22',2,[1,3],json.loads(Path('torus22/summary.json').read_text())['charge_gap']),('torus32',3,[1,2],json.loads(Path('torus32/field_summary.json').read_text())['charge_gap']),('seed33_dilute',4,[2,8,9],json.loads(Path('seed33_global_field.json').read_text())['charge_gap_numerical']),('torus43',6,[1,2],json.loads(Path('torus43_global_field.json').read_text())['charge_gap_numerical'])]:
    if folder=='torus22':r=json.loads(Path('torus22/N02.json').read_text());levels=r['energies'];ident=[{'source':'torus22/N02_states.npz','column':j,'energy_h0':e} for j,e in enumerate(levels)]
    else:
      r=json.loads(Path(f'{folder}/N{N:02d}_coverage.json').read_text());ident=sorted([{'source':b['state_file'],'column':j,'energy_h0':e,'momentum':b['momentum']} for b in r['blocks'] for j,e in enumerate(b['energies'])],key=lambda x:x['energy_h0']);levels=[x['energy_h0'] for x in ident]
    for q in qs:
      width=levels[q-1]-levels[0];windows.append({'instance':folder,'N':N,'q':q,'width':width,'same_charge_exterior':levels[q]-levels[q-1],'unrestricted_exterior':min(levels[q]-levels[0],gap)-width,'ground_group_only':(folder=='seed33_dilute' and q==2) or (folder!='seed33_dilute' and q==1),'source_columns':ident[:q]})
out['neutral_windows']=windows
# Entropy search accuracy and raw geometry variation, no label fitting.
entropy=[]
for path in sorted(Path('entropy32_43').glob('torus*.json')):
    r=json.loads(path.read_text())
    if not r.get('measured',True):entropy.append({'source':str(path),'not_measured_reason':r['reason']});continue
    search=r['native_search'];ex=r['purity_extrema'];G=arr(r['distinct_raw_gram']);ix=r['distinct_candidate_indices'];attempts=search['attempts'];direct=r['extrema_direct_Schmidt']['states'];entry={'source':str(path),'N':r['source_columns'][0]['source'],'rays':len(ix),'region_size':len(search['region']),'gram_offdiag_abs':abs(G[0,1]) if len(ix)==2 else None,'local_minimum_S2':[attempts[i]['entropy_nats'] for i in ix],'global_min_S2':ex['max_purity']['S2'],'global_max_S2':ex['min_purity']['S2'],'contrast':ex['S2_contrast'],'direct_Schmidt_S2':[a['renyi2_nats'] for a in direct],'direct_Schmidt_S1':[a['entropy_nats'] for a in direct],'max_cache_direct_error':max(abs(a['cached_direct_entropy_difference']) for a in attempts),'max_direct_gradient_norm':max(a['direct_ray_gradient_norm'] for a in attempts),'optimizer_failures':sum(not a['optimizer_success'] for a in attempts),'max_constraint_error':max(abs(a['normalization_constraint_error']) for a in attempts),'global_quadratic_bound_defects':[ex[k]['quadratic_global_bound_defect'] for k in ['max_purity','min_purity']],'frame_reconstruction_error':r['frame_reconstruction_error']};entropy.append(entry)
out['entropy']=entropy
r=json.loads(Path('entropy32_43/three_cut_branches.json').read_text());branches=r['branches'];bs=[]
for cut in ['diagonal','diagonal_thinner']:
    group=[b for b in branches if b['cut2']==cut];spins=[arr(s['relative_spins'])[1-s['vacuum']] for b in group for s in b['relative_spin_hypotheses']];bs.append({'cut':cut,'branch_count':len(group),'spin_hypotheses':len(spins),'S_unitarity_defect_range':[min(b['S_unitarity_defect'] for b in group),max(b['S_unitarity_defect'] for b in group)],'S_symmetry_defect_range':[min(b['S_symmetry_defect'] for b in group),max(b['S_symmetry_defect'] for b in group)],'nontrivial_relative_phase_re_range':[min(z.real for z in spins),max(z.real for z in spins)],'abs_nontrivial_relative_phase_im_range':[min(abs(z.imag) for z in spins),max(abs(z.imag) for z in spins)],'original_first_branch':group[0]})
out['conditional_three_cut_summary']=bs
# Summarize microscopic symmetry, without conflating it with modular operations.
r=json.loads(Path('microscopic_symmetry.json').read_text());out['microscopic_symmetry_summary']={'antiunitary_error':r['antiunitary_complex_N4_to_N32_error'],'actions':[{'q':s['q'],'operation':s['operation'],'coefficient_error':s['coefficient_symmetry_error'],'max_column_leakage':max(s['column_leakage'])} for s in r['operations']]}
out['package_versions']={'python':sys.version,**{p:importlib.import_module(p).__version__ for p in ['numpy','scipy','numba']}}
dump('final_evidence_tables.json',out)
# Content binding of all completed scientific artifacts, including numerical states
# at their original numerical paths. No scratch/progress/execution records selected.
roots=['source_originals','torus22','torus32','seed33_dilute','torus43','torus43_charge7','controls','observations','entropy32_43'];files=[p for root in roots for p in Path(root).rglob('*') if p.is_file()];files += [p for p in Path('.').iterdir() if p.is_file() and p.suffix in ['.py','.json','.md','.tsv'] and not p.name.startswith('checkpoint_')];bindings={}
for p in files:
    with p.open('rb') as f:hashvalue=hashlib.file_digest(f,'sha256').hexdigest()
    bindings[str(p)]={'sha256':hashvalue,'bytes':p.stat().st_size,'kind':'physical state array; retained here' if p.suffix=='.npz' else 'completed scientific text'}
source=Path('source/prototype/autotqft')
for package in ['numerical','lattice']:
    for p in (source/package).iterdir():
      if p.is_file() and p.suffix in ['.py','.md']:bindings[str(p)]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'kind':'selected read-only source or guidance'}
dump('evidence_bindings_final.json',bindings)
print('OBS43',[x for x in obs if x['M']==24],flush=True)
print('ENTROPY_QUALITY',max(x['max_cache_direct_error'] for x in entropy),max(x['max_direct_gradient_norm'] for x in entropy),sum(x['optimizer_failures'] for x in entropy),flush=True)
print('BRANCH_RANGES',[{k:v for k,v in b.items() if k!='original_first_branch'} for b in bs],flush=True)
