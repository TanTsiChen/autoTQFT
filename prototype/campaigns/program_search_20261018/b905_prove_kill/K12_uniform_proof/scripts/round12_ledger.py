#!/usr/bin/env python
"""Update the ledger only from independently verified round-twelve results."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/round12'

def main():
    assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev'
    verification=json.loads((OUT/'verification.json').read_text())
    assert verification['passed'] and not verification['full_tuple_exclusion']
    proof=OUT/'index_eight_certificate.tex'
    assert verification['proof_sha256']==hashlib.sha256(proof.read_bytes()).hexdigest()
    refined=json.loads((OUT/'refinement_verification.json').read_text())
    assert refined['passed']
    assert refined['proof_sha256']==hashlib.sha256((OUT/'index_four_certificate.tex').read_bytes()).hexdigest()
    five=json.loads((OUT/'defect_five_verification.json').read_text())
    assert five['passed'] and five['full_tuple_exclusion'] and not five['KILL']
    assert five['proof_sha256']==hashlib.sha256((OUT/'defect_five_certificate.tex').read_bytes()).hexdigest()
    assert five['producer_certificate_sha256']==hashlib.sha256((OUT/'defect_five.json').read_bytes()).hexdigest()
    prior=json.loads((ROOT/'results/round11/tuple_status.json').read_text())
    current={k:v for k,v in prior.items() if k not in ('rows','stopped_at','nonplane_matrix_relaxation')}
    rows=prior['rows']
    for row in rows:
        if row['number'] in (4,9):
            row.update(method='all defect-four cuts; full-image refinement, exact phase bounds, and rank-one map-space determinant obstruction; b<=8',certificate_path='results/round12/index_four_certificate.tex',finite_certificate_path='results/round12/refinement_verification.json',verdict='INFEASIBLE',investigation=('round 12 first investigation; complete defect-four theorem closes tuple' if row['number']==4 else 'immediate consequence of the complete defect-four theorem; no separate investigation'))
        if row['number']==5:
            row.update(method='rank-ten code rigidity; separately affine mixed phases; local determinant-four/sixteen classification; rank-16 product anomaly bound',certificate_path='results/round12/defect_five_certificate.tex',finite_certificate_path='results/round12/defect_five_verification.json',verdict='INFEASIBLE',investigation='round 12 second investigation; all distinguished 16+16 cut partitions excluded')
    current.update(round=12,rows=rows,tuples_closed=15,active_tuple=None,active_investigation_order=[[21,9,12,4],[21,10,11,5]],remaining_tuples=[],remaining_active_cases=[],new_full_subcase_exclusions=['all defect-four index-eight (1,4) cuts','all defect-four index-four (1,16) and (4,4) cuts','all defect-four index-at-most-two cuts','defect-five all-index-at-most-two case','defect-five distinguished cut with a unimodular side','defect-five distinguished cut with a determinant-four side','defect-five even determinant-sixteen side at index two','defect-five split and odd index-two distinguished cuts'],normal_form_proved=False,all_fifteen_closed=True,genuine_phase_solution_constructed=False,status_line='tuples_closed=15/15')
    current['scope']='All fifteen weighted charge-32 tuples excluded. The general cut normal form and unrestricted all-charge statement are not proved.'
    current['status']='WEIGHTED_TUPLES_CLOSED'
    current['unrestricted_all_charge_status']='OPEN'
    current['remaining_active_parities']=[]
    current['transport_only']='Odd index-two transport is retained generally; for the distinguished rank-16 cut, the new product theorem supplies the required bound.'
    assert sum(row['verdict']=='INFEASIBLE' for row in rows)==15
    for folder in (OUT,ROOT/'results/round6'):
        (folder/'tuple_status.json').write_text(json.dumps(current,indent=2)+'\n')
        with (folder/'tuple_status.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    lines=[r'\begingroup\small\setlength{\tabcolsep}{3pt}',r'\begin{longtable}{@{}llll@{}}',r'\toprule',r'Tuple $(r,b,k,\delta)$ & Certificate & Method & Verdict\\\midrule\endhead']
    for row in rows:
        if row['k']>=13:cert={15:'Round 6',14:'Round 7',13:'Round 9'}[row['k']];method='All cuts; full phases';verdict='Excluded'
        elif row['number']==5:cert='Round 12';method='Rigid code; full phases';verdict='Excluded'
        else:cert='Round 12';method='All cuts; full phases';verdict='Excluded'
        lines.append(f"${row['tuple_r_b_k_delta']}$ & {cert} & {method} & {verdict}\\\\")
    lines.extend([r'\bottomrule',r'\end{longtable}\endgroup'])
    (OUT/'tuple_table.tex').write_text('\n'.join(lines)+'\n')
    cut_rows=[{'family':'defect-four unimodular half-cut','verdict':'EXCLUDED','certificate':'../round11/unimodular_certificate.tex','verification':'../round11/verification.json'}, {'family':'defect-four index-eight (1,4)','verdict':'EXCLUDED','certificate':'index_eight_certificate.tex','verification':'verification.json'}, {'family':'defect-four index-four (1,16)/(4,4)','verdict':'EXCLUDED','certificate':'index_four_certificate.tex','verification':'refinement_verification.json'}, {'family':'defect-four all indices at most two','verdict':'EXCLUDED','certificate':'index_four_certificate.tex','verification':'written rank-one and determinant proof'}]
    for family in ('defect-five distinguished 16+16 cut: unimodular side','defect-five distinguished 16+16 cut: determinant-four side','defect-five distinguished 16+16 cut: even determinant-sixteen side at index two','defect-five distinguished 16+16 cut: split or odd index two'):
        cut_rows.append({'family':family,'verdict':'EXCLUDED','certificate':'defect_five_certificate.tex','verification':'defect_five_verification.json'})
    with (OUT/'cut_family_status.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(cut_rows[0]));writer.writeheader();writer.writerows(cut_rows)
    paths=list(OUT.glob('*'))+list((ROOT/'scripts').glob('*round12*.py'))+[ROOT/p for p in ('K12_REPORT.tex','TODO.md','ARISTOTLE_TARGETS.txt','results/round6/tuple_status.csv','results/round6/tuple_status.json','results/K12_REPORT.pdf','results/report_build.json')]
    manifest={k:v for k,v in current.items() if k!='rows'}
    manifest['sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file() and p.name!='manifest.json'}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(current['status_line'])

if __name__=='__main__':main()
