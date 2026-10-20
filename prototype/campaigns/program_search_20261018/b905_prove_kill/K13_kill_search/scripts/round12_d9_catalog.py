"""Verified round-12 image/kernel ledger; the full D9 branch remains open."""
from pathlib import Path
import csv
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]
STATUS = 'STATUS: NOT-KILLED; classes_closed=175/175; bw40_branches_closed=0/4'


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round11_d9_verification.json', 'results/round12_d9_rank19_verification.json',
             'results/round12_d9_parent37_verification.json', 'results/round12_d9_parent58_verification.json',
             'results/round12_d9_general_phase_verification.json', 'results/round10_d9_verification_40_0.json',
             'results/round12_d9_sign_transfer_verification.json', 'results/round12_d9_frame_kernel_verification.json']
    checked = [json.loads((ROOT/n).read_text()) for n in names]
    for rec in checked:
        assert rec['status'].startswith('PASS')
        for n, digest in rec['source_sha256'].items():
            assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
    old, one, thirtyseven, fiftyeight, general, forty, signs, frame = checked
    assert signs['all_sign_images_excluded_at_action_rank26']
    assert frame['exact_projection_classes_excluded_at_rank26'] == [0, 12]
    frame_rows = {r['class_index']: r for r in frame['records']}
    assert one['parent1_rank19_excluded'] and thirtyseven['parent37_rank19_excluded']
    assert fiftyeight['last_general_phase_excluded']
    assert fiftyeight['verified_conjugate_destinations'] == [[54, 40, 19], [109, 37, 20], [164, 54, 20]]
    assert general['extension_index'] == 164 and general['action_rank_upper'] == 25
    full = json.loads((ROOT/'results/round9_d9_full_images.json').read_text())['records']
    assert old['remaining_non_sign_containing_image_cover']['19'] == [[1, 0], [37, 0], [54, 0], [55, 0], [58, 0]]
    assert set(fiftyeight['parent_inclusions']) == {'54', '55'}
    thresholds = {0: 22, 1: 19, 4: 18, 19: 18, 37: 19, 48: 18, 54: 19, 55: 19, 58: 19}
    support_thresholds = {}
    for row in frame['records']:
        threshold = row['image_rank_threshold_excluded_by_direct_frame_enlargement']
        if threshold is not None:
            ci = row['class_index']
            support_thresholds[str(ci)] = threshold
            thresholds[ci] = min(thresholds.get(ci, 25), threshold)
    rows = []; remaining = {}
    for b in range(6, 25):
        possible = []
        if 7 <= b <= 18:
            for r in full:
                ci = r['class_index']
                if ci in (0, 12) or r['lattice_image_rank'] <= b or b >= thresholds.get(ci, 25):
                    continue
                possible.append([ci, r['section_index']])
        remaining[str(b)] = possible
        rows.append(dict(image_rank=b, required_toral_kernel_rank=26-b,
                         pure_sign_images='EXCLUDED',
                         non_sign_images='OPEN' if possible else 'EXCLUDED',
                         remaining_non_sign_containing_representatives=len(possible)))
    csv_path = ROOT/'results/round12_d9_rank_kernel.csv'
    with csv_path.open('w') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    tex = ['\\begin{center}', '\\begin{tabular}{rrllr}', '\\toprule',
           '$b$&$26-b$&Sign images&Non-sign images&Remaining cover rows\\\\\\midrule']
    tex += [f"{r['image_rank']}&{r['required_toral_kernel_rank']}&{r['pure_sign_images'].lower()}&{r['non_sign_images'].lower()}&{r['remaining_non_sign_containing_representatives']}\\\\" for r in rows]
    tex += ['\\bottomrule', '\\end{tabular}', '\\end{center}']
    (ROOT/'results/round12_d9_rank_kernel_table.tex').write_text('\n'.join(tex)+'\n')
    kernel_constraints = []
    for b, cover in remaining.items():
        for ci, si in cover:
            row = frame_rows[ci]
            possible_e = row['possible_kernel_moving_intersection_ranks']
            assert possible_e
            q, d = row['permutation_rank'], row['moving_frame_dimension']
            trigger = row['polynomial_rank_threshold_for_direct_frame_enlargement']
            kernel_constraints.append(dict(image_rank=int(b), required_kernel_rank=26-int(b),
                exact_permutation_class=ci, containing_section=si, permutation_rank=q,
                moving_frame_dimension=d, kernel_moving_intersection_min=min(possible_e),
                kernel_moving_intersection_max=max(possible_e),
                pure_sign_polynomial_rank_min=max(0, int(b)-q-8),
                pure_sign_polynomial_rank_max=min(row['invariant_polynomial_dimension'], int(b)-q),
                polynomial_rank_trigger='' if trigger is None else trigger,
                frame_intersection_min_if_trigger='' if trigger is None else max(0, 7-q),
                frame_intersection_max=min(row['fixed_frame_dimension'], 26-int(b)),
                kernel_bound_constant=25+q-d-int(b), kernel_bound_rule='constant + intersection rank',
                status='OPEN_COVER_ROW'))
    constraints_path = ROOT/'results/round12_d9_remaining_kernel_constraints.csv'
    with constraints_path.open('w') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(kernel_constraints[0]))
        writer.writeheader(); writer.writerows(kernel_constraints)
    phase_checks = []
    for family in ('rank19', 'parent37'):
        for path in sorted((ROOT/'results').glob(f'round12_d9_{family}_verification_*.json')):
            check = json.loads(path.read_text()); assert check['status'].startswith('PASS')
            phase_checks.append(check)
    assert len(phase_checks) == 50
    peaks = []
    for path in (ROOT/'results').glob('round12_*.json'):
        rec = json.loads(path.read_text())
        if isinstance(rec, dict):
            peaks.append(rec.get('maximum_resident_set_bytes', 0))
    maximum = max(peaks); assert maximum < 4*1024**3
    out = dict(status='PASS_ALL_SIGN_AND_NON_SIGN_RANK_AT_LEAST_19_EXCLUSIONS',
               full_branch_closed=False, proper_subimage_enumeration_complete=False,
               all_image_ranks_at_least_22_excluded_at_action_rank26=True,
               all_image_ranks_at_least_19_excluded_at_action_rank26=True,
               all_sign_images_excluded_at_action_rank26=True,
               all_non_sign_image_ranks_at_least_19_excluded_at_action_rank26=True,
               exact_permutation_classes_excluded_at_rank26=[0, 12],
               direct_frame_enlargement_exact_quotient_thresholds=support_thresholds,
               frame_kernel_bound='k <= 25 + q - d + e - b',
               remaining_kernel_constraint_cover_rows=len(kernel_constraints),
               remaining_kernel_constraints_csv_sha256=hashlib.sha256(constraints_path.read_bytes()).hexdigest(),
               parent1_rank_range_excluded=[17, 21], parent2_rank_range_excluded=[17, 19],
               parent37_rank_range_excluded=[19, 20],
               parent58_rank_range_excluded=[19, 21], parent48_rank_range_excluded=[18, 23],
               rank_kernel_table=rows, remaining_non_sign_containing_image_cover=remaining,
               remaining_rank26_image_kernel_pairs=[[b, 26-b] for b in range(7, 19)],
               remaining_pure_sign_image_ranks=[],
               remaining_non_sign_image_ranks=list(range(7, 19)),
               binary_phase_orbits_verified=50,
               binary_phase_polynomials_verified=sum(r['polynomials_verified'] for r in phase_checks),
               binary_inverse_gram_evaluations=sum(r['inverse_gram_evaluations'] for r in phase_checks),
               binary_rup_additions_verified=sum(r['proof']['rup_additions_verified'] for r in phase_checks),
               general_eighth_phase_polynomials_verified=general['polynomials_verified'],
               general_eighth_phase_inverse_gram_evaluations=general['inverse_gram_evaluations'],
               general_eighth_phase_rup_additions_verified=general['proof']['rup_additions_verified'],
               maximum_recorded_process_resident_set_bytes=maximum,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    verification = ROOT/'results/round12_d9_verification.json'
    verification.write_text(json.dumps(out, indent=2)+'\n')
    status = dict(status_line=STATUS, round=12, classes_closed=175, bw40_branches_closed=0,
                  task_complete=False, D9_proper_subimages_complete=False, D9_verified_lower_bound=25,
                  all_D9_sign_images_excluded_at_rank26=True,
                  exact_permutation_classes_excluded_at_rank26=[0, 12],
                  remaining_rank26_image_kernel_pairs=out['remaining_rank26_image_kernel_pairs'],
                  remaining_pure_sign_image_ranks=out['remaining_pure_sign_image_ranks'],
                  remaining_non_sign_image_ranks=out['remaining_non_sign_image_ranks'],
                  branches=[dict(branch=n, closed=False, full_rank_exact=None,
                                 round12_status='proper_image_reductions_incomplete' if n == 'D9' else 'not_started')
                            for n in ['D9', 'D8', 'E7A2', 'E7A1']],
                  base=dict(full_rank_exact=None, verified_lower_bound=25, round12_status='not_started'),
                  remaining_obligation='Non-sign images of ranks 7–18, subject to the certified frame-kernel intersection constraints, with all compatible kernels and phases; then D8, both E7 branches and the base maximum.',
                  preserved_round7_ledger_sha256=hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest(),
                  verification_sha256=hashlib.sha256(verification.read_bytes()).hexdigest())
    (ROOT/'results/round12_status.json').write_text(json.dumps(status, indent=2)+'\n')
    print(STATUS)
    print('Binary phase polynomials', out['binary_phase_polynomials_verified'],
          'general eighth-phase polynomials', general['polynomials_verified'], flush=True)


if __name__ == '__main__':
    main()
