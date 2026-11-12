import json,math,hashlib
from pathlib import Path

def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    with Path(p).open('x',encoding='utf-8') as f: json.dump(x,f,indent=2,allow_nan=False);f.write('\n')
rows=read('mps44/pre_variance1024_comparison.json')
assert Path('mps44/N8_chi1024_variance.json').exists()
for row in rows:
    stem=f"mps44/N{row['N']}_chi{row['chi']}"
    vf=Path(stem+'_variance.json')
    if vf.exists():
        row['variance']=read(vf)
        row['residual_norm_from_variance_real']=math.sqrt(row['variance']['variance']['real'])
        row['variance_energy_difference']=row['variance']['energy']['real']-row['E']
        row['source_variance']=str(vf)
    else:
        row['variance']=None;row['residual_norm_from_variance_real']=None
best=min(rows,key=lambda r:r['E']);N8=[r for r in rows if r['N']==8]
source=read('source_inputs/model.json');grown=read('mps44/instance_physical.json')
assert grown['instance']['shape']==[4,4]
grown['instance']['shape']=source['instance']['shape'];assert grown==source
weak=read('mps44/onebody_and_weak_bounds.json');lam=weak['lambda']
# This deliberately loose floating-point allowance is not a validated eigenvalue enclosure.
lam_allowance=1e-7;M=32;bounds=[(lam-lam_allowance)*min(N,2*M-N)+2.3*N for N in range(65)]
excluded=[N for N,L in enumerate(bounds) if L>best['E']+1e-7]
unresolved=[N for N in range(65) if N not in excluded]
coeff=[1]
for _ in range(32):
    new=[0]*(len(coeff)+2)
    for i,c in enumerate(coeff):
        for d in range(3):new[i+d]+=c
    coeff=new
changes=[]
for a,b in zip(N8,N8[1:]):
    changes.append({'from_chi':a['chi'],'to_chi':b['chi'],'delta_E':b['E']-a['E'],'delta_prefix16_S2':b['prefix16_S2']-a['prefix16_S2'],'variance_ratio':b['variance']['variance']['real']/a['variance']['variance']['real'],'absolute_overlap':math.hypot(b['overlap_initial']['real'],b['overlap_initial']['imag'])})
summary={'physical_model_unchanged_except_shape':True,'physical_conditions':read('source_inputs/physical_conditions.json'),'shortest_circumference':weak['shortest_circumference'],'cells':16,'sites':32,'full_charge_support_dimensions':{str(N):coeff[N] for N in (7,8,9)},'rows':rows,'N8_changes':changes,'lowest_prepared_energy':best['E'],'lowest_prepared_charge':best['N'],'closest_prepared_charge_upper_estimate_difference':min(r['E'] for r in rows if r['N']==7)-best['E'],'weak_bound_excluded_charges':excluded,'remaining_possible_global_charges':unresolved,'weak_bound_lambda_allowance':lam_allowance,'weak_bound_scope':'K>=lambda(N-D)>=lambda*N for negative lambda, with exact U=V=0 reflection f_(2M-N)=f_N; numerical lambda allowance is not interval certification. MPS energies remain upper bounds, never lower bounds.','remaining_claims_not_established':['unrestricted ground charge at4x4','lowest eigenvalue indices','neutral low-energy rank or exterior gap','coherent local action of a low-energy space','MES interference or modular data on4x4','thermodynamic phase'],'state_scope':'One ray per computational charge, with retained-state bond refinements. No independent N8 seed, projected neutral search, or assumed q2 span.'}
write('mps44/final_assessment.json',summary)
cols=['N','chi','E','actual_sweeps','native_sweep_stable','last_delta_E','last_delta_S','last_max_trunc_err','D_total','max_rho_B','max_covariance','prefix16_S1','prefix16_S2','residual_norm_from_variance_real']
with Path('mps44/preparation_comparison.tsv').open('x') as f:
    f.write('\t'.join(cols+['variance_real','variance_imag','density_min','density_max'])+'\n')
    for r in rows:
        v=r['variance']['variance'] if r['variance'] else {'real':None,'imag':None}
        f.write('\t'.join(str(r.get(k)) for k in cols)+'\t'+'\t'.join(map(str,[v['real'],v['imag'],*r['nrange']]))+'\n')
with Path('mps44/charge_bounds.tsv').open('x') as f:
    f.write('N\tweak_lower_estimate_with_lambda_allowance\texcluded_by_best_prepared_upper_bound\n')
    for N,L in enumerate(bounds):f.write(f'{N}\t{L:.17g}\t{N in excluded}\n')
# Hash completed scientific text only; preserve arrays remotely without reading/copying them.
paths=set(Path('.').glob('*.py'))
for name in ['source_inputs','reused_history','compact12','compact12_entropy','compact12_observations','mps44']:
    paths.update(p for p in Path(name).rglob('*') if p.is_file() and p.suffix in {'.json','.md','.tsv'})
paths.update(Path(p) for p in ['reused_text_bindings.json','preparation.json','compact12_spectral_assessment.json','compact12_digest.json','compact12_results.md'])
paths={p for p in paths if p.name!='pre_variance1024_comparison.json'}
manifest=[]
for p in sorted(paths):
    b=p.read_bytes();b.decode('utf-8');manifest.append({'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
arrays=[{'path':str(p),'bytes':p.stat().st_size} for name in ['compact12','mps44'] for p in sorted(Path(name).rglob('*')) if p.suffix in {'.h5','.npz'}]
write('measurement_manifest.json',{'scope':'Completed source, code and scientific text at closure of measurements; does not hash the later report or cost receipt. No mutable progress or execution records. Numerical arrays stay at these original workspace-relative paths; metadata only, no array-content hashing or copying.','text_records':manifest,'retained_array_paths':arrays})
print(json.dumps({'rows':rows,'changes':changes,'excluded':excluded,'unresolved':unresolved,'full_charge_support_dimensions':summary['full_charge_support_dimensions'],'text_records':len(manifest),'array_paths':len(arrays)},indent=2),flush=True)
