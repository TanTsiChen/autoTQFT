from geometry_tools import *
from autotqft.numerical import mes,modular
from q2_entropy import purity_quadratic,extrema
from scipy.linalg import solve,null_space
from itertools import product

def arr(x):
    if isinstance(x,dict) and set(x)=={'real','imag'}:return complex(x['real'],x['imag'])
    if isinstance(x,list):return np.array([arr(z) for z in x])
    return x
D=json.loads(Path('compact12/instance_h0.json').read_text());model=interpret(D);g=model.geometry;H=Hamiltonian(model)
r=json.loads(Path('compact12/N06_k00.json').read_text());V,basis,rows=vectors.load(r['state_file']);W=V[:,:2];del V;G=W.conj().T @ W
edges=[]
for domain in [D['domains'][f'c{r}_d{z}'] for r in range(3) for z in [4,6,8]]:
    pat=domain['patterns'][0]
    for anchor in g.cells:edges.append(tuple((tuple(a+b for a,b in zip(anchor,pat['members'][slot]['offset'])),pat['members'][slot]['basis']) for slot in ['s0','s1']))
normal=[1,1];width={'rational':[1,3]};offset={'rational':[-1,48]};band=g.torus_band(normal,width=width,offset=offset);physical=[g.factors[i] for i in band['factor_indices']];other=[g.factors[i] for i in band['complement_factor_indices']];region=basis.indices(physical)
geom={'normal':normal,'width':width,'offset':offset,'cycle':band['boundary_cycle'],'region':region,'physical_factors':physical,'complement_factors':other,'region_components':g.support_components(physical,edges),'complement_components':g.support_components(other,edges),'continuum_boundary_count':2}
print('THIN_GEOMETRY',geom,flush=True)
res=mes.minimize_entropy(W,basis,indices=rows,region=region,starts=16,seed=1410,n=2,contraction='cached');F=res.pop('frame');U=solve(G,W.conj().T @ F);C=U @ res['coordinates'];overlap=C.conj().T @ G @ C;chosen=[]
for j in np.argsort([a['entropy_nats'] for a in res['attempts']]):
    if not any(abs(overlap[i,j])>1-1e-7 for i in chosen):chosen.append(int(j))
Q=C[:,chosen];blocks=vectors.schmidt_blocks(F,basis,indices=rows,region=region);ex=extrema(*purity_quadratic(blocks));ec=np.column_stack([ex[k]['coordinates'] for k in ['max_purity','min_purity']]);direct=vectors.entropy(F @ ec,basis,indices=rows,region=region)
out={'geometry':geom,'source_columns':json.loads(Path('compact12_entropy/summary.json').read_text())['source_columns'],'native_search':res,'original_source_coefficients':C,'distinct_candidate_indices':chosen,'distinct_raw_gram':Q.conj().T @ G @ Q,'purity_extrema':ex,'extrema_direct_Schmidt':direct,'frame_reconstruction_error':np.linalg.norm(F-W @ U)}
dump('compact12_entropy/cycle2_width_one_third.json',out)
print('THIN_RESULT',len(region),ex['S2_contrast'],Q.conj().T @ G @ Q,flush=True)
# Only a connected winding band and complement can enter the conditional modular interpretation.
valid=all(len(geom[key])==1 and geom[key][0]['winding_basis'] in [[[-1,1]],[[1,-1]]] for key in ['region_components','complement_components'])
base={'cycle2_width_one_third':Q}
for label in ['cycle1','cycle2','cycle3']:
    r=json.loads(Path('compact12_entropy/'+label+'.json').read_text());base[label]=arr(r['original_source_coefficients'])[:,r['distinct_candidate_indices']]
branches=[]
if valid and Q.shape[1]==2:
 for flips in product([False,True],repeat=3):
    C1,C2,C3=[base[k][:,::-1] if flip else base[k] for k,flip in zip(['cycle1','cycle2_width_one_third','cycle3'],flips)]
    X21=C2.conj().T @ G @ C1;X23=C2.conj().T @ G @ C3;X31=C3.conj().T @ G @ C1;s=modular.s_from_three_cuts(X21,X23,X31);S=s['S'];ph=s['phase_conventions'];spins=[modular.spins_from_three_cuts(S,ph[0]['right_phases'],ph[2]['right_phases'],attachment=p,vacuum=v) for p,v in product(range(2),repeat=2)]
    branches.append({'label_flips_cut123':flips,'raw_X21':X21,'raw_X23':X23,'raw_X31':X31,'extraction':s,'S_symmetry_defect':np.linalg.norm(S-S.T),'S_unitarity_defect':np.linalg.norm(S.conj().T @ S-np.eye(2)),'relative_spin_hypotheses':spins})
dump('compact12_entropy/thin_three_cut_branches.json',{'valid_winding_band':valid,'branches':branches,'primary_thin_ray_overlaps':base['cycle2'].conj().T @ G @ Q,'same_assumptions_as':'three_cut_branches.json','note':'Previous 5/12 cut selects the identical sites as width1/2 and is not independent width evidence.'})
checks=[]
for path in sorted(Path('compact12_entropy').glob('cycle*.json')):
 r=json.loads(path.read_text());ex=r['purity_extrema'];poly=ex['polynomial'];a=poly['constant'];b=arr(poly['linear_half']);A=arr(poly['quadratic']);coords=arr(r['native_search']['coordinates']);mins=[]
 for i in r['distinct_candidate_indices']:
    c=coords[:,i];v=np.array([2*(c[0].conjugate()*c[1]).real,2*(c[0].conjugate()*c[1]).imag,abs(c[0])**2-abs(c[1])**2]);v/=np.linalg.norm(v);p=a+2*b @ v+v @ A @ v;u=A @ v+b;mu=v @ u;T=null_space(v[None,:]);grad=-2*T.T @ u/p;hess=-2*T.T @ (A-mu*np.eye(3)) @ T/p+4*np.outer(T.T @ u,T.T @ u)/p**2
    mins.append({'candidate':i,'S2':-np.log(p),'tangent_gradient_norm':np.linalg.norm(grad),'tangent_curvatures':np.linalg.eigvalsh(hess)})
 direct=r['extrema_direct_Schmidt']['states'];checks.append({'source':str(path),'candidate_minima':mins,'global_extrema_Schmidt_errors':[abs(direct[j]['renyi2_nats']-ex[k]['S2']) for j,k in enumerate(['max_purity','min_purity'])]})
dump('compact12_entropy/curvature_checks.json',checks)
