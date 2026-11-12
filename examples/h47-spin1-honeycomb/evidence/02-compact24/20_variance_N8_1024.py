from geometry_tools import *
from autotqft.numerical import hamiltonian,mps,mps_moments
D=json.loads(Path('mps44/instance_physical.json').read_text());native,terms=hamiltonian.mpo(interpret(D),charges=[[0,1,2]]*32,return_terms=True)
state,basis=mps.load('mps44/N8_chi1024.h5')
def obs(r):
    if r['phase']!='variance_term_start' and (r['phase']!='variance_term_return' or r['completed']%32==0):print(r,flush=True)
v=mps_moments.variance(state,native.H_MPO,terms,observer=obs)
dump('mps44/N8_chi1024_variance.json',{'source':'mps44/N8_chi1024.h5',**v});print(v,flush=True)
