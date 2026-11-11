# NOT ready until the completed full N10 summary AND its human index
# assessment have been inspected. No eigensolve; new immutable outputs only.
from study_common import *
from fractions import Fraction as F

def load(p):return json.loads(Path(p).read_text())
assert Path('N10_coverage_qualified_numerical.md').exists()
cert=load('one_body_exact_certificate.json');lam=F(cert['lambda_safe_rational']);hs=F(cert['field_safe_rational']);hu=F(23,10);eps=F(1,10**7)
paths={7:'ed44/N7_gd2/summary.json',8:'ed44/N8_gd3/summary.json',9:'ed44/N9_independent_gd24/summary.json',10:'ed44/N10_gd24_1/summary.json'}
inputs=[];minima={};scans={}
for r,path in paths.items():
 rows=load(path);scans[r]=rows
 moms=[tuple(k) for row in rows for k in row['unitarily_equivalent_momenta']]
 assert sorted(moms)==[(i,j) for i in range(4) for j in range(4)]
 assert sum(row['dimension']*len(row['unitarily_equivalent_momenta']) for row in rows)==rows[0]['full_support']
 for row in rows:
  assert row['N']==r and len(row['physical_energies'])==row['requested_count']
  assert np.all(np.diff(row['physical_energies'])>=-1e-10)
  d=row['diagnostics'];res=d.get('physical_residuals',d.get('absolute_residual_norms'));assert res and max(res)<1.01e-8
 winner=min(rows,key=lambda row:row['physical_energies'][0]);e=F(float(winner['physical_energies'][0]));lo=e-eps;flo=lo-hu*r;gamma=min(flo,lam*(r-1))
 minima[r]=float(e)
 inputs.append(dict(r=r,source=path,momentum=winner['momenta'],sector_minimum_numerical=float(e),physical_lower_rational=str(lo),hopping_lower_rational=str(flo),gamma_lower_rational=str(gamma),gamma_branch='physical_f_r' if gamma==flo else 'singlet_one_body',energy_allowance_rational=str(eps),scope='Conditional on separately documented numerical lowest-index assignments and energy allowance. Not a rigorous lower input derived from a Ritz value or residual alone.'))
# This prewritten implementation relies on the completed k00 independent test.
# If a different class wins, reassess its critical index instead of bypassing.
assert inputs[-1]['momentum']==[0,0]
c=load('N10_k00_independent_comparison.json');assert c['both_requested_counts_returned'] and c['nearest_independent_energy_index']==0
assert abs(c['energy_differences_from_primary'][0])<1e-10 and c['phase_aligned_pair_difference_norms'][0]<1e-6
assert not c['independent_lower_than_primary_by_more_than_2e_7']
q8=next(row for row in scans[8] if row['momenta']==[0,0]);pair=q8['physical_energies'][:2];top=F(float(pair[1]))+eps
assert len(q8['physical_energies'])>=3 and top<F(-3,4)
neutral_candidates=[(row['physical_energies'][2] if row['momenta']==[0,0] else row['physical_energies'][0],row['momenta']) for row in scans[8]]
neutral_e,neutral_k=min(neutral_candidates)
known={0:(0.,'analytic scalar minimum','vacuum'),64:(float(64*hu),'analytic nominal scalar minimum','full occupation')}
lm=cert['lambda_exact_interval']['display_midpoint']
for n in [1,63]:known[n]=(float(hu*n)+lm,'analytic nominal one-body/hole minimum','one_body_exact_certificate.json')
for r,p in paths.items():
 known[r]=(minima[r],'numerically qualified full-sector minimum',p)
 known[64-r]=(minima[r]+float(hu*(64-2*r)),'numerically qualified minimum via particle-hole symmetry',p)
rows=[]
for n in range(65):
 weak=hs*n+lam*min(n,64-n);cand=[(weak,'certified_weak')]
 for x in inputs:
  r=x['r'];g=F(x['gamma_lower_rational'])
  if n>=r:cand.append((hs*n+F(n,r)*g,f'r{r}_particle_conditional'))
  if 64-n>=r:cand.append((hs*n+F(64-n,r)*g,f'r{r}_hole_conditional'))
  if n==r:cand.append((F(x['physical_lower_rational']),f'r{r}_direct_conditional'))
 best,source=max(cand,key=lambda z:z[0])
 if n==8:status='N8_observed_pair_with_separately_assessed_neutral_exterior'
 elif weak>F(-3,4):status='excluded_below_-0.75_by_certified_weak_bound'
 elif best>top:status='excluded_from_pair_conditionally_on_numerical_sector_indices'
 else:status='unresolved_for_unrestricted_comparison'
 ke,kt,kp=known.get(n,(None,'minimum_not_assessed; bounds_only',None))
 rows.append(dict(N=n,certified_weak_lower_rational=str(weak),certified_weak_lower_display=float(weak),best_lower_rational=str(best),best_lower_display=float(best),best_bound_source=source,margin_above_pair_top_upper=float(best-top),coverage_status=status,sector_minimum_estimate=ke,sector_minimum_status=kt,sector_minimum_source=kp))
