from physical_observables import *
from autotqft.numerical import mes,modular
from q2_entropy import purity_quadratic,extrema
from scipy.linalg import solve
from itertools import product

def carray(a):
    if isinstance(a,dict) and set(a)=={'real','imag'}:return complex(a['real'],a['imag'])
    if isinstance(a,list):return np.asarray([carray(x) for x in a])
    return a

d=definition(L=(4,3));model=interpret(d);g=model.geometry;H=Hamiltonian(model);W,rows,ids=window('torus43',6,2);G=W.conj().T @ W
edges=[(((x,y),g.factors[0][1]),((x+dx,y+dy),g.factors[1][1])) for y in range(3) for x in range(4) for dx,dy in [(0,0),(-1,0),(0,-1)]]
base={}
for label in ['cycle_x','cycle_y','cycle_x_offset','cycle_y_thinner']:
    r=json.loads(Path(f'entropy32_43/torus43_{label}.json').read_text());base[label]=carray(r['original_source_coefficients'])[:,r['distinct_candidate_indices']]
new=[]
for number,(label,width) in enumerate([('diagonal',{'rational':[1,2]}),('diagonal_thinner',{'rational':[5,12]})]):
    normal=[1,1];offset={'rational':[-1,48]};band=g.torus_band(normal,width=width,offset=offset);physical=[g.factors[i] for i in band['factor_indices']];other=[g.factors[i] for i in band['complement_factor_indices']];region=H.basis.indices(physical);geom={'normal':normal,'width':width,'offset':offset,'boundary_cycle':band['boundary_cycle'],'physical_factors':physical,'complement_factors':other,'region_components':g.support_components(physical,edges),'complement_components':g.support_components(other,edges),'continuum_boundary_count':2,'spatial_graph':'lifted geometric length1 honeycomb D1 graph'}
    connected=(len(geom['region_components'])==len(geom['complement_components'])==1 and all(x[0]['winding_basis']==[[ -1,1 ]] for x in [geom['region_components'],geom['complement_components']]))
    # HNF may instead select the opposite orientation. Retain exact records.
    if not connected:
      connected=(len(geom['region_components'])==len(geom['complement_components'])==1 and all(x[0]['winding_basis'] in [[[-1,1]],[[1,-1]]] for x in [geom['region_components'],geom['complement_components']]))
    if not connected:
      dump(f'entropy32_43/torus43_{label}.json',{'geometry':geom,'measured':False,'reason':'sampled region or complement lacks a single required geometric winding component'});print('GEOMETRY_INADEQUATE',geom,flush=True);continue
    t=time.time();res=mes.minimize_entropy(W,H.basis,indices=rows,region=region,starts=16,seed=4500+number,n=2,contraction='cached');F=res.pop('frame');U=solve(G,W.conj().T @ F);C=U @ res['coordinates'];overlap=C.conj().T @ G @ C;chosen=[]
    for j in np.argsort([a['entropy_nats'] for a in res['attempts']]):
      if not any(abs(overlap[i,j])>1-1e-7 for i in chosen):chosen.append(int(j))
    Q=C[:,chosen];blocks=vectors.schmidt_blocks(F,H.basis,indices=rows,region=region);ex=extrema(*purity_quadratic(blocks));ec=np.column_stack([ex[k]['coordinates'] for k in ['max_purity','min_purity']]);direct=vectors.entropy(F @ ec,H.basis,indices=rows,region=region)
    dump(f'entropy32_43/torus43_{label}.json',{'measured':True,'geometry':geom,'source_columns':ids,'native_search':res,'original_source_coefficients':C,'distinct_candidate_indices':chosen,'distinct_raw_gram':Q.conj().T @ G @ Q,'purity_extrema':ex,'extrema_direct_Schmidt':direct,'frame_reconstruction_error':np.linalg.norm(F-W @ U),'seconds':time.time()-t});base[label]=Q;new.append(label);print('THIRD_CUT',label,len(chosen),ex['S2_contrast'],abs(Q.conj().T @ G @ Q),flush=True)
# Cut1 b1=(1,0), cut2 b2=(-1,1), cut3=b1+b2=(0,1), intersection +1.
# Enumerate label, vacuum and Abelian-attachment hypotheses; no target fit or Gram repair.
branches=[]
for diagonal in new:
    if any(base[x].shape[1]!=2 for x in ['cycle_x',diagonal,'cycle_y']):continue
    for flips in product([False,True],repeat=3):
      C1,C2,C3=[base[k][:,::-1] if flip else base[k] for k,flip in zip(['cycle_x',diagonal,'cycle_y'],flips)]
      X21=C2.conj().T @ G @ C1;X23=C2.conj().T @ G @ C3;X31=C3.conj().T @ G @ C1;s=modular.s_from_three_cuts(X21,X23,X31);S=s['S'];ph=s['phase_conventions'];spins=[modular.spins_from_three_cuts(S,ph[0]['right_phases'],ph[2]['right_phases'],attachment=p,vacuum=v) for p,v in product(range(2),repeat=2)]
      branches.append({'cut2':diagonal,'label_flips_cut123':flips,'raw_X21':X21,'raw_X23':X23,'raw_X31':X31,'extraction':s,'S_symmetry_defect':np.linalg.norm(S-S.T),'S_unitarity_defect':np.linalg.norm(S.conj().T @ S-np.eye(2)),'relative_spin_hypotheses':spins,'assumptions':'Same complete candidate low span; oriented cycles b1=(1,0),b2=(-1,1),b3=(0,1), intersection+1; each cut first label hypothesized Abelian. All vacuum/attachment choices retained. Conditional estimator, not measured Dehn twist or common framing phase.'})
cross=[{'left':a,'right':b,'overlap':C.conj().T @ G @ D,'abs_overlap':abs(C.conj().T @ G @ D)} for i,(a,C) in enumerate(base.items()) for b,D in list(base.items())[i+1:] if a in new or b in new]
dump('entropy32_43/three_cut_branches.json',{'cycles':[[1,0],[-1,1],[0,1]],'intersection_12':1,'branches':branches,'cross_overlaps':cross,'warning':'No inferred bulk phase, no unique vacuum/attachment, no forced-unitary or theoretical-value repair. No independent measured T.'})
