from physical_observables import *
from autotqft.numerical import mes
from q2_entropy import purity_quadratic,extrema
from scipy.linalg import solve
import sympy as sp

summary=[]
for folder,L,N in [('torus32',(3,2),3),('torus43',(4,3),6)]:
    d=definition(L=L);model=interpret(d);g=model.geometry;H=Hamiltonian(model);W,rows,ids=window(folder,N,2);G=W.conj().T @ W
    cover=json.loads(Path(f'{folder}/N{N:02d}_coverage.json').read_text());assert all(x['guarded_complete'] for x in cover['groups'][:3])
    if folder=='torus43':
      for q in [1,2]:
        r=measure(d,W[:,:q],rows,{'source_columns':ids[:q],'selected_N':N,'q':q,'ground_status':'complete neutral N6 low window; allcharge comparison in separate records'})
        dump(f'observations/{folder}_N{N:02d}_q{q}.json',r);print('OBS',folder,q,r['density_scalar_defect'],r['max_bond_scalar_defect'],flush=True)
    edges=[(((x,y),'A'),((x+dx,y+dy),'B')) for y in range(L[1]) for x in range(L[0]) for dx,dy in [(0,0),(-1,0),(0,-1)]]
    base=sp.Rational(-1,48);xoffset=base if folder=='torus43' else sp.Rational(1,6)+base
    cuts=[('cycle_x',(0,-1),sp.Rational(1,2),xoffset),('cycle_y',(1,0),sp.Rational(1,2),base)]
    if folder=='torus43':cuts += [('cycle_x_offset',(0,-1),sp.Rational(1,2),base+sp.Rational(1,9)),('cycle_y_thinner',(1,0),sp.Rational(1,3),base)]
    results=[];frames=[]
    for ci,(label,normal,width,offset) in enumerate(cuts):
      band=g.torus_band(normal,width=width,offset=offset);physical=[g.factors[i] for i in band['factor_indices']];complement=[g.factors[i] for i in band['complement_factor_indices']];region=H.basis.indices(physical);geom={'normal':normal,'width':str(width),'offset':str(offset),'band':band,'physical_factors':physical,'complement_factors':complement,'positions':[[str(x) for x in g.position(*p)] for p in physical],'spatial_graph':'nearest-neighbor geometric honeycomb edges of length1, retaining lifted periodic images','region_components':g.support_components(physical,edges),'complement_components':g.support_components(complement,edges),'boundary_count_continuum':2}
      # Connectivity/winding reported, not an automatic bulk-width certificate.
      t=time.time();res=mes.minimize_entropy(W,H.basis,indices=rows,region=region,starts=16,seed=4100+ci,contraction='cached',n=2)
      F=res.pop('frame');coord=res['coordinates'];U=solve(G,W.conj().T @ F);C=U @ coord;overlap=C.conj().T @ G @ C;chosen=[]
      for j in np.argsort([a['entropy_nats'] for a in res['attempts']]):
        if not any(abs(overlap[i,j])>1-1e-7 for i in chosen):chosen.append(int(j))
      Q=C[:,chosen];frames.append((label,Q));blocks=vectors.schmidt_blocks(F,H.basis,indices=rows,region=region);c,b,A=purity_quadratic(blocks);ex=extrema(c,b,A)
      sample_check=[]
      for c0 in coord[:,:4].T:
        r=np.array([2*(c0[0].conjugate()*c0[1]).real,2*(c0[0].conjugate()*c0[1]).imag,abs(c0[0])**2-abs(c0[1])**2]);P=0.
        for B in blocks:
          m=B @ c0
          if m.shape[0]>m.shape[1]:m=m.T
          rho=m @ m.conj().T;P+=np.vdot(rho,rho).real
        sample_check.append(abs(P-(c+2*b @ r+r @ A @ r)))
      eC=np.column_stack([ex[k]['coordinates'] for k in ['max_purity','min_purity']]);direct=vectors.entropy(F @ eC,H.basis,indices=rows,region=region)
      output={'instance':folder,'N':N,'source_columns':ids,'window_width':ids[1]['energy_h0']-ids[0]['energy_h0'],'neutral_exterior_gap':cover['groups'][2]['min']-ids[1]['energy_h0'],'geometry':geom,'native_search':res,'original_source_coefficients':C,'frame_reconstruction_error':np.linalg.norm(F-W @ U),'raw_candidate_gram':overlap,'distinct_candidate_indices':chosen,'distinct_raw_gram':Q.conj().T @ G @ Q,'purity_extrema':ex,'polynomial_direct_errors':sample_check,'extrema_direct_Schmidt':direct,'seconds':time.time()-t,'scope':'Coherent finite low-window Renyi-2 extrema and raw overlaps; no forced orthogonalization, anyon labels, T or topological phase assertion.'};dump(f'entropy32_43/{folder}_{label}.json',output)
      compact={k:output[k] for k in ['instance','N','window_width','neutral_exterior_gap','distinct_candidate_indices','distinct_raw_gram','seconds']};compact.update(cut=label,region_size=len(region),region_components=geom['region_components'],complement_components=geom['complement_components'],minima=[a['entropy_nats'] for a in res['attempts']],contrast=ex['S2_contrast'],extremum_bound_defects=[ex[k]['quadratic_global_bound_defect'] for k in ['min_purity','max_purity']]);results.append(compact);print('ENTROPY',folder,label,len(chosen),ex['S2_contrast'],time.time()-t,flush=True)
    cross=[{'left':a,'right':b,'raw_cross_overlap':C.conj().T @ G @ D,'absolute_overlap':abs(C.conj().T @ G @ D)} for i,(a,C) in enumerate(frames) for b,D in frames[i+1:]]
    summary.append({'instance':folder,'cuts':results,'cross_overlaps':cross})
dump('entropy32_43/summary.json',summary)
