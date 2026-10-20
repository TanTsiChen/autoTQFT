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
    status8=json.loads((ROOT/'results/round8_status.json').read_text())
    check8=json.loads((ROOT/'results/round8_d9_verification.json').read_text())
    assert check8['status']=='PASS_RESTRICTED_RESULTS_ONLY' and not check8['full_branch_closed']
    assert status8['classes_closed']==175 and status8['bw40_branches_closed']==0
    assert status8['base']['full_rank_exact'] is None
    assert all(not row['closed'] and row['full_rank_exact'] is None for row in status8['branches'])
    assert [row['branch'] for row in status8['branches']]==['D9','D8','E7A2','E7A1']
    assert all(row['round8_status']=='not_started' for row in status8['branches'][1:])
    assert check8['mixed_anomaly_exclusions']['contradictions']==49
    assert check8['rank25_witness']['elements_directly_enumerated']==2**25
    for name,digest in check8['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest, name
    assert status8['preserved_round7_ledger_sha256']==hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest()
    status9=json.loads((ROOT/'results/round9_status.json').read_text())
    check9=json.loads((ROOT/'results/round9_d9_verification.json').read_text())
    assert check9['status']=='PASS_REDUCTIONS_ONLY_NOT_A_D9_MAXIMUM' and not check9['full_branch_closed']
    assert status9['classes_closed']==175 and status9['bw40_branches_closed']==0
    assert not status9['task_complete'] and status9['D9_quotient_classes_with_exact_maximum']==0
    assert status9['base']['full_rank_exact'] is None
    assert all(not row['closed'] and row['full_rank_exact'] is None for row in status9['branches'])
    assert [row['branch'] for row in status9['branches']]==['D9','D8','E7A2','E7A1']
    assert all(row['round9_status']=='not_started' for row in status9['branches'][1:])
    assert check9['quotient_classes_verified']==59 and check9['containing_lattice_images_verified']==516
    assert check9['inconsistent_full_image_lifts']==398 and check9['consistent_full_image_lifts']==118
    assert check9['full_image_rank26_exclusions_by_toral_bound']==105
    assert check9['remaining_full_images_requiring_anomaly_analysis']==13
    assert not check9['proper_subimage_maxima_determined']
    assert check9['cubic_example_involutions_verified']==7
    assert check9['maximum_resident_set_bytes']<4*1024**3
    for name,digest in check9['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    assert status9['verification_sha256']==hashlib.sha256((ROOT/'results/round9_d9_verification.json').read_bytes()).hexdigest()
    assert status9['preserved_round7_ledger_sha256']==hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest()
    with (ROOT/'results/round9_d9_classes.csv').open() as stream:
        class_index9=list(csv.DictReader(stream))
    assert len(class_index9)==59 and all(row['class_closed']=='False' and not row['exact_class_maximum'] for row in class_index9)
    assert sum(int(row['containing_images']) for row in class_index9)==516
    assert sum(int(row['no_full_elementary_lift']) for row in class_index9)==398
    assert sum(int(row['full_images_rank_at_most25']) for row in class_index9)==105
    assert sum(int(row['full_images_anomaly_unresolved']) for row in class_index9)==13
    status10=json.loads((ROOT/'results/round10_status.json').read_text())
    check10=json.loads((ROOT/'results/round10_d9_verification.json').read_text())
    assert check10['status']=='PASS_FULL_IMAGES_AND_RANK23_SIGN_IMAGES_ONLY'
    assert not check10['full_branch_closed'] and not check10['proper_subimage_enumeration_complete']
    assert check10['full_image_anomaly_exclusions_verified']==13
    assert check10['containing_images_excluded_at_rank26']==516 and check10['remaining_full_image_anomaly_problems']==0
    assert check10['affine_sign_subspaces_with_kernel_bounds']==2825
    assert check10['rank23_sign_hyperplanes_excluded']==2**24-1 and check10['rank23_sign_orbits_verified']==79
    assert check10['remaining_rank26_image_kernel_pairs']==[[b,26-b] for b in range(7,23)]
    assert check10['maximum_recorded_process_resident_set_bytes']<4*1024**3
    for name,digest in check10['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
        record=json.loads((ROOT/name).read_text())
        for child,digest_child in record.get('source_sha256',{}).items():
            assert hashlib.sha256((ROOT/child).read_bytes()).hexdigest()==digest_child,child
    assert status10['verification_sha256']==hashlib.sha256((ROOT/'results/round10_d9_verification.json').read_bytes()).hexdigest()
    assert status10['classes_closed']==175 and status10['bw40_branches_closed']==0 and not status10['task_complete']
    assert status10['preserved_round7_ledger_sha256']==hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest()
    assert status10['D9_remaining_full_images']==0 and not status10['D9_proper_subimages_complete']
    assert status10['base']['full_rank_exact'] is None
    assert all(not row['closed'] and row['full_rank_exact'] is None for row in status10['branches'])
    assert all(row['round10_status']=='not_started' for row in status10['branches'][1:])
    with (ROOT/'results/round10_d9_classes.csv').open() as stream:
        class_index10=list(csv.DictReader(stream))
    assert len(class_index10)==59 and all(row['class_closed']=='False' and not row['exact_class_maximum'] for row in class_index10)
    assert sum(int(row['full_images_excluded_by_cubic_anomaly']) for row in class_index10)==13
    assert sum(int(row['full_images_anomaly_unresolved']) for row in class_index10)==0
    assert sum(int(row['no_full_elementary_lift']) for row in class_index10)==398
    assert sum(int(row['full_images_rank_at_most25']) for row in class_index10)==105
    status11=json.loads((ROOT/'results/round11_status.json').read_text())
    check11=json.loads((ROOT/'results/round11_d9_verification.json').read_text())
    assert check11['status']=='PASS_VERIFIED_HIGH_RANK_PROPER_IMAGE_REDUCTIONS_ONLY'
    assert not check11['full_branch_closed'] and not check11['proper_subimage_enumeration_complete']
    assert check11['all_image_ranks_at_least_22_excluded_at_action_rank26']
    assert check11['all_non_sign_image_ranks_at_least_20_excluded_at_action_rank26']
    assert check11['polynomial_rank14_subspaces_excluded']==715795115
    assert check11['parent48_subimage_rank_range_excluded']==[18,23]
    assert check11['parent58_rank20_hyperplanes_excluded']==check11['parent1_rank20_hyperplanes_excluded']==2**21-1
    assert check11['remaining_rank26_image_kernel_pairs']==[[b,26-b] for b in range(7,22)]
    assert check11['remaining_pure_sign_image_ranks']==list(range(7,22))
    assert check11['remaining_non_sign_image_ranks']==list(range(7,20))
    assert check11['maximum_recorded_process_resident_set_bytes']<4*1024**3
    for name,digest in check11['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
        child=json.loads((ROOT/name).read_text())
        for path,child_digest in child.get('source_sha256',{}).items():
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==child_digest,path
    assert status11['verification_sha256']==hashlib.sha256((ROOT/'results/round11_d9_verification.json').read_bytes()).hexdigest()
    assert status11['preserved_round7_ledger_sha256']==hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest()
    assert status11['classes_closed']==175 and status11['bw40_branches_closed']==0 and not status11['task_complete']
    assert not status11['D9_proper_subimages_complete'] and status11['base']['full_rank_exact'] is None
    assert all(not row['closed'] and row['full_rank_exact'] is None for row in status11['branches'])
    assert all(row['round11_status']=='not_started' for row in status11['branches'][1:])
    with (ROOT/'results/round11_d9_rank_kernel.csv').open() as stream:
        rank_kernel11=list(csv.DictReader(stream))
    assert len(rank_kernel11)==19
    assert [int(row['image_rank']) for row in rank_kernel11 if row['pure_sign_images']=='OPEN']==list(range(7,22))
    assert [int(row['image_rank']) for row in rank_kernel11 if row['non_sign_images']=='OPEN']==list(range(7,20))
    status12=json.loads((ROOT/'results/round12_status.json').read_text())
    check12=json.loads((ROOT/'results/round12_d9_verification.json').read_text())
    assert check12['status']=='PASS_ALL_SIGN_AND_NON_SIGN_RANK_AT_LEAST_19_EXCLUSIONS'
    assert not check12['full_branch_closed'] and not check12['proper_subimage_enumeration_complete']
    assert check12['all_image_ranks_at_least_22_excluded_at_action_rank26']
    assert check12['all_image_ranks_at_least_19_excluded_at_action_rank26']
    assert check12['all_sign_images_excluded_at_action_rank26']
    assert check12['exact_permutation_classes_excluded_at_rank26']==[0,12]
    assert check12['all_non_sign_image_ranks_at_least_19_excluded_at_action_rank26']
    assert check12['parent1_rank_range_excluded']==[17,21]
    assert check12['parent2_rank_range_excluded']==[17,19]
    assert check12['parent58_rank_range_excluded']==[19,21]
    assert check12['parent37_rank_range_excluded']==[19,20] and check12['parent48_rank_range_excluded']==[18,23]
    assert check12['remaining_rank26_image_kernel_pairs']==[[b,26-b] for b in range(7,19)]
    assert check12['remaining_pure_sign_image_ranks']==[]
    assert check12['remaining_non_sign_image_ranks']==list(range(7,19))
    assert check12['binary_phase_orbits_verified']==50
    assert check12['binary_phase_polynomials_verified']==2975
    assert check12['binary_inverse_gram_evaluations']==4112637
    assert check12['binary_rup_additions_verified']==1201453
    assert check12['general_eighth_phase_polynomials_verified']==81
    assert check12['general_eighth_phase_inverse_gram_evaluations']==32967
    assert check12['general_eighth_phase_rup_additions_verified']==123689
    assert check12['maximum_recorded_process_resident_set_bytes']<4*1024**3
    # Follow the complete certificate dependency graph, including all phase replays.
    pending=list(check12['source_sha256'].items()); checked12={}
    while pending:
        name,digest=pending.pop()
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
        if name in checked12:
            assert checked12[name]==digest,name
            continue
        checked12[name]=digest
        if name.endswith('.json'):
            child=json.loads((ROOT/name).read_text())
            if isinstance(child,dict):pending.extend(child.get('source_sha256',{}).items())
    parent1=json.loads((ROOT/'results/round12_d9_rank19_verification.json').read_text())
    parent37=json.loads((ROOT/'results/round12_d9_parent37_verification.json').read_text())
    parent58=json.loads((ROOT/'results/round12_d9_parent58_verification.json').read_text())
    general12=json.loads((ROOT/'results/round12_d9_general_phase_verification.json').read_text())
    assert parent1['parent1_rank19_excluded'] and parent1['codimension_two_images_covered']==733006703275
    assert parent1['first_tensors_verified']==2**23-1 and parent1['candidate_images']==45847
    assert parent1['candidate_orbits']==66 and parent1['kernel_bound_orbits']==26 and parent1['phase_orbits_verified']==40
    assert parent37['parent37_rank19_excluded'] and parent37['hyperplanes_covered']==2**20-1
    assert parent37['candidate_images']==318 and parent37['candidate_orbits']==12
    assert parent37['excluded_by_toral_form']==120 and parent37['excluded_by_phase']==198
    assert parent58['core_rank11_subspaces_covered']==11180715
    assert parent58['ordered_pair_representatives']==2744 and parent58['plane_representatives']==560
    assert parent58['core_lift_exclusions']==557 and parent58['remaining_core_images']==532
    assert parent58['root_graph_representatives']==165 and parent58['root_graph_lift_exclusions']==162
    assert parent58['last_general_phase_excluded'] and set(parent58['parent_inclusions'])=={'54','55'}
    assert parent58['verified_conjugate_destinations']==[[54,40,19],[109,37,20],[164,54,20]]
    assert general12['status']=='PASS_GENERAL_EIGHTH_PHASE_FULL_KERNEL_EXCLUSION'
    assert general12['extension_index']==164 and general12['complete_phase_module_log2_order']==248
    assert general12['homogeneous_generators']==168 and general12['effective_parameters']==28
    assert general12['toral_translation_parameter_rank']==100 and general12['action_rank_upper']==25
    sign12=json.loads((ROOT/'results/round12_d9_sign_transfer_verification.json').read_text())
    frame12=json.loads((ROOT/'results/round12_d9_frame_kernel_verification.json').read_text())
    assert sign12['status']=='PASS_ALL_SIGN_IMAGES_EXCLUDED_AT_ACTION_RANK26'
    assert sign12['all_sign_images_excluded_at_action_rank26']
    assert sign12['sign_image_rank_range_excluded']==[0,24]
    assert sign12['common_lattice_gram_determinant']==4096
    assert sign12['transverse_unimodular_extensions_verified'] and sign12['target_full_anomaly_free_rank']==25
    assert sign12['bad_polynomials_verified']==683 and sign12['direct_nonzero_fourier_sums_verified']==65535
    assert len(sign12['rank_balancing_restriction'])==7
    assert all(row['enlarged_rank_at_least']==26 for row in sign12['rank_balancing_restriction'])
    assert frame12['status']=='PASS_FRAME_KERNEL_BOUNDS_ALL_59_CLASSES'
    assert frame12['exact_projection_classes_excluded_at_rank26']==[0,12]
    assert frame12['permutation_classes_verified']==len(frame12['records'])==59
    assert frame12['invariant_support_classes_verified']==59
    for ci,threshold in check12['direct_frame_enlargement_exact_quotient_thresholds'].items():
        assert frame12['records'][int(ci)]['image_rank_threshold_excluded_by_direct_frame_enlargement']==threshold
    assert {i:check12['direct_frame_enlargement_exact_quotient_thresholds'][str(i)] for i in (1,2,6,7)}=={1:17,2:17,6:18,7:17}
    support1=json.loads((ROOT/'results/round12_d9_parent1_support_verification.json').read_text())
    assert support1['uniform_bad_polynomial_count_upper']==63
    assert support1['covered_high_point_bases_and_extensions']==10177888
    assert frame12['kernel_formula']==check12['frame_kernel_bound']=='k <= 25 + q - d + e - b'
    assert (frame12['records'][12]['permutation_rank'],frame12['records'][12]['moving_frame_dimension'],
            frame12['records'][12]['moving_fixed_frame_dimension'])==(2,3,1)
    constraints_path=ROOT/'results/round12_d9_remaining_kernel_constraints.csv'
    assert hashlib.sha256(constraints_path.read_bytes()).hexdigest()==check12['remaining_kernel_constraints_csv_sha256']
    with constraints_path.open() as stream: constraints12=list(csv.DictReader(stream))
    assert len(constraints12)==check12['remaining_kernel_constraint_cover_rows']
    expected_constraints={(int(b),ci,si) for b,rows in check12['remaining_non_sign_containing_image_cover'].items() for ci,si in rows}
    assert len(expected_constraints)==len(constraints12)
    assert {(int(r['image_rank']),int(r['exact_permutation_class']),int(r['containing_section'])) for r in constraints12}==expected_constraints
    for row in constraints12:
        b=int(row['image_rank']); ci=int(row['exact_permutation_class']); rec=frame12['records'][ci]
        assert ci not in (0,12) and row['status']=='OPEN_COVER_ROW'
        assert int(row['required_kernel_rank'])==26-b
        q=rec['permutation_rank']; d=rec['moving_frame_dimension']
        assert int(row['permutation_rank'])==q and int(row['moving_frame_dimension'])==d
        assert int(row['kernel_moving_intersection_min'])==min(rec['possible_kernel_moving_intersection_ranks'])
        assert int(row['kernel_moving_intersection_max'])==max(rec['possible_kernel_moving_intersection_ranks'])
        assert int(row['kernel_bound_constant'])==25+q-d-b
        assert int(row['pure_sign_polynomial_rank_min'])==max(0,b-q-8)
        assert int(row['pure_sign_polynomial_rank_max'])==min(rec['invariant_polynomial_dimension'],b-q)
        trigger=rec['polynomial_rank_threshold_for_direct_frame_enlargement']
        assert row['polynomial_rank_trigger']==('' if trigger is None else str(trigger))
        assert row['frame_intersection_min_if_trigger']==('' if trigger is None else str(max(0,7-q)))
        assert int(row['frame_intersection_max'])==min(rec['fixed_frame_dimension'],26-b)
    phases12=[json.loads(p.read_text()) for family in ('rank19','parent37')
              for p in sorted((ROOT/'results').glob(f'round12_d9_{family}_verification_*.json'))]
    assert len(phases12)==50 and all(r['status'].startswith('PASS') for r in phases12)
    assert sum(r['polynomials_verified'] for r in phases12)==check12['binary_phase_polynomials_verified']
    assert sum(r['inverse_gram_evaluations'] for r in phases12)==check12['binary_inverse_gram_evaluations']
    assert sum(r['proof']['rup_additions_verified'] for r in phases12)==check12['binary_rup_additions_verified']
    assert status12['verification_sha256']==hashlib.sha256((ROOT/'results/round12_d9_verification.json').read_bytes()).hexdigest()
    assert status12['preserved_round7_ledger_sha256']==hashlib.sha256((ROOT/'results/classes_round7.json').read_bytes()).hexdigest()
    assert status12['classes_closed']==175 and status12['bw40_branches_closed']==0 and not status12['task_complete']
    assert not status12['D9_proper_subimages_complete'] and status12['D9_verified_lower_bound']==25
    assert status12['all_D9_sign_images_excluded_at_rank26'] and status12['exact_permutation_classes_excluded_at_rank26']==[0,12]
    for key in ('remaining_rank26_image_kernel_pairs','remaining_pure_sign_image_ranks','remaining_non_sign_image_ranks'):
        assert status12[key]==check12[key]
    assert status12['base']['full_rank_exact'] is None and status12['base']['round12_status']=='not_started'
    assert all(not row['closed'] and row['full_rank_exact'] is None for row in status12['branches'])
    assert all(row['round12_status']=='not_started' for row in status12['branches'][1:])
    with (ROOT/'results/round12_d9_rank_kernel.csv').open() as stream:
        rank_kernel12=list(csv.DictReader(stream))
    assert len(rank_kernel12)==19
    for actual,expected in zip(rank_kernel12,check12['rank_kernel_table']):
        assert actual=={key:str(value) for key,value in expected.items()}
        assert int(actual['image_rank'])+int(actual['required_toral_kernel_rank'])==26
        assert int(actual['remaining_non_sign_containing_representatives'])==len(check12['remaining_non_sign_containing_image_cover'][actual['image_rank']])
    assert not any(row['pure_sign_images']=='OPEN' for row in rank_kernel12)
    assert [int(row['image_rank']) for row in rank_kernel12 if row['non_sign_images']=='OPEN']==list(range(7,19))
    assert (ROOT/'results/round12_d9_rank_kernel_table.tex').read_text().count('open')==12
    status=(ROOT/'final_message.md').read_text()
    assert status.splitlines()[0]==status12['status_line']==status11['status_line']==status10['status_line']==status9['status_line']==f'STATUS: NOT-KILLED; classes_closed={classes7["classes_closed"]}/175; bw40_branches_closed=0/4'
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
                    +sorted(ROOT.glob('round6_*.tex'))+sorted(ROOT.glob('round7_*.tex'))+sorted(ROOT.glob('round8_*.tex'))+sorted(ROOT.glob('round9_*.tex'))+sorted(ROOT.glob('round10_*.tex'))+sorted(ROOT.glob('round11_*.tex'))+sorted(ROOT.glob('round12_*.tex'))
                    +sorted((ROOT/'scripts').glob('round10_*.cpp'))+sorted((ROOT/'scripts').glob('round11_*.cpp'))+sorted((ROOT/'scripts').glob('round12_*.cpp'))+[ROOT/'scripts/check_rup.cpp',ROOT/'scripts/check_round12_tensors.cpp']
                    +[ROOT/'results/round6_bw40.tex',ROOT/'results/round6_bw_sylow.tex',ROOT/'results/classes_round6_table.tex',ROOT/'results/classes_round6.csv',
                      ROOT/'results/round7_closed_table.tex',ROOT/'results/classes_round7.csv',
                      ROOT/'results/round9_d9_classes_table.tex',ROOT/'results/round9_d9_classes.csv',
                      ROOT/'results/round10_d9_full_images_table.tex',ROOT/'results/round10_d9_full_images.csv',ROOT/'results/round10_d9_classes.csv',
                      ROOT/'results/round11_d9_rank_kernel.csv',ROOT/'results/round11_d9_rank_kernel_table.tex',
                      ROOT/'results/round12_d9_rank_kernel.csv',ROOT/'results/round12_d9_rank_kernel_table.tex',
                      ROOT/'results/round12_d9_remaining_kernel_constraints.csv']}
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
         'round8_BW40_branches_closed':0,'round8_BW40_task_complete':False,
         'round8_D9_restricted_sign_cosets':524288,'round8_D9_restricted_images_excluded':49,
         'round8_D9_witness_involutions_directly_checked':2**25-1,
         'round9_BW40_branches_closed':0,'round9_BW40_task_complete':False,
         'round9_D9_signed_section_classes':59,'round9_D9_containing_lattice_images':516,
         'round9_D9_full_image_lift_contradictions':398,'round9_D9_full_image_toral_bounds':105,
         'round9_D9_full_images_still_requiring_anomalies':13,'round9_D9_proper_subimages_complete':False,
         'round10_BW40_branches_closed':0,'round10_BW40_task_complete':False,
         'round10_D9_full_image_anomaly_exclusions':13,'round10_D9_full_images_still_requiring_anomalies':0,
         'round10_D9_affine_sign_subspaces':2825,'round10_D9_rank23_sign_images_excluded':2**24-1,
         'round10_D9_remaining_image_ranks':[7,22],'round10_D9_proper_subimages_complete':False,
         'round11_BW40_branches_closed':0,'round11_BW40_task_complete':False,
         'round11_D9_polynomial_rank14_subspaces_excluded':715795115,
         'round11_D9_remaining_sign_image_ranks':[7,21],
         'round11_D9_remaining_non_sign_image_ranks':[7,19],
         'round11_D9_proper_subimages_complete':False,
         'round12_BW40_branches_closed':0,'round12_BW40_task_complete':False,
         'round12_D9_parent1_rank19_images_excluded':733006703275,
         'round12_D9_parent1_image_rank_range_excluded':[17,21],
         'round12_D9_parent2_image_rank_range_excluded':[17,19],
         'round12_D9_parent1_high_Fourier_cover_tests':10177888,
         'round12_D9_parent37_rank19_images_excluded':2**20-1,
         'round12_D9_parent58_rank11_core_images_covered':11180715,
         'round12_D9_phase_orbits_verified':50,
         'round12_D9_anomaly_polynomials_verified':3056,
         'round12_D9_inverse_gram_evaluations':4145604,
         'round12_D9_rup_additions_verified':1325142,
         'round12_D9_all_sign_images_excluded':True,
         'round12_D9_exact_quotient_classes_excluded':[0,12],
         'round12_D9_frame_kernel_classes_verified':59,
         'round12_D9_invariant_support_classes_verified':59,
         'round12_D9_remaining_kernel_constraint_cover_rows':len(constraints12),
         'round12_D9_remaining_sign_image_ranks':[],
         'round12_D9_remaining_non_sign_image_ranks':[7,18],
         'round12_D9_proper_subimages_complete':False,
         'round12_certificate_dependencies_hash_checked':len(checked12),
         'additional_neighbors_excluded':48,'final_message_characters':len(status),
         'input_sha256':input_hashes,'artifact_sha256':artifact_hashes,'delivery_sha256':delivery_hashes,
         'scope':'PASS validates the recorded constructions, checks and delivery; B905 remains unproved and unrefuted.'}
    (ROOT/'results/final_validation.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if not k.endswith('sha256')},indent=2))


if __name__=='__main__':main()
