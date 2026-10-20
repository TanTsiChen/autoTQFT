"""Index the verified round-10 exclusions, retaining the open proper images."""
from pathlib import Path
import csv
import hashlib
import json
import os

ROOT=Path(__file__).resolve().parents[1]
STATUS='STATUS: NOT-KILLED; classes_closed=175/175; bw40_branches_closed=0/4'


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    full=json.loads((ROOT/'results/round9_d9_full_images.json').read_text())
    inputs=[r for r in full['records'] if r.get('anomaly_free_rank_upper_from_toral_form',0)>25]
    assert len(inputs)==13 and max(r['lattice_image_rank'] for r in full['records'])==24
    assert all(r['class_index']==0 for r in full['records'] if r['lattice_image_rank']==24)
    verification_paths=[];rows=[];max_memory=0;inverse_values=rup_additions=cubic_words=0
    for rec in inputs:
        i,j=rec['class_index'],rec['section_index']
        path=ROOT/'results'/f'round10_d9_verification_{i}_{j}.json'
        verification_paths.append(path);checked=json.loads(path.read_text())
        assert checked['status']=='PASS_NO_ANOMALY_FREE_FULL_IMAGE_LIFT'
        assert checked['fixed_torus_is_free_anomaly_radical_for_every_phase']
        for name,h in checked['source_sha256'].items():assert digest(ROOT/name)==h
        for kind in ('mixed','anomaly','sat','verification'):
            artifact=json.loads((ROOT/'results'/f'round10_d9_{kind}_{i}_{j}.json').read_text())
            max_memory=max(max_memory,artifact['maximum_resident_set_bytes'])
        max_memory=max(max_memory,checked['proof'].get('checker_maximum_resident_set_bytes',0))
        inverse_values+=checked['inverse_gram_type_evaluations']
        rup_additions+=checked['proof']['rup_additions_verified']
        cubic_words+=checked['full_image_cubic_words_produced']
        rows.append(dict(class_index=i,section_index=j,lattice_image_rank=rec['lattice_image_rank'],
                         fixed_torus_rank=len(rec['fixed_torus_basis']),phase_dimension=checked['phase_quotient_dimension'],
                         cubic_image_words=checked['full_image_cubic_words_produced'],
                         independent_phase_equations=checked['phase_polynomials_independently_verified'],
                         rup_additions=checked['proof']['rup_additions_verified'],
                         status='NO_ANOMALY_FREE_FULL_IMAGE_LIFT'))
    extra=['round10_d9_kernel_bounds_verification.json','round10_d9_hyperplanes_verification.json','round10_rup_checker_validation.json']
    extra_paths=[ROOT/'results'/name for name in extra]
    for path in extra_paths:
        record=json.loads(path.read_text())
        assert record['status'].startswith('PASS')
        for name,h in record.get('source_sha256',{}).items():assert digest(ROOT/name)==h
        max_memory=max(max_memory,record.get('maximum_resident_set_bytes',0))
    for name in ['round10_d9_eighth_phases.json','round10_d9_kernel_bounds.json','round10_d9_hyperplanes.json']:
        max_memory=max(max_memory,json.loads((ROOT/'results'/name).read_text())['maximum_resident_set_bytes'])
    assert max_memory<4*1024**3
    with (ROOT/'results/round10_d9_full_images.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    table=[r'\begin{longtable}{rrrrrrr}',r'\toprule Class&Section&$b$&$f$&$d$&Cubic values&Replay equations\\\midrule',r'\endhead']
    table += ['&'.join(str(r[k]) for k in ['class_index','section_index','lattice_image_rank','fixed_torus_rank','phase_dimension','cubic_image_words','independent_phase_equations'])+r'\\' for r in rows]
    table += [r'\bottomrule',r'\end{longtable}']
    (ROOT/'results/round10_d9_full_images_table.tex').write_text('\n'.join(table)+'\n')
    with (ROOT/'results/round9_d9_classes.csv').open() as stream:classes=list(csv.DictReader(stream))
    fields=list(classes[0]);position=fields.index('full_images_anomaly_unresolved');fields.insert(position,'full_images_excluded_by_cubic_anomaly')
    for row in classes:
        row['full_images_excluded_by_cubic_anomaly']=sum(r['class_index']==int(row['class_index']) for r in rows)
        assert row['full_images_excluded_by_cubic_anomaly']==int(row['full_images_anomaly_unresolved'])
        row['full_images_anomaly_unresolved']=0
    with (ROOT/'results/round10_d9_classes.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(classes)
    result=dict(status='PASS_FULL_IMAGES_AND_RANK23_SIGN_IMAGES_ONLY',full_branch_closed=False,
                full_image_anomaly_exclusions_verified=13,containing_images_excluded_at_rank26=516,
                remaining_full_image_anomaly_problems=0,cubic_image_words_produced=cubic_words,
                inverse_gram_type_evaluations=inverse_values,rup_additions_verified=rup_additions,
                affine_sign_subspaces_with_kernel_bounds=2825,rank23_sign_hyperplanes_excluded=2**24-1,
                rank23_sign_orbits_verified=79,proper_subimage_enumeration_complete=False,
                remaining_rank26_image_kernel_pairs=[[b,26-b] for b in range(7,23)],
                maximum_recorded_process_resident_set_bytes=max_memory,
                source_sha256={str(p.relative_to(ROOT)):digest(p) for p in verification_paths+extra_paths+
                               [ROOT/'results/round9_d9_verification.json',ROOT/'results/round10_d9_eighth_phases.json']})
    target=ROOT/'results/round10_d9_verification.json';target.write_text(json.dumps(result,indent=2)+'\n')
    previous=json.loads((ROOT/'results/round9_status.json').read_text())
    status=dict(status_line=STATUS,round=10,classes_closed=175,bw40_branches_closed=0,task_complete=False,
                D9_quotient_classes_with_exact_maximum=0,D9_containing_lattice_images=516,
                D9_full_image_no_lift=398,D9_full_image_rank_at_most25=105,D9_full_image_anomaly_exclusions=13,
                D9_remaining_full_images=0,D9_proper_subimages_complete=False,
                D9_rank23_sign_hyperplanes_excluded=2**24-1,
                remaining_rank26_image_kernel_pairs=result['remaining_rank26_image_kernel_pairs'],
                branches=[dict(branch=name,closed=False,full_rank_exact=None,
                               round10_status='all_containing_full_images_excluded_at_rank26_and_proper_image_reductions' if name=='D9' else 'not_started')
                          for name in ['D9','D8','E7A2','E7A1']],
                base=dict(full_rank_exact=None,verified_lower_bound=25,round10_status='not_started'),
                remaining_obligation='Proper lattice images of ranks 7 through 22, with complete compatible phases, central kernels, and cubic anomalies; then D8, E7A2, E7A1 and the base.',
                preserved_round7_ledger_sha256=previous['preserved_round7_ledger_sha256'],verification_sha256=digest(target))
    (ROOT/'results/round10_status.json').write_text(json.dumps(status,indent=2)+'\n')
    print(STATUS);print(json.dumps({k:v for k,v in result.items() if k!='source_sha256'},indent=2))


if __name__=='__main__':main()
