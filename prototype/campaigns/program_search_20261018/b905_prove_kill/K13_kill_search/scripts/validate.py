"""Final integrity checks and independent small-space arithmetic audit."""
from pathlib import Path
import ast
import csv
import hashlib
import json
import os
import random
from algebra import affine_solve,quadratic_index,span,parity

ROOT=Path(__file__).resolve().parents[1]


def independent_subspaces(n):
    current={frozenset([0])};allspaces=set(current)
    while current:
        new=set()
        for V in current:
            for x in range(1,1<<n):
                if x in V:continue
                W=V|frozenset(v^x for v in V)
                if W not in allspaces:new.add(W)
        allspaces|=new;current=new
    return allspaces


def arithmetic_checks():
    rng=random.Random(13090513);affine=0;quadratic=0
    for n in range(1,9):
        for _ in range(40):
            eq=[(rng.randrange(1<<n),rng.randrange(2)) for _ in range(rng.randrange(1,n+5))]
            actual=[x for x in range(1<<n) if all(parity(a&x)==b for a,b in eq)]
            sol=affine_solve(eq,n,certificate=True)
            assert sol['consistent']==bool(actual)
            if actual:assert set(actual)=={sol['particular']^x for x in span(sol['kernel'])}
            else:
                a=b=0
                for i in sol['contradiction_rows']:a^=eq[i][0];b^=eq[i][1]
                assert a==0 and b==1
            affine+=1
    for n in range(1,6):
        spaces=independent_subspaces(n)
        for _ in range(40):
            G=[[0]*n for _ in range(n)]
            for i in range(n):
                G[i][i]=2*rng.randrange(2)
                for j in range(i):G[i][j]=G[j][i]=rng.randrange(2)
            def q(x):
                v=[(x>>i)&1 for i in range(n)]
                return sum(v[i]*G[i][j]*v[j] for i in range(n) for j in range(n))//2%2
            zeros={x for x in range(1<<n) if q(x)==0}
            best=max(len(V).bit_length()-1 for V in spaces if V<=zeros)
            assert best==quadratic_index(G)['witt_index']
            quadratic+=1
    return {'affine_systems_exhaustively_compared':affine,
            'quadratic_spaces_compared_with_all_subspaces':quadratic}


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    arithmetic=arithmetic_checks()
    scripts=sorted((ROOT/'scripts').glob('*.py'))
    for path in scripts:ast.parse(path.read_text(),filename=str(path))
    manifest=json.loads((ROOT/'results/sources/manifest.json').read_text())
    for rec in manifest:
        data=(ROOT/'results/sources'/rec['file']).read_bytes()
        assert len(data)==rec['bytes'] and hashlib.sha256(data).hexdigest()==rec['sha256']
    witnesses=json.loads((ROOT/'results/witness_verification.json').read_text())
    assert len(witnesses)==5 and all(x['status']=='PASS' for x in witnesses)
    assert next(x for x in witnesses if x.get('file')=='D4D8_c40_d10_witness.json')['all_elements_checked']==2**25
    graph=json.loads((ROOT/'results/graph_glue.json').read_text())
    assert len(graph)==8
    refined=json.loads((ROOT/'results/refined_verification.json').read_text())
    assert refined['status']=='PASS' and refined['cases']==14
    for c in [32,40]:
        records=json.loads((ROOT/'results'/f'refined_glue_c{c}.json').read_text())['records']
        ds={x['glue']['d'] for x in graph if x['n']==c}|{x['d'] for x in records}
        assert ds==set(range(6,17))
        assert all(x['phase_system']['section_quotient_dimension']==0 for x in records)
    code=json.loads((ROOT/'results/code_search.json').read_text())
    root=json.loads((ROOT/'results/root_phase_search.json').read_text())
    assert code['image_trials']==2414 and code['excluded']==1207
    assert root['systems']==1207 and root['excluded']==1095 and root['unresolved']==112
    resolved=json.loads((ROOT/'results/resolved_c32.json').read_text())
    assert resolved['excluded']==112 and resolved['unresolved']==0
    assert {r['record'] for r in resolved['records']}=={r['record'] for r in root['records'] if not r['excluded']}
    with (ROOT/'results/resolved_c32_index.csv').open() as stream:
        index=list(csv.DictReader(stream))
    assert len(index)==112 and all(r['status']=='excluded' for r in index)
    assert {int(r['original_record_zero_based']) for r in index}=={r['record'] for r in resolved['records']}
    assert (ROOT/'results/resolved_c32_table.tex').read_text().count('&excluded')==112
    continuation=json.loads((ROOT/'results/continuation_verification.json').read_text())
    assert continuation['status']=='PASS' and continuation['graphs']['graphs']==31
    assert continuation['c32']['images']==112 and continuation['codes48']['image_trials']==40
    assert continuation['c48_witness']['all_elements_certified']==2**30
    assert continuation['graph_permutations']['excluded']==10
    assert continuation['nonlattice48']['canonical_phase_variables']==465
    for name,digest in continuation['artifact_sha256'].items():
        assert hashlib.sha256((ROOT/'results'/name).read_bytes()).hexdigest()==digest, name
    nonlattice=json.loads((ROOT/'results/nonlattice48.json').read_text())
    # The original handoff remains immutable; current route status is below.
    assert sum(r['status']=='unresolved' for r in nonlattice['records'])==2
    followup_path=ROOT/'results/orbifold_followup.json'
    followup=json.loads(followup_path.read_text())
    followup_verification=json.loads((ROOT/'results/orbifold_followup_verification.json').read_text())
    assert followup_verification['status']=='PASS'
    assert followup_verification['artifact_sha256']==hashlib.sha256(followup_path.read_bytes()).hexdigest()
    assert followup['swap']['maximal_anomaly_free_rank']==16
    assert followup['mixed']['excluded_classes']==8 and followup['mixed']['unresolved_classes']==15
    assert followup['unresolved_route_families']==1
    assert followup_verification['d24_witness']['elements_certified']==32768
    round4_path=ROOT/'results/orbifold_round4.json'
    round4=json.loads(round4_path.read_text())
    round4_verification=json.loads((ROOT/'results/orbifold_round4_verification.json').read_text())
    assert round4_verification['status']=='PASS'
    assert round4_verification['artifact_sha256']==hashlib.sha256(round4_path.read_bytes()).hexdigest()
    assert round4['mixed']['excluded_total']==23 and round4['mixed']['unresolved_total']==0
    rows=round4['mixed']['records']
    assert len(rows)==15 and all(row['full_rank_lower']==30 for row in rows)
    assert all(r['status']=='excluded' and r['full_rank_exact']==30 for r in rows)
    assert round4_verification['mixed']['new_full_group_rank_exclusions']==15
    assert round4_verification['reverse_Leech_exclusions']['remaining_2B_bounds']==6
    assert round4_verification['canonical_extension']['quadratic_forms_compared_with_all_subspaces']==33866
    conway=json.loads((ROOT/'results/round4_conway/verification.json').read_text())
    assert conway['status']=='PASS' and conway['mixed_parameters']==2040404
    assert conway['pure_octad_subspaces']==183679
    for entry in conway['source_manifest']:
        raw=Path(entry['path']).read_bytes()
        assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']
    baby_path=ROOT/'results/baby_rank14.json'
    baby=json.loads(baby_path.read_text())
    assert baby['status']=='PASS' and baby['maximal_elementary_rank']==14
    assert hashlib.sha256(baby_path.read_bytes()).hexdigest()==round4['Baby_exclusions']['Baby_certificate_sha256']
    assert baby['mixed_compatible_parameters']==2403912 and baby['pure_octad_compatible_parameters']==303080
    assert baby['Moonshine_weight_two_trace_of_lift']==4372
    for path,digest in baby['source_sha256'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
    round4_sources=json.loads((ROOT/'results/sources/orbifold/round4_manifest.json').read_text())
    for rec in round4_sources:
        data=(ROOT/rec['file']).read_bytes()
        assert len(data)==rec['bytes'] and hashlib.sha256(data).hexdigest()==rec['sha256']
    orbifold_sources=json.loads((ROOT/'results/sources/orbifold/manifest.json').read_text())
    for rec in orbifold_sources:
        if 'file' not in rec:continue
        data=(ROOT/rec['file']).read_bytes()
        assert len(data)==rec['bytes'] and hashlib.sha256(data).hexdigest()==rec['sha256']
    extra_sources=json.loads((ROOT/'results/sources/continuation_manifest.json').read_text())
    for rec in extra_sources:
        data=(ROOT/'results/sources'/rec['file']).read_bytes()
        assert len(data)==rec['bytes'] and hashlib.sha256(data).hexdigest()==rec['sha256']
    neighbors=json.loads((ROOT/'results/neighbor_trials.json').read_text())
    assert neighbors['trials']==neighbors['excluded']==48 and neighbors['unresolved']==0
    z4=json.loads((ROOT/'results/z4_frames.json').read_text())
    assert z4['Z4_codes']==102 and z4['extremal_lattice_models']==22
    ternary=json.loads((ROOT/'results/ternary_frames.json').read_text())
    assert ternary['models']==66 and all(x['excluded'] for x in ternary['records'])
    tower=json.loads((ROOT/'results/bw_tower.json').read_text())
    assert [(x['c'],x['rank']) for x in tower]==[(32,20),(128,68),(512,260)]
    round5_verification=json.loads((ROOT/'results/round5_verification.json').read_text())
    assert round5_verification['status']=='PASS'
    for name,digest in round5_verification['artifact_sha256'].items():
        assert hashlib.sha256((ROOT/'results'/name).read_bytes()).hexdigest()==digest
    transport5=json.loads((ROOT/'results/transport_round5.json').read_text())
    neighbours5=json.loads((ROOT/'results/neighbours_round5.json').read_text())
    assert transport5['base_quotients_checked_by_two_algorithms']==1114128
    assert len(transport5['records'])==13
    for row in transport5['records']:
        c=row['c']
        assert row['minimum_retained_rank']==c//2+1 and row['maximum_retained_rank']==5*c//8
        assert row['all_nonzero_singular_residues']==2**(c-1)+2**(c//2-1)-1
        assert row['full_enhanced_group_bound'] is None
    for path,digest in transport5['source_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    for name,model in transport5['models'].items():
        assert hashlib.sha256((ROOT/'results'/model['source']).read_bytes()).hexdigest()==model['source_sha256']
        assert hashlib.sha256((ROOT/'results/round5_transport'/f'{name}.txt').read_bytes()).hexdigest()==model['census']['input_sha256']
        assert hashlib.sha256((ROOT/'scripts/transport_round5.cpp').read_bytes()).hexdigest()==model['census']['program_sha256']
    assert hashlib.sha256((ROOT/'scripts/neighbours_round5.py').read_bytes()).hexdigest()==neighbours5['producer_sha256']
    assert len(neighbours5['D_inner_classes'])==34
    assert sum(r['status']=='excluded' for r in neighbours5['D_inner_classes'])==12
    assert len(neighbours5['E8_all_involution_classes'])==141
    assert sum(r['status']=='excluded' for r in neighbours5['E8_all_involution_classes'])==21
    assert neighbours5['unresolved_route_families']==len(neighbours5['remaining_route_families'])==5
    assert [r['parent_rank_exact'] for r in neighbours5['quarter_families']]==[21,None,29,None]
    assert all(r['inverse_from_semispin_equality']['round_trip_excess']==0 for r in neighbours5['quarter_families'])
    classes6=json.loads((ROOT/'results/classes_round6.json').read_text())
    verification6=json.loads((ROOT/'results/classes_round6_verification.json').read_text())
    assert verification6['status']=='PASS'
    for name,digest in verification6['artifact_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    for name,digest in classes6['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    assert classes6['classes_total']==175
    assert classes6['classes_closed']==verification6['classes_closed']
    assert classes6['classes_exact']==classes6['classes_closed']
    assert classes6['classes_unresolved']==175-classes6['classes_closed']
    assert classes6['unresolved_route_families']==len(classes6['remaining_route_families'])==4
    semispin6=json.loads((ROOT/'results/semispin_round6.json').read_text())
    semispin6v=json.loads((ROOT/'results/semispin_round6_verification.json').read_text())
    assert semispin6v['status']=='PASS' and semispin6v['new_exact_classes']==22
    for name,digest in semispin6['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    assert semispin6v['artifact_sha256']==hashlib.sha256((ROOT/'results/semispin_round6.json').read_bytes()).hexdigest()
    e86=json.loads((ROOT/'results/round6_e8.json').read_text())
    e86v=json.loads((ROOT/'results/round6_e8_verification.json').read_text())
    assert e86v['status']=='PASS' and e86v['new_exact_classes']==len(e86['records'])
    assert e86['producer_sha256']==hashlib.sha256((ROOT/'scripts/round6_e8.py').read_bytes()).hexdigest()
    quantum6=json.loads((ROOT/'results/round6_e8_quantum.json').read_text())
    quantum6v=json.loads((ROOT/'results/round6_e8_quantum_verification.json').read_text())
    assert quantum6v['status']=='PASS' and quantum6v['new_exact_classes']==len(quantum6['records'])==52
    assert quantum6v['artifact_sha256']==hashlib.sha256((ROOT/'results/round6_e8_quantum.json').read_bytes()).hexdigest()
    for name,digest in quantum6v['dependency_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    inner6_count=0
    for name,count in [('round6_pure_b',18),('round6_e8_purea',3),('round6_e8_purea8',1),('round6_e8_d4',4),('round6_e8_mixed_higha',13)]:
        payload=json.loads((ROOT/f'results/{name}.json').read_text())
        check=json.loads((ROOT/f'results/{name}_verification.json').read_text())
        assert check['status']=='PASS' and check['new_exact_classes']==len(payload['records'])==count
        assert check['artifact_sha256']==hashlib.sha256((ROOT/f'results/{name}.json').read_bytes()).hexdigest()
        for source,digest in check.get('dependency_sha256',{}).items():
            assert hashlib.sha256((ROOT/source).read_bytes()).hexdigest()==digest
        inner6_count+=count
    assert classes6['newly_closed']==22+len(e86['records'])+len(quantum6['records'])+inner6_count
    assert all(r['parameters']['p']==0 for r in classes6['records'] if not r['closed'])
    quarter6=json.loads((ROOT/'results/quarter_round6.json').read_text())
    quarter6v=json.loads((ROOT/'results/quarter_round6_verification.json').read_text())
    assert quarter6v['status']=='PASS' and quarter6v['refined_exact_classes']==2
    assert [(r['c'],r['full_rank_exact']) for r in quarter6['records']]==[(48,26),(64,34)]
    assert quarter6v['artifact_sha256']==hashlib.sha256((ROOT/'results/quarter_round6.json').read_bytes()).hexdigest()
    for name,digest in quarter6v['dependency_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    bw6=json.loads((ROOT/'results/round6_bw40.json').read_text())
    bw6v=json.loads((ROOT/'results/round6_bw40_verification.json').read_text())
    assert bw6v['status']=='PASS'
    assert bw6v['results_sha256']==hashlib.sha256((ROOT/'results/round6_bw40.json').read_bytes()).hexdigest()
    assert bw6['all_nonzero_singular_residues']==549756338175
    assert sum(r['residues'] for r in bw6['root_branches'])==549756338175
    assert all(r['full_anomaly_free_rank'] is None for r in bw6['root_branches'])
    sylow6=json.loads((ROOT/'results/round6_bw_sylow.json').read_text())
    sylow6v=json.loads((ROOT/'results/round6_bw_sylow_verification.json').read_text())
    assert sylow6v['status']=='PASS' and sylow6v['contradiction_XOR']==[0,1]
    assert sylow6v['results_sha256']==hashlib.sha256((ROOT/'results/round6_bw_sylow.json').read_bytes()).hexdigest()
    for name,digest in sylow6['sources_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    compensation6=json.loads((ROOT/'results/compensation_round6.json').read_text())
    assert not compensation6['reverse_transport_diagnostic']['universal_full_compensation_proved']
    classes7=json.loads((ROOT/'results/classes_round7.json').read_text())
    check7=json.loads((ROOT/'results/classes_round7_verification.json').read_text())
    assert classes7['classes_closed']==classes7['classes_exact']==check7['classes_closed']==175
    assert check7['status']=='PASS' and check7['new_classes']==14
    assert check7['current_ledger_sha256']==hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest()
    assert check7['current_csv_sha256']==hashlib.sha256((ROOT/'results/classes_round7.csv').read_bytes()).hexdigest()
    for name,digest in check7['certificate_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    bw7=json.loads((ROOT/'results/round7_bw40.json').read_text())
    bw7check=json.loads((ROOT/'results/round7_bw40_verification.json').read_text())
    assert bw7check['status']=='PASS' and bw7check['BW40_branches_closed']==0
    assert bw7check['artifact_sha256']==hashlib.sha256((ROOT/'results/round7_bw40.json').read_bytes()).hexdigest()
    assert all(not r['closed'] and r['full_rank_exact'] is None for r in bw7['branches'])
    status=(ROOT/'final_message.md').read_text()
    assert status.splitlines()[0]==f'STATUS: NOT-KILLED best=32:20,40:25,48:30,56:35,64:40,88:55,128:80,512:320; unresolved=3; classes_closed={classes7["classes_closed"]}/175'
    assert len(status)<2500 and status.count('STATUS:')==1
    report=(ROOT/'K13_REPORT.tex').read_text()
    assert report.count('\\begin{document}')==report.count('\\end{document}')==1
    assert not any(x in report for x in ['investigation in progress','TODO','TBD'])
    depth=0
    for i,x in enumerate(report):
        if i and report[i-1]=='\\':continue
        if x=='{':depth+=1
        if x=='}':depth-=1
        assert depth>=0
    assert depth==0
    input_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'inputs').iterdir()) if p.is_file()}
    artifact_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in sorted((ROOT/'results').glob('*.json')) if p.name!='final_validation.json'}
    delivery_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in scripts+[ROOT/'K13_REPORT.tex',ROOT/'USAGE.txt',ROOT/'TODO.md',ROOT/'final_message.md']
                    +sorted(ROOT.glob('round6_*.tex'))+sorted(ROOT.glob('round7_*.tex'))
                    +[ROOT/'results/round6_bw40.tex',ROOT/'results/round6_bw_sylow.tex',ROOT/'results/classes_round6_table.tex',ROOT/'results/classes_round6.csv',
                      ROOT/'results/round7_closed_table.tex',ROOT/'results/classes_round7.csv']}
    out={'status':'PASS','environment':os.environ['CONDA_PREFIX'],'arithmetic_audit':arithmetic,
         'script_syntax_files':len(scripts),'source_files_verified':len(manifest)+len(extra_sources)+len(round4_sources)+sum('file' in r for r in orbifold_sources),
         'original_full_image_glue_cases':22,'code_images_excluded':2414,'code_images_unresolved':0,
         'c48_code_images_excluded':40,'graph_models':31,'round4_unresolved_orbifold_route_families':0,
         'unresolved_orbifold_route_families':3,
         'swap_maximal_anomaly_free_rank':16,'mixed_orbifold_classes':23,
         'mixed_orbifold_classes_excluded':23,'mixed_orbifold_classes_unresolved':0,
         'round4_new_exact_rank30_exclusions':15,'round4_all_class_rank30_lower_bounds':15,
         'conway_mixed_parameters_replayed_twice':2040404,
         'conway_pure_octad_subspaces_replayed_twice':183679,
         'Baby_mixed_pairs_replayed_twice':2403912,'Baby_octad_pairs_replayed_twice':303080,
         'canonical_quadratic_forms_verified':33866,
         'round5_base_quotients_checked_twice':1114128,
         'round5_all_residue_transport_censuses':13,
         'round5_semispin_classes':34,'round5_semispin_full_exclusions':12,
         'round5_E8_involution_classes':141,'round5_E8_full_exclusions':21,
         'round6_classes_closed':classes6['classes_closed'],'round6_classes_exact':classes6['classes_exact'],
         'round6_classes_unresolved':classes6['classes_unresolved'],'round6_new_exact_exclusions':classes6['newly_closed'],
         'round6_previously_closed_intervals_refined':classes6['previously_closed_intervals_refined'],
         'round6_semispin_exclusions':34,'round6_E8_exclusions':classes6['classes_closed']-34,
         'round6_BW40_residues_counted':549756338175,
         'round7_classes_closed':175,'round7_new_exact_exclusions':14,
         'round7_BW40_branches_closed':0,'round7_BW40_task_complete':False,
         'additional_neighbors_excluded':48,'final_message_characters':len(status),
         'input_sha256':input_hashes,'artifact_sha256':artifact_hashes,'delivery_sha256':delivery_hashes,
         'scope':'PASS validates the recorded constructions, checks and delivery; B905 remains unproved and unrefuted.'}
    (ROOT/'results/final_validation.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if not k.endswith('sha256')},indent=2))


if __name__=='__main__':main()
