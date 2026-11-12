from geometry_tools import *
from autotqft.numerical import hamiltonian,mps
from autotqft.numerical.basis import ProductBasis
from tenpy.networks.mps import MPS

def prepare(N):
    D=json.loads(Path('mps44/instance_physical.json').read_text());physical=interpret(D);basis=ProductBasis.from_model(physical)
    native=hamiltonian.mpo(physical,charges=[[0,1,2]]*32)
    plan=next(p for p in json.loads(Path('mps44/plans_chi256.json').read_text()) if p['N']==N)
    options=plan['options'];options['chi_list']={int(k):v for k,v in options['chi_list'].items()}
    initial=MPS.from_product_state(native.lat.mps_sites(),plan['product_digits'],bc='finite',dtype=np.complex128)
    assert initial.get_total_charge(only_physical_legs=True).tolist()==[N]
    def obs(r):
        if r['phase'] in ['dmrg_initialize','dmrg_sweep','dmrg_return','dmrg_stop_requested'] or (r['phase']=='dmrg_local_return' and r['site_index'] in [0,16,30]):print('PROGRESS',N,r,flush=True)
    E,state,diag=mps.solve(native,initial,options=options,observer=obs,stop_requested=lambda:Path(f'stop_mps44_N{N}_256').exists())
    prefix=f'mps44/N{N}_chi256';mps.save(prefix+'.h5',state,basis)
    dump(prefix+'_solve.json',{'N':N,'energy':E,'source_model':'mps44/instance_physical.json','initial_digits':plan['product_digits'],'requested_options':plan['options'],'diagnostics':diag,'state':prefix+'.h5','physical_scope':'charges=[]; this N is only a computational block, no global charge or neutral-level assignment'})
    measure(state,basis,native,prefix,N,E)

def measure(state,basis,native,prefix,N,E):
    nn=np.diag([0.,1.,2.]);dd=np.diag([0.,0.,1.]);B=np.array([[0.,1.,0.],[0.,0.,1.],[0.,0.,0.]])
    for site in state.sites:
        for name,mat in [('measureN',nn),('measureD',dd),('measureB',B),('measureBd',B.T)]:
            if name not in site.opnames:site.add_op(name,mat,need_JW=False,permute_dense=False)
    means=state.expectation_value('measureN');doubles=state.expectation_value('measureD');rho=state.correlation_function('measureBd','measureB');cov=state.correlation_function('measureN','measureN')-np.outer(means,means)
    s1=mps.entropy(state,basis,region=list(range(16)),n=1,method='bond');s2=mps.entropy(state,basis,region=list(range(16)),n=2,method='bond')
    dump(prefix+'_measure.json',{'N':N,'energy':E,'state':prefix+'.h5','physical_factor_order':basis.factors,'n':means,'D':doubles,'D_total':sum(doubles),'rho_B':rho,'rho_B_eigenvalues':np.linalg.eigvalsh(rho),'density_covariance':cov,'density_covariance_eigenvalues':np.linalg.eigvalsh(cov),'rho_trace_error':abs(np.trace(rho)-(N-sum(doubles))),'prefix16_S1':s1,'prefix16_S2':s2,'scope':'Measurements of this variational ray; not coherent action in a low-energy space.'})
    print('FINAL',N,E,'D',sum(doubles),'maxrho',np.linalg.eigvalsh(rho)[-1],'nrange',(min(means),max(means)),flush=True)
