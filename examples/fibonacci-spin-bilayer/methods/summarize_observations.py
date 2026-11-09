from pathlib import Path
import json,itertools
import numpy as np
from scipy import linalg
from autotqft.numerical import modular,records
from case_paths import MES as W
def dec(v):
 if isinstance(v,dict):
  if set(v)=={'real','imag'}:return complex(v['real'],v['imag'])
  return {k:dec(w) for k,w in v.items()}
 if isinstance(v,list):return [dec(w) for w in v]
 return v
def load(p):return dec(json.loads((W/p).read_text()))
def canonical(c):return c*np.exp(-1j*np.angle(c[0]))
obs=load('two_cut_overlap_analysis.json');G=np.asarray(obs['source_gram']);R=np.asarray(obs['recorded_C4']['matrix']);Gs=np.asarray(obs['recorded_source_gram']);K=linalg.solve(Gs,R)
summary={'cuts':{},'precision':'complex128/float64','no_new_eigensolves':True,'third_cut':'not contracted; see third_cut_decision.md'}
frames={};land={}
for cut in ['row','column']:
 s=load(cut+'_search.json');d=load(cut+'_independent_contraction.json');l=load(cut+'_landscape.json');land[cut]=l
 minima=[v for v in l['stationary_points'] if v['type']=='minimum'];maxima=[v for v in l['stationary_points'] if v['type']=='maximum']
 C=np.asarray(l['candidate_coefficients_original']);CA=np.asarray(s['original_coefficients']);labels=np.asarray(l['API_basin_labels']);fr=[]
 for i,j in itertools.product(np.where(labels==0)[0],np.where(labels==1)[0]):fr.append(np.column_stack([canonical(CA[:,i]),canonical(CA[:,j])]))
 frames[cut]=fr
 summary['cuts'][cut]=dict(source_to_Q=s['source_to_Q'],QR_gram=s['QR_gram'],QR_reconstruction_residual=s['QR_reconstruction_residual_frobenius'],minimum_S2_nats=[v['renyi2_nats'] for v in minima],S1_at_API_minima_nats=[v['entropy_nats'] for v in d['svd_checks'] if v['label'].startswith('candidate')],tangent_curvatures=[v['tangent_S2_Hessian'] for v in minima],candidate_coefficients_original=C,candidate_gram=l['candidate_gram'],basin_counts=l['API_basin_counts'],maximum_API_to_stationary_bloch_distance=max(l['API_bloch_distances']),maximum_API_ray_gradient=max(v['ray_gradient_norm'] for v in s['attempts']),optimizer_status_counts={str(k):sum(v['status']==k for v in s['attempts']) for k in sorted(set(v['status'] for v in s['attempts']))},maximum_cached_direct_S2_difference=max(abs(v['cached_direct_entropy_difference']) for v in s['attempts']),maximum_independent_S2_difference=max(abs(v) for v in d['API_entropy_differences']),maximum_SVD_S2_difference=max(abs(v['quartic_minus_SVD_entropy']) for v in d['svd_checks']),minimum_local_barrier_S2=min(v['renyi2_nats'] for v in l['stationary_points'] if v['type']=='saddle')-minima[1]['renyi2_nats'],global_entropy_contrast=max(v['renyi2_nats'] for v in maxima)-minima[0]['renyi2_nats'],stationary_types=[v['type'] for v in l['stationary_points']],block_shapes=d['block_shapes'])
# Restart sensitivity of the actual raw and phase-fixed 2x2 matrices, no branch chosen by a target.
X0=np.asarray(obs['X21']);F0=np.asarray(obs['phase_fixed_branches'][0]['matrix']);maxraw=0.;maxfixed=0.;n=0
for c2 in frames['column']:
 for c1 in frames['row']:
  X=c2.conj().T@G@c1
  maxraw=max(maxraw,np.linalg.norm(X-X0));maxfixed=max(maxfixed,np.linalg.norm(modular.phase_fixed_overlap(X)['matrix']-F0));n+=1
# Compare full sampled S2 landscapes under the measured, not idealized, projected C4.
rng=np.random.default_rng(210022);diff=[]
def entropy(c,cut):
 A=np.asarray(summary['cuts'][cut]['source_to_Q']);q=linalg.solve(A,c);q/=np.linalg.norm(q)
 r=np.array([2*(q[0].conjugate()*q[1]).real,2*(q[0].conjugate()*q[1]).imag,abs(q[0])**2-abs(q[1])**2]);d=land[cut]
 return -np.log(d['purity_constant']+np.asarray(d['purity_linear'])@r+r @ np.asarray(d['purity_quadratic'])@r)
for _ in range(1000):
 c=rng.normal(size=2)+1j*rng.normal(size=2);c/=np.sqrt(np.vdot(c,G@c).real)
 diff.append(entropy(K@c,'column')-entropy(c,'row'))
summary['overlap']={k:obs[k] for k in ['X21','X21_magnitudes','X21_unitarity_defect','metric_identity_defect','X21_singular_values','phase_fixed_branches','active_C4_in_row_frame','matched_X21','matched_X21_minus_active_adjoint','C4_cut_ray_matches']}
summary['overlap']['restart_sensitivity']=dict(number_of_frame_pair_comparisons=n,max_raw_X21_Frobenius_difference=maxraw,max_anchor00_fixed_Frobenius_difference=maxfixed,scope='Canonical first-source-coefficient gauge, fixed entropy-order labels, finite restarts only; not a state-error confidence interval.')
summary['overlap']['C4_landscape_comparison']=dict(count=1000,seed=210022,max_abs_S2_difference=max(abs(np.array(diff))),mean_S2_difference=np.mean(diff),scope='Using projected raw recorded C4 in the original metric; not a new physical action or improved state residual.')
summary['overlap']['matched_vs_active_adjoint_Frobenius']=np.linalg.norm(np.asarray(obs['matched_X21_minus_active_adjoint']))
(W/'finite_observable_summary.json').write_text(json.dumps(records.json_values(summary),indent=2,allow_nan=False)+'\n')
with (W/'entropy_candidates.tsv').open('w') as f:
 f.write('cut\tlabel_by_S2\tS2_nats\tS1_at_API_representative_nats\tc0_real\tc0_imag\tc1_real\tc1_imag\thessian_min\thessian_max\trestart_count\n')
 for cut,s in summary['cuts'].items():
  C=np.asarray(s['candidate_coefficients_original'])
  for j in range(2):
   vals=[cut,j,s['minimum_S2_nats'][j],s['S1_at_API_minima_nats'][j],C[0,j].real,C[0,j].imag,C[1,j].real,C[1,j].imag,*s['tangent_curvatures'][j],s['basin_counts'][j]]
   f.write('\t'.join(str(v) for v in vals)+'\n')
print(json.dumps(records.json_values(summary),indent=2),flush=True)
