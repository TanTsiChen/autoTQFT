"""Independent coverage, provenance and verdict audit of all 175 rows."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import json
import os
import re

ROOT=Path(__file__).resolve().parents[1]


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    data=json.loads((ROOT/'results/classes_round6.json').read_text())
    rows=data['records']
    expected=set()
    for c in range(40,65,8):
        expected.update((f'D{c}:center',f'D{c}:quarter'))
        expected.update(f'D{c}:k{k}' for k in range(4,c//2+1,4))
        t=c//8
        # Independent enumeration by all four counts rather than eliminating i.
        for p in range(t+1):
            for a in range(t+1):
                for b in range(t+1):
                    for i in range(t+1):
                        if 2*p+a+b+i!=t or a%2 or p+a+b==0:continue
                        expected.add(f'E8(t={t};p={p},a={a},b={b},i={i})')
    assert len(expected)==175
    assert len(rows)==len({r['class_id'] for r in rows})==175
    assert {r['class_id'] for r in rows}==expected
    assert [r['gain_bound'] for r in rows]==sorted((r['gain_bound'] for r in rows),reverse=True)
    source_paths={name:ROOT/name for name in data['source_sha256']}
    for name,path in source_paths.items():assert digest(path)==data['source_sha256'][name]
    old=json.loads((ROOT/'results/neighbours_round5.json').read_text())
    assert sum(r['status']=='excluded' for r in old['D_inner_classes']+old['E8_all_involution_classes'])==33
    additions={}
    for name in ('semispin_round6','round6_e8','round6_e8_quantum','round6_pure_b','round6_e8_purea','round6_e8_purea8','round6_e8_d4','round6_e8_mixed_higha'):
        payload=json.loads((ROOT/f'results/{name}.json').read_text())
        check=json.loads((ROOT/f'results/{name}_verification.json').read_text())
        assert check['status']=='PASS'
        for row in payload['records']:
            key=row.get('class_id',row.get('class'))
            assert key not in additions
            additions[key]=row
    assert len(additions)==data['newly_closed']
    quarter=json.loads((ROOT/'results/quarter_round6.json').read_text())
    refinements={r['class_id']:r for r in quarter['records']}
    for r in rows:
        assert r['base_rank']==5*r['c']//8
        assert r['gain_bound']==r['full_rank_upper']-r['base_rank']
        if r['class_id'] in additions:
            assert not r['round5_closed'] and r['closed']
            assert r['full_rank_exact']==additions[r['class_id']]['full_rank_exact']==r['base_rank']
        elif not r['round5_closed']:
            assert not r['closed'] and r['full_rank_exact'] is None
            assert r['certificate_key']=='M' and r['full_rank_upper']==r['c']
        if r['class_id'] in refinements:
            assert r['round5_closed'] and r['closed'] and r['certificate_key']=='Q6'
            assert r['full_rank_exact']==refinements[r['class_id']]['full_rank_exact']
        if r['closed']:
            assert r['full_rank_upper']<=r['base_rank']
            if r['full_rank_exact'] is not None:
                assert r['full_rank_exact']==r['attained_rank']==r['full_rank_upper']
    closed=sum(r['closed'] for r in rows)
    exact=sum(r['full_rank_exact'] is not None for r in rows)
    assert closed==data['classes_closed']==33+len(additions)
    assert exact==data['classes_exact']==closed-2+len(refinements)
    assert data['previously_closed_intervals_refined']==len(refinements)==2
    assert sum(r['class_id'].startswith('D') and r['closed'] for r in rows)==34
    unresolved=[r for r in rows if not r['closed']]
    assert len(unresolved)==data['classes_unresolved']==175-closed
    assert all(r['class_id'].startswith('E8') for r in unresolved)
    assert all(r['parameters']['p']==0 for r in unresolved)
    priority=data['original_142_priority']
    assert len(priority)==len(set(priority))==142
    keyed={r['class_id']:r for r in rows}
    assert set(priority)=={r['class_id'] for r in rows if not r['round5_closed']}
    gains=[keyed[k]['initial_gain_bound'] for k in priority]
    assert gains==sorted(gains,reverse=True)
    with (ROOT/'results/classes_round6.csv').open() as stream:
        reader=csv.DictReader(stream)
        assert reader.fieldnames==['class','c','base rank','gain bound','verdict','certificate']
        table=list(reader)
    assert [r['class'] for r in table]==[r['class_id'] for r in rows]
    tex=(ROOT/'results/classes_round6_table.tex').read_text()
    assert sum(line.count('&')==5 and not line.startswith('\\') for line in tex.splitlines())==175
    for basename in ('semispin_round6','round6_e8','round6_e8_quantum','round6_pure_b','round6_e8_purea','round6_e8_purea8','round6_e8_d4','round6_e8_mixed_higha','quarter_round6','round6_bw40','round6_bw_sylow'):
        p=ROOT/f'results/{basename}.json'
        v=json.loads((ROOT/f'results/{basename}_verification.json').read_text())
        assert v['status']=='PASS'
        reference=v.get('artifact_sha256',v.get('results_sha256'))
        if reference is not None:assert reference==digest(p)
        for name,expected_digest in v.get('dependency_sha256',{}).items():
            assert digest(ROOT/name)==expected_digest
    bw=json.loads((ROOT/'results/round6_bw40.json').read_text())
    comp=json.loads((ROOT/'results/compensation_round6.json').read_text())
    assert not comp['reverse_transport_diagnostic']['universal_full_compensation_proved']
    assert [(x['base_full_rank'],x['self_neighbour_full_rank'],x['exchange_neighbour_full_rank'])
            for x in comp['same_base_separating_pairs']]==[(21,21,25),(25,25,21)]
    # Check labels across all included proof fragments, not only the main file.
    source=['K13_REPORT.tex','round6_semispin.tex','round6_e8.tex','round6_e8_quantum.tex','round6_pure_b.tex','round6_e8_purea.tex','round6_e8_purea8.tex','round6_e8_d4.tex',
            'round6_mixed_a2.tex','round6_mixed_lowb.tex','round6_e8_mixed_higha.tex',
            'round6_quarter.tex','round6_compensation.tex','results/round6_bw40.tex','results/round6_bw_sylow.tex']
    labels=[]
    for name in source:labels+=re.findall(r'\\label\{([^}]+)\}',(ROOT/name).read_text())
    assert len(labels)==len(set(labels)),[k for k,v in Counter(labels).items() if v>1]
    out=dict(status='PASS',classes_total=175,classes_closed=closed,classes_exact=exact,
             newly_closed=len(additions),unresolved_classes=175-closed,original_priority_records=142,
             previously_closed_intervals_refined=len(refinements),
             six_column_table_rows=175,unresolved_route_families=4,
             artifact_sha256={str(p.relative_to(ROOT)):digest(p) for p in
               [ROOT/'results/classes_round6.json',ROOT/'results/classes_round6.csv',ROOT/'results/classes_round6_table.tex']},
             scope='Coverage/provenance verified; unresolved rows and full compensation remain open')
    (ROOT/'results/classes_round6_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='artifact_sha256'},indent=2))


if __name__=='__main__':main()
