"""Compact completed records for physical interpretation; no state solve."""
from cut_tools import *
labels=['strip16','strip8','termination16','diagonal16','rotated16']
results={s:read('landscape_'+s+'.json') for s in labels}
ret=read('retained_pair_recheck.json');cross=read('cross_cut_comparisons.json');delta=ret['basis_difference_opnorm']
summary=[];raw=[];lines=['# Completed cut and local-action observations','', 'All entropies are Renyi-2 in nats. Global minimum is index 0; other reported minima are local. Original eigenray coefficient gauge is retained; c0 is real and nonnegative.','']
for s,r in results.items():
 meas=read('measured_'+s+'.json');mi=r['entropy_local_minima'];ma=r['entropy_local_maxima'];pmin=r['global_entropy_maximum']['purity']
 # Normalization corrections at 1e-14 are negligible but not omitted in bound.
 eps=4*(delta+2e-14)
 emp=-np.log(1-eps/pmin)
 diag=dict(label=s,number_found_entropy_minima=len(mi),number_found_entropy_maxima=len(ma),stationary_point_count=len(r['stationary_points']),unresolved_optimization_count=len(r['search']['unresolved_optimizations']),gram_defect=meas['gram_defect'],maximum_block_direct_purity_error=max(b['direct_tensor_error'] for b in meas['block_records']),maximum_stationarity_residual=max(z['tangent_stationarity_residual'] for z in r['stationary_points']),global_minimum_certificate_margin=r['global_entropy_minimum']['global_purity_maximum_certificate_margin'],global_maximum_certificate_margin=r['global_entropy_maximum']['global_purity_minimum_certificate_margin'],quadratic_tensor_error=r['quadratic_vs_tensor_max_error'],empirical_two_preparation_uniform_S2_difference_bound=emp,cut_counts=r['cut']['crossing_D1_direction_counts'],minimum_Gram=np.array(r['minimum_Gram']),eigenray_S2=r['eigenray_S2_nats'],minimum_splitting=mi[1]['S2_nats']-mi[0]['S2_nats'],global_maximum=r['global_entropy_maximum']['S2_nats'])
 summary.append(diag)
 lines += [f'## {s}', f"D1 crossing counts: {diag['cut_counts']}; found extrema: {len(mi)} minima, {len(ma)} maxima; stationary points: {diag['stationary_point_count']}; unresolved optimizer results: {diag['unresolved_optimization_count']}.",f"Global entropy range: {mi[0]['S2_nats']:.12f} to {diag['global_maximum']:.12f}; secondary-minimum excess: {diag['minimum_splitting']:.12f}.",f"Minima Gram: {np.array(diag['minimum_Gram']).tolist()}",f"Empirical all-ray S2 continuity bound between the two retained preparations: {emp:.5g}; not a rigorous true-eigenstate error bar.",'']
 for j,z in enumerate(mi):
  O=r['geometry_projected_operators']['D1_geometry_anisotropy'];comparison=z['geometry_operator_comparison']['D1_geometry_anisotropy'];ev=np.array(O['eigenvalues']);center=ev.mean();radius=(ev[-1]-ev[0])/2
  bonds=[z['projected_observables']['D1_b'+str(k)] for k in range(3)]
  row=dict(cut=s,minimum_index=j,coefficients=z['coefficients'],bloch_vector=z['bloch_vector'],S2_nats=z['S2_nats'],minimum_energy=z['energy'],nematic_x=z['projected_observables']['D1_nematic_x'],nematic_y=z['projected_observables']['D1_nematic_y'],nematic_angle_degrees=z['nematic_angle_radians']*180/np.pi,nematic_magnitude=z['nematic_magnitude'],D1_bond_expectations=bonds,geometry_anisotropy_weights=O['weights'],geometry_anisotropy_expectation=comparison['expectation'],geometry_anisotropy_fraction_of_available_half_width=(comparison['expectation']-center)/radius,geometry_anisotropy_eigenvector_overlap_abs_squared=comparison['overlap_abs_squared'],crossing_D1_mean_energy=z['geometry_operator_comparison']['cross_boundary_D1_mean']['expectation'],entropy_tangent_curvatures=z['entropy_tangent_curvatures'])
  raw.append(row)
  lines += [f"minimum {j}: c={np.array(row['coefficients']).tolist()}; z={row['bloch_vector'][2]:.9f}",f"  <Nx,Ny>=({row['nematic_x']:.12g},{row['nematic_y']:.12g}); angle={row['nematic_angle_degrees']:.8f} degrees; |N|={row['nematic_magnitude']:.12g}",f"  <b0,b1,b2>={bonds}; mean crossing-D1 bond={row['crossing_D1_mean_energy']:.12g}",f"  cut-defined anisotropy half-width fraction={row['geometry_anisotropy_fraction_of_available_half_width']:.9f}; eigenvector fidelities={row['geometry_anisotropy_eigenvector_overlap_abs_squared']}",f"  S2 tangent curvatures={row['entropy_tangent_curvatures']}",'']
# Two-spin local action is explicitly reused, not remeasured from wrong states.
sym=read(OLD/'N8_k00_symmetry_order.json');obs={x['name']:np.array(x['projected']['matrix']) for x in sym['order']}
Nx,Ny=obs['D1_nematic_x'],obs['D1_nematic_y']
local_algebra=dict(Nx=Nx,Ny=Ny,Nx_width=float(np.diff(np.linalg.eigvalsh(Nx))[0]),Ny_width=float(np.diff(np.linalg.eigvalsh(Ny))[0]),offdiagonal_relation_Ny_plus_i_Nx=Ny[0,1]+1j*Nx[0,1],notes='Within this two-ray frame Nx and Ny act approximately as orthogonal transverse Pauli components. Diagonal values are small by C3, but their coherent offdiagonal action is finite. Nematic extrema do not exhaust full-state response.')
relations=[]
for r in cross['comparisons']:
 if r['bra_cut']=='strip16' or (r['bra_cut']=='diagonal16' and r['ket_cut']=='rotated16'):
  relations.append(r)
  lines += [f"Raw |overlap| {r['bra_cut']} bra vs {r['ket_cut']} ket (own-entropy ordering): {r['abs_overlap']}",'']
lines += [f"Symmetry control: direct-vs-transport tensor max error {cross['C3_control']['predicted_vs_direct_rotated_tensor_error']}",f"Independent diagonal-cut check: {cross['independent_state_check']}"]
dump('assessment_records.json',dict(quality=summary,minima_and_local_action=raw,local_algebra=local_algebra,selected_cross_comparisons=relations,C3_control=cross['C3_control'],independent_state_check=cross['independent_state_check'],scope='Complete finite-size Renyi-2 records. All raw Grams and cross-overlaps are unfitted. Empirical preparation comparison bounds differences between retained searches, not unknown spectral-index or common-method errors.'))
Path('assessment_observations.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines),flush=True)
