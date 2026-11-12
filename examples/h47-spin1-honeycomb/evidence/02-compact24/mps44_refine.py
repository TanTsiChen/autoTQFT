from mps44_prepare import *

def refine(N):
    D=json.loads(Path('mps44/instance_physical.json').read_text());native=hamiltonian.mpo(interpret(D),charges=[[0,1,2]]*32)
    plan=next(p for p in json.loads(Path('mps44/refinement512_plans.json').read_text()) if p['N']==N)
    initial,basis=mps.load(plan['source']);options=plan['options']
    def obs(r):
        if r['phase'] in ['dmrg_initialize','dmrg_sweep','dmrg_return','dmrg_stop_requested'] or (r['phase']=='dmrg_local_return' and r['site_index'] in [0,16,30]):print('PROGRESS',N,r,flush=True)
    E,state,d=mps.solve(native,initial,options=options,observer=obs,stop_requested=lambda:Path(f'stop_mps44_N{N}_512').exists())
    prefix=f'mps44/N{N}_chi512';mps.save(prefix+'.h5',state,basis)
    dump(prefix+'_solve.json',{'N':N,'energy':E,'source_model':'mps44/instance_physical.json','initial_state':plan['source'],'requested_options':options,'diagnostics':d,'overlap_initial':state.overlap(initial),'state':prefix+'.h5','physical_scope':'One variational ray in a computational N block; not a global ground/next-index certificate.'})
    measure(state,basis,native,prefix,N,E)
