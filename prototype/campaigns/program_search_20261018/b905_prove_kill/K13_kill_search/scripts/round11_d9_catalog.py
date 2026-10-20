"""Honest rank/kernel ledger for the verified round-11 proper-image scope."""
from pathlib import Path
import csv
import hashlib
import json
import os

ROOT=Path(__file__).resolve().parents[1]
STATUS='STATUS: NOT-KILLED; classes_closed=175/175; bw40_branches_closed=0/4'


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round11_d9_rank22_verification.json','results/round11_d9_filtration_verification.json',
           'results/round11_d9_class58_verification.json','results/round11_d9_rank20_verification.json',
           'results/round10_d9_verification.json','results/round11_d9_gap_memory.json']
    names += [f'results/round11_d9_rank20_verification_{i}.json' for i in range(11)]
    checked=[json.loads((ROOT/n).read_text()) for n in names]
    for result in checked:
        assert result['status'].startswith('PASS')
        for name,digest in result.get('source_sha256',{}).items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    full=json.loads((ROOT/'results/round9_d9_full_images.json').read_text())['records']
    thresholds={0:22,1:20,4:18,19:18,48:18,58:20}
    rows=[];remaining_cover={}
    for b in range(6,25):
        possible=[]
        if 7<=b<=21:
            for r in full:
                ci=r['class_index']
                if ci==0 or r['lattice_image_rank']<=b:continue
                if ci in thresholds and b>=thresholds[ci]:continue
                possible.append([ci,r['section_index']])
        remaining_cover[str(b)]=possible
        rows.append(dict(image_rank=b,required_toral_kernel_rank=26-b,
                         pure_sign_images='OPEN' if 7<=b<=21 else 'EXCLUDED',
                         non_sign_images='OPEN' if possible else 'EXCLUDED',
                         remaining_non_sign_containing_representatives=len(possible)))
    assert all(not remaining_cover[str(b)] for b in range(20,25))
    csv_path=ROOT/'results/round11_d9_rank_kernel.csv'
    with csv_path.open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    tex=['\\begin{center}','\\begin{tabular}{rrllr}','\\toprule',
         '$b$&$26-b$&Sign images&Non-sign images&Remaining cover rows\\\\\\midrule']
    tex += [f"{r['image_rank']}&{r['required_toral_kernel_rank']}&{r['pure_sign_images'].lower()}&{r['non_sign_images'].lower()}&{r['remaining_non_sign_containing_representatives']}\\\\" for r in rows]
    tex += ['\\bottomrule','\\end{tabular}','\\end{center}']
    (ROOT/'results/round11_d9_rank_kernel_table.tex').write_text('\n'.join(tex)+'\n')
    peaks=[]
    for p in (ROOT/'results').glob('round11_*.json'):
        record=json.loads(p.read_text())
        if isinstance(record,dict):peaks.append(record.get('maximum_resident_set_bytes',0))
    maximum=max(peaks);assert maximum<4*1024**3
    out=dict(status='PASS_VERIFIED_HIGH_RANK_PROPER_IMAGE_REDUCTIONS_ONLY',
             full_branch_closed=False,proper_subimage_enumeration_complete=False,
             all_image_ranks_at_least_22_excluded_at_action_rank26=True,
             all_non_sign_image_ranks_at_least_20_excluded_at_action_rank26=True,
             polynomial_rank14_subspaces_excluded=checked[0]['polynomial_rank14_subspaces_excluded'],
             parent48_subimage_rank_range_excluded=[18,23],
             parent58_rank20_hyperplanes_excluded=2**21-1,
             parent1_rank20_hyperplanes_excluded=2**21-1,
             rank_kernel_table=rows,remaining_non_sign_containing_image_cover=remaining_cover,
             remaining_rank26_image_kernel_pairs=[[b,26-b] for b in range(7,22)],
             remaining_pure_sign_image_ranks=list(range(7,22)),
             remaining_non_sign_image_ranks=[r['image_rank'] for r in rows if r['non_sign_images']=='OPEN'],
             maximum_recorded_process_resident_set_bytes=maximum,
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    verification=ROOT/'results/round11_d9_verification.json'
    verification.write_text(json.dumps(out,indent=2)+'\n')
    status=dict(status_line=STATUS,round=11,classes_closed=175,bw40_branches_closed=0,
                task_complete=False,D9_proper_subimages_complete=False,D9_verified_lower_bound=25,
                remaining_rank26_image_kernel_pairs=out['remaining_rank26_image_kernel_pairs'],
                remaining_pure_sign_image_ranks=out['remaining_pure_sign_image_ranks'],
                remaining_non_sign_image_ranks=out['remaining_non_sign_image_ranks'],
                branches=[dict(branch=name,closed=False,full_rank_exact=None,
                               round11_status='proper_image_reductions_incomplete' if name=='D9' else 'not_started')
                          for name in ['D9','D8','E7A2','E7A1']],
                base=dict(full_rank_exact=None,verified_lower_bound=25,round11_status='not_started'),
                remaining_obligation='Sign images of ranks 7–21 and non-sign images of ranks 7–19, including all compatible phases, central kernels and cubic anomalies; then D8, both E7 branches and the base.',
                preserved_round7_ledger_sha256=hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest(),
                verification_sha256=hashlib.sha256(verification.read_bytes()).hexdigest())
    (ROOT/'results/round11_status.json').write_text(json.dumps(status,indent=2)+'\n')
    print(STATUS)
    print('Remaining non-sign cover counts',[(r['image_rank'],r['remaining_non_sign_containing_representatives']) for r in rows if r['non_sign_images']=='OPEN'])


if __name__=='__main__':main()
