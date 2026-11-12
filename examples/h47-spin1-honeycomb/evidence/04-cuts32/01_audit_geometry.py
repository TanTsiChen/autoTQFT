"""Read-only binding/input audit and explicit spatial-cut definitions; no solve."""
import json, hashlib, time, sys
from pathlib import Path
import numpy as np
from autotqft.lattice import interpret
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical import records
from autotqft.numerical.basis import ProductBasis
ROOT=Path('data/04-cuts32/inputs')
OLD=Path('data/03-charge32')
def dump(p,v):
 with Path(p).open('x') as f: json.dump(records.json_values(v),f,indent=2,allow_nan=False);f.write('\n')
def digest(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for a in iter(lambda:f.read(8*1024**2),b''):h.update(a)
 return h.hexdigest()
def ix(x,y,s):return 2*(4*(y%4)+x%4)+s
start=time.monotonic();source=json.loads((ROOT/'model.json').read_text());d=json.loads(json.dumps(source));d['instance']['shape']=[4,4]
old=json.loads((OLD/'instance_44.json').read_text());assert d==old, 'Current 4x4 input differs from retained instance'
physical=interpret(d);basis=ProductBasis.from_model(physical)
conditions=json.loads((ROOT/'physical_conditions.json').read_text());assert conditions=={'charges':[]} and resolve_charges(physical,conditions) is None
B=np.asarray(physical.spaces['h0'].matrix('o3'),complex);assert np.array_equal(B,[[0,1,0],[0,0,1],[0,0,0]])
history=json.loads((ROOT/'matching-blind-history.json').read_text());text_checks=[]
for r in history['records']:
 p=Path(r['original_remote']);actual=digest(p);assert actual==r['sha256'] and p.stat().st_size==r['byte_count'];text_checks.append(dict(file=str(p),sha256=actual,byte_count=p.stat().st_size))
state_checks=[]
for r in json.loads((ROOT/'original-state-bindings.json').read_text())['files']:
 p=Path(r['file']);actual=digest(p);assert actual==r['sha256'] and p.stat().st_size==r['byte_count'];state_checks.append(dict(file=str(p),sha256=actual,byte_count=p.stat().st_size));print('HASHED',p.name,flush=True)
geom=physical.geometry
nn_edges=[];edges=[]
for y in range(4):
 for x in range(4):
  for kind,ds,sublattices in [('D1',[(0,0),(-1,0),(0,-1)],[0]),('D3',[(-1,-1),(1,-1),(-1,1)],[0]),('D2',[(1,0),(-1,1),(0,-1)],[0,1])]:
   for s in sublattices:
    for direction,(dx,dy) in enumerate(ds):
     t=1 if kind!='D2' else s
     e=dict(kind=kind,direction=direction,source=ix(x,y,s),destination=ix(x+dx,y+dy,t),lifted_endpoints=[[[x,y],'b'+str(s)],[[x+dx,y+dy],'b'+str(t)]])
     edges.append(e)
     if kind=='D1':nn_edges.append(e['lifted_endpoints'])
assert len(edges)==192
rat=lambda p,q:{'rational':[p,q]}
inputs=[('strip16',[0,1],rat(1,2),rat(-1,12),[1,0]),('strip8',[0,1],rat(1,4),rat(-1,12),[1,0]),('termination16',[0,1],rat(1,2),rat(-5,24),[1,0]),('diagonal16',[1,-1],rat(1,2),rat(-1,8),[1,1])]
cuts=[]
for label,normal,width,offset,cycle in inputs:
 b=geom.torus_band(normal,width=width,offset=offset)
 cuts.append(dict(label=label,region=b['factor_indices'],normal=normal,width_fraction=width,offset_fraction=offset,cycle=cycle,construction='Exact continuum torus_band sampled at physical factors'))
sym=json.loads((OLD/'momentum_symmetry.json').read_text());rot=np.array(sym['C3_site_destination']);inv=np.array(sym['inversion_site_destination'])
cuts.append(dict(label='rotated16',region=sorted(rot[cuts[0]['region']].tolist()),cycle=[-1,1],construction='Active physical C3 image of strip16, independently contracted; C3 A(x,y)=A(-x-y,x), B(x,y)=B(-x-y-1,x)'))
V=np.array([[np.sqrt(3)/2,1.5],[-np.sqrt(3)/2,1.5]])
for r in cuts:
 reg=set(r['region']);comp=set(range(32))-reg;r['complement']=sorted(comp)
 r['physical_factors']=[geom.factors[i] for i in r['region']]
 r['region_components']=geom.support_components(r['physical_factors'],nn_edges)
 r['complement_components']=geom.support_components([geom.factors[i] for i in sorted(comp)],nn_edges)
 r['crossing_hopping_occurrences']={k:[e for e in edges if e['kind']==k and ((e['source'] in reg)!=(e['destination'] in reg))] for k in ['D1','D2','D3']}
 r['crossing_counts']={k:len(es) for k,es in r['crossing_hopping_occurrences'].items()}
 r['crossing_D1_direction_counts']=[sum(e['direction']==i for e in r['crossing_hopping_occurrences']['D1']) for i in range(3)]
 r['cycle_cartesian']=(4*np.asarray(r['cycle']) @ V);r['boundary_length']=float(np.linalg.norm(r['cycle_cartesian']))
 r['normal_period']=float(16*abs(np.linalg.det(V))/r['boundary_length'])
 r['continuum_width']=r['normal_period']*(.25 if r['label']=='strip8' else .5)
 r['complement_continuum_width']=r['normal_period']-r['continuum_width']
 r['boundary_count']=2
 # NN graph is the physical honeycomb mesh, not longer-range hopping as connectivity.
 assert len(r['region_components'])==len(r['complement_components'])==1
 r['boundary_site_external_D1_degrees']={str(i):sum(e['source']==i or e['destination']==i for e in r['crossing_hopping_occurrences']['D1']) for i in sorted(reg)}
 print('CUT',r['label'],r['region'],r['crossing_counts'],r['region_components'],flush=True)
relations=[]
for a in cuts:
 for b in cuts:
  matches=[]
  for nrot in range(3):
   p=np.arange(32)
   for _ in range(nrot):p=rot[p]
   for ninv in range(2):
    q=inv[p] if ninv else p
    for dx in range(4):
     for dy in range(4):
      rr={ix((q[i]//2)%4+dx,(q[i]//2)//4+dy,q[i]%2) for i in a['region']}
      for complemented in [False,True]:
       if (set(range(32))-rr if complemented else rr)==set(b['region']):matches.append(dict(C3_power=nrot,inversion_power=ninv,translation=[dx,dy],complemented=complemented))
  relations.append(dict(left=a['label'],right=b['label'],known_unitary_space_group_relations=matches))
dump('instance_44.json',d)
dump('cut_definitions.json',dict(factor_index='i=2*(4*y+x)+s; s=0(A),1(B)',primitive_vectors=V,periods=[[4,0],[0,4]],cuts=cuts,relations=relations,scope='Finite spatial bands, two boundaries each. Connectivity uses nearest-neighbor honeycomb edges only. Continuum widths specify boundary placement in the intersite gaps, not a correlation-length estimate. No Hamiltonian modification.'))
dump('input_state_audit.json',dict(time_unix=time.time(),python=sys.version,physical_conditions=conditions,input_model_shape=source['instance']['shape'],actual_shape=d['instance']['shape'],exact_match_retained_instance=True,full_local_dimension=3,lowering_operator=B,physical_charges_resolved=None,forward_hoppings=len(edges),adjoints=192,number_interpreted_terms=len(physical.terms),basis=basis.record(),bound_history_texts=text_checks,bound_states=state_checks,elapsed_seconds=time.monotonic()-start,qualification='Retained numerical spectral-index qualifications are inherited, not improved or replaced. Byte identity plus exact physical-input match makes prior state/action checks applicable. No new Hamiltonian solve.'))
print('AUDIT_DONE',time.monotonic()-start,flush=True)
