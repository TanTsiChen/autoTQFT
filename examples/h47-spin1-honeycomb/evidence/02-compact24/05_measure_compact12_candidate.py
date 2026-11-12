from geometry_tools import *
from autotqft.numerical import mes,modular
from scipy.linalg import solve
from itertools import product
# Adapter-only reuse of supplied measurement algebra; no earlier solve is replayed.
Path('compact_observables.py').write_text((HISTORY/'physical_observables.py').read_text().replace('from honeycomb_tools import *','from geometry_tools import *'))
Path('q2_entropy.py').write_text((HISTORY/'q2_entropy.py').read_text())
from compact_observables import measure
from q2_entropy import purity_quadratic,extrema
D=json.loads(Path('compact12/instance_h0.json').read_text());model=interpret(D);g=model.geometry;H=Hamiltonian(model)
r=json.loads(Path('compact12/N06_k00.json').read_text());V,basis,rows=vectors.load(r['state_file']);W=V[:,:2];del V
ids=[{'source':r['state_file'],'column':j,'energy_h0':r['energies'][j],'momentum_supercell':[0,0]} for j in range(2)];G=W.conj().T @ W
for label,X in [('ground_ray',W[:,:1]),('candidate_q2',W)]:
    t=time.time();result=measure(D,X,rows,{'sources':ids[:X.shape[1]],'scope':'N6 k00 candidate; global spectral assessment is separate','physical_factor_order':basis.factors})
    dump(f'compact12_observations/{label}.json',result);print('LOCAL',label,{k:result[k] for k in ['density_scalar_defect','max_bond_scalar_defect','max_current_scalar_defect','total_D','energy_contraction_trace']},'seconds',time.time()-t,flush=True)
# Lifted distance-one spatial graph in exact supercell labels, not a minimum-image graph.
edges=[]
for domain in [D['domains'][f'c{r}_d{z}'] for r in range(3) for z in [4,6,8]]:
  pat=domain['patterns'][0]
  for anchor in g.cells:
    ends=[]
    for slot in ['s0','s1']:
      mem=pat['members'][slot];ends.append((tuple(a+b for a,b in zip(anchor,mem['offset'])),mem['basis']))
    edges.append(tuple(ends))
base={};summary=[]
for number,(label,normal,width,offset) in enumerate([
 ('cycle1',[0,-1],{'rational':[1,2]},{'rational':[-1,48]}),
 ('cycle2',[1,1],{'rational':[1,2]},{'rational':[-1,48]}),
 ('cycle3',[1,0],{'rational':[1,2]},{'rational':[-1,48]}),
 ('cycle2_thinner',[1,1],{'rational':[5,12]},{'rational':[-1,48]}),
 ('cycle1_offset',[0,-1],{'rational':[1,2]},{'rational':[5,48]})]):
    band=g.torus_band(normal,width=width,offset=offset);physical=[g.factors[i] for i in band['factor_indices']];other=[g.factors[i] for i in band['complement_factor_indices']];region=basis.indices(physical)
    geom={'normal':normal,'width':width,'offset':offset,'cycle':band['boundary_cycle'],'region':region,'physical_factors':physical,'complement_factors':other,'region_components':g.support_components(physical,edges),'complement_components':g.support_components(other,edges),'continuum_boundary_count':2,'spatial_graph':'literal lifted D1 honeycomb graph'}
    print('CUT',label,'sites',len(region),'components',geom['region_components'],geom['complement_components'],flush=True)
    t=time.time();res=mes.minimize_entropy(W,basis,indices=rows,region=region,starts=16,seed=1400+number,n=2,contraction='cached');F=res.pop('frame');U=solve(G,W.conj().T @ F);C=U @ res['coordinates'];overlap=C.conj().T @ G @ C;chosen=[]
    for j in np.argsort([a['entropy_nats'] for a in res['attempts']]):
      if not any(abs(overlap[i,j])>1-1e-7 for i in chosen):chosen.append(int(j))
    Q=C[:,chosen];blocks=vectors.schmidt_blocks(F,basis,indices=rows,region=region);ex=extrema(*purity_quadratic(blocks));ec=np.column_stack([ex[k]['coordinates'] for k in ['max_purity','min_purity']]);direct=vectors.entropy(F @ ec,basis,indices=rows,region=region)
    out={'geometry':geom,'source_columns':ids,'native_search':res,'original_source_coefficients':C,'distinct_candidate_indices':chosen,'distinct_raw_gram':Q.conj().T @ G @ Q,'purity_extrema':ex,'extrema_direct_Schmidt':direct,'frame_reconstruction_error':np.linalg.norm(F-W @ U),'seconds':time.time()-t}
    dump(f'compact12_entropy/{label}.json',out);base[label]=Q;summary.append({'label':label,'region_size':len(region),'distinct_candidates':len(chosen),'S2_contrast':ex['S2_contrast'],'distinct_raw_gram':Q.conj().T @ G @ Q,'distinct_entropies':[res['attempts'][j]['entropy_nats'] for j in chosen]});print('ENTROPY',summary[-1],flush=True)
    del blocks,F
branches=[]
for diag in ['cycle2','cycle2_thinner']:
  if any(base[k].shape[1]!=2 for k in ['cycle1',diag,'cycle3']):continue
  for flips in product([False,True],repeat=3):
    C1,C2,C3=[base[k][:,::-1] if flip else base[k] for k,flip in zip(['cycle1',diag,'cycle3'],flips)]
    X21=C2.conj().T @ G @ C1;X23=C2.conj().T @ G @ C3;X31=C3.conj().T @ G @ C1;s=modular.s_from_three_cuts(X21,X23,X31);S=s['S'];ph=s['phase_conventions'];spins=[modular.spins_from_three_cuts(S,ph[0]['right_phases'],ph[2]['right_phases'],attachment=p,vacuum=v) for p,v in product(range(2),repeat=2)]
    branches.append({'cut2':diag,'label_flips_cut123':flips,'raw_X21':X21,'raw_X23':X23,'raw_X31':X31,'extraction':s,'S_symmetry_defect':np.linalg.norm(S-S.T),'S_unitarity_defect':np.linalg.norm(S.conj().T @ S-np.eye(2)),'relative_spin_hypotheses':spins})
cross=[{'left':a,'right':b,'overlap':C.conj().T @ G @ DD,'abs_overlap':abs(C.conj().T @ G @ DD)} for i,(a,C) in enumerate(base.items()) for b,DD in list(base.items())[i+1:]]
dump('compact12_entropy/summary.json',{'cuts':summary,'cross_overlaps':cross,'source_columns':ids,'scope':'All searches conditional on chosen q2 span; global completeness checked separately.'})
dump('compact12_entropy/three_cut_branches.json',{'cycles':[[1,0],[-1,1],[0,1]],'intersection_12':1,'branches':branches,'assumptions':'Same complete low span, each first cut label hypothesized Abelian; all label/vacuum/attachment alternatives retained. Raw finite estimator, not a measured Dehn twist or independent TEE.'})
