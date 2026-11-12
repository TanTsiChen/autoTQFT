from mps44_prepare import *
D=json.loads(Path('mps44/instance_physical.json').read_text());native=hamiltonian.mpo(interpret(D),charges=[[0,1,2]]*32)
plan=json.loads(Path('mps44/N8_chi1024_plan.json').read_text());initial,basis=mps.load(plan['source'])
def obs(r):
    if r['phase'] in ['dmrg_initialize','dmrg_sweep','dmrg_return','dmrg_stop_requested'] or (r['phase']=='dmrg_local_return' and r['site_index'] in [0,16,30]):print(r,flush=True)
E,state,d=mps.solve(native,initial,options=plan['options'],observer=obs,stop_requested=lambda:Path('stop_mps44_N8_1024').exists())
prefix='mps44/N8_chi1024';mps.save(prefix+'.h5',state,basis)
dump(prefix+'_solve.json',{'N':8,'energy':E,'source_model':'mps44/instance_physical.json','initial_state':plan['source'],'requested_options':plan['options'],'diagnostics':d,'overlap_initial':state.overlap(initial),'state':prefix+'.h5','physical_scope':'One variational N8 ray; no unrestricted-charge or complete neutral-space certificate.'})
measure(state,basis,native,prefix,8,E)