unresolved=[x['N'] for x in rows if x['coverage_status']=='unresolved_for_unrestricted_comparison']
charged_lower_row=min((x for x in rows if x['N']!=8),key=lambda x:F(x['best_lower_rational']))
# Demonstrate rather than presume that N7 is the closest different charge.
e7=F(minima[7]);other_margin,other_n=min((F(x['best_lower_rational'])-(e7+eps),x['N']) for x in rows if x['N'] not in (7,8))
closest7=bool(other_margin>0 and not unresolved)
neutral_lo=F(float(neutral_e))-eps
charged_lo=F(charged_lower_row['best_lower_rational']);exterior_lo=min(neutral_lo,charged_lo)
sep=dict(internal_width=pair[1]-pair[0],neutral_exterior_energy=neutral_e,neutral_exterior_momentum=neutral_k,neutral_above_ground=neutral_e-pair[0],neutral_above_pair_top=neutral_e-pair[1],neutral_pair_top_gap_conditional_lower=float(neutral_lo-top),closest_different_charge_assessed_as_N7=closest7,N7_energy=minima[7],N7_above_ground=minima[7]-pair[0],N7_above_pair_top=minima[7]-pair[1],other_charge_bound_margin_above_N7_upper=float(other_margin),limiting_other_charge_for_this_margin=other_n,minimum_other_charge_lower_bound=charged_lower_row['best_lower_display'],charge_attaining_minimum_lower_bound=charged_lower_row['N'],different_charge_pair_top_gap_conditional_lower=float(charged_lo-top),unrestricted_pair_top_gap_conditional_lower=float(exterior_lo-top),unrestricted_above_ground_conditional_lower=float(exterior_lo-F(float(pair[0]))-eps),unrestricted_exterior_energy_estimate=min(minima[7],neutral_e) if closest7 else None,scope='Separate neutral, different-charge and unrestricted quantities. Conditional lower gaps inherit many-body index premises; rigorous weak bounds alone do not establish the unrestricted pair.')
rec=dict(physical_instance='instance_44.json',one_body_source='one_body_exact_certificate.json',theorem_source='inputs/history/completed-study/reused_history/few_particle_bound.md',operator_method='all_charge_bound_method.md',qualification_sources=['gd32_qualification.json','gd16_qualification.json','independent_ED_comparisons_01.json','N8_coverage_qualified_numerical.md','N9_coverage_qualified_numerical.md','N10_coverage_qualified_numerical.md','N10_k00_independent_comparison.json'],field_lower_rational=str(hs),field_upper_rational=str(hu),one_body_lower_rational=str(lam),numerical_input_allowance_rational=str(eps),sector_inputs=inputs,N8_pair_energies=pair,all_charges=rows,unresolved_charges_under_stated_numerical_premises=unresolved,unknown_actual_minimum_charges=[x['N'] for x in rows if x['sector_minimum_estimate'] is None],separations=sep,scope='All65 charges explicitly retained. Analytic weak exclusions are distinguished from conditional numerical exclusions. Exact rational propagation does not upgrade many-body index assignments to interval/inertia certificates. Bound-only sectors have unknown actual minima; they are not claimed solved. Rank2 refers to the observed low-energy window, not exact degeneracy.')
dump('charge_coverage_final_conditional.json',rec)
keys=['N','certified_weak_lower_display','best_lower_display','best_bound_source','margin_above_pair_top_upper','coverage_status','sector_minimum_estimate','sector_minimum_status','sector_minimum_source']
with Path('charge_coverage_final_conditional.tsv').open('x') as f:
 f.write('\t'.join(keys)+'\n')
 for x in rows:f.write('\t'.join('unknown' if x[k] is None else str(x[k]) for k in keys)+'\n')
print('UNRESOLVED_UNDER_NUMERICAL_PREMISES',unresolved,'CLOSEST_CHARGE7',closest7,'MARGIN',float(other_margin),'N21_N32',rows[21]['best_lower_display'],rows[32]['best_lower_display'],flush=True)
