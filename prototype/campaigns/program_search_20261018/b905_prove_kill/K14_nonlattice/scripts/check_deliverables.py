"""Check round-seven deliverables, retaining historical certificate scopes."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--visual-checked",action="store_true")
args = parser.parse_args()
status = (ROOT / "final_message.md").read_text()
assert status.startswith("STATUS: NOT-KILLED best=<32:20,40:25,48:30>\n")
assert len(status) < 2500
data = {name:json.loads((ROOT / "results" / (name+".json")).read_text()) for name in
        ("round2_symplectic","round2_c2","round2_d4_frontier","certificate_verification")}
assert all(x["status"] == "PASS" for x in data.values())
assert data["round2_symplectic"]["inner_rank"] == 29
assert data["round2_symplectic"]["full_anomaly_free_rank"] == 30
assert data["round2_c2"]["full_anomaly_free_rank"] == 25
assert data["round2_c2"]["elementary_outer_classes"] == 752
assert not data["round2_c2"]["unresolved_outer_rows"]
assert data["round2_d4_frontier"]["realized_unresolved"]["exact_anomaly_free_rank"] is None
r3names=("round3_glue","round3_inner_verification","round3_outer_bounds",
         "round3_rank20_verification","round3_witness_outer","round3_next_families")
r3={name:json.loads((ROOT/'results'/(name+'.json')).read_text()) for name in r3names}
assert all(x['status']=='PASS' for x in r3.values())
assert r3['round3_glue']['normalized_glue_count']==6
assert len(r3['round3_glue']['glue_isometry_orbits'])==1
assert r3['round3_inner_verification']['inner_anomaly_free_rank']==18
assert r3['round3_outer_bounds']['upper_bound']==20
assert r3['round3_outer_bounds']['elementary_sylow_classes']==808
assert r3['round3_rank20_verification']['nonidentity_involutions']==2**20-1
assert r3['round3_rank20_verification']['all_involution_types_zero']
assert r3['round3_rank20_verification']['full_orbifold_anomaly_free_rank']==20
assert r3['round3_witness_outer']['outer_image_rank']==3
assert r3['round3_witness_outer']['inner_intersection_rank']==17
r4names=('round4_frontier_verification','round4_continuation')
r4={name:json.loads((ROOT/'results'/(name+'.json')).read_text()) for name in r4names}
assert all(x['status']=='PASS' for x in r4.values())
frontier=r4['round4_frontier_verification'];continuation=r4['round4_continuation']
assert frontier['inner_anomaly_free_rank']==frontier['full_anomaly_free_rank']==20
assert frontier['outer_sylow_classes']==752 and frontier['nonreal_orbit_profiles']==35802
assert len(frontier['spin_zero_square_matrix_checks'])==9
assert frontier['paired_parity_code_bound']['upper_dimension']==14
assert frontier['witness_nonidentity_involutions']==2**20-1
assert continuation['all_E8_wreath_three_cycle_type_zero_classes']['all_seven_full_rank_bounds_proved']
assert sum(w['size'] for w in continuation['E8_mod_three_Weyl_orbits'])==6561
assert continuation['next_explicit_charge32_frontier']['exact_full_rank'] is None
r5names=('round5_compensated','round5_compensated_verification',
         'round5_e8_absorption','round5_inner_bound','round5_continuation')
r5={name:json.loads((ROOT/'results'/(name+'.json')).read_text()) for name in r5names}
assert all(x['status']=='PASS' for x in r5.values())
comp=r5['round5_compensated_verification']
bound=r5['round5_inner_bound']
spectator=r5['round5_e8_absorption']
assert comp['c32_toral_anomaly_free_rank']==17
assert comp['c40_toral_anomaly_free_rank']==21
assert comp['central_five_torus_anomaly_free_rank']==4
assert comp['outer_group']['elementary_two_rank']==4
assert comp['toral_witness_nonidentity_involutions']==2**17-1
assert comp['exact_inner_rank'] is None and comp['exact_full_rank'] is None
assert bound['c32']['inner_upper']==19 and bound['c40']['inner_upper']==24
assert bound['c32']['exact_full_rank'] is None and bound['no_inner_KILL']
assert spectator['model_count']==66 and spectator['largest_spectator_cost']==5
assert spectator['partial_graphs_checked']==512
assert spectator['consequences'][0]['full']==25
assert r5['round5_continuation']['target2']['all_nonlattice_Z3_orbifolds_of_E8_power_4_or_5_closed']
assert not r5['round5_continuation']['targets_1_to_4_fully_resolved']
r6names=('round6_cartan','round6_outer','round6_complement_outer',
         'round6_complement_enumeration','round6_nontoral_probe','round6_continuation',
         'round6_rank18','round6_verification')
r6={name:json.loads((ROOT/'results'/(name+'.json')).read_text()) for name in r6names}
assert all(x['status']=='PASS' for x in r6.values())
six=r6['round6_outer'];ten=r6['round6_complement_outer'];verification=r6['round6_verification']
assert six['all_elementary_subgroups']==1322 and six['full_conjugacy_classes']==40
assert six['full_rank_upper']==20 and six['no_KILL_in_this_compensated_pair']
assert six['c32_full_interval']==[18,20] and six['c40_full_interval']==[23,25]
assert not six['complete_lift_certificate'] and not six['complete_outer_anomaly_certificate']
assert six['exact_full_rank'] is None
assert ten['full_conjugacy_classes']==290 and ten['elementary_two_rank']==6
assert ten['c32']['full_lower']==18 and ten['c32']['full_upper']==24
assert ten['c40']['full_lower']==23 and ten['c40']['full_upper']==29
assert r6['round6_complement_enumeration']['all_elementary_subgroups']==50969
assert r6['round6_nontoral_probe']['best_rank_in_this_search']==16
assert r6['round6_continuation']['anomalous_inner_X_conjugacy_classes']==2
assert all(x['involution_counts']=={'inner_nonidentity':131071,'outer':131072}
           for x in r6['round6_rank18']['examples'])
assert verification['six_support_KILL_excluded'] and not verification['complementary_KILL_excluded']
assert not verification['exact_full_ranks_resolved']
assert not verification['two_independent_VOA_methods_verified']
r7names=('round7_quantum_bound','round7_verification','round7_c4_extensions',
         'round7_extensions_verification')
r7={name:json.loads((ROOT/'results'/(name+'.json')).read_text()) for name in r7names}
assert all(x['status']=='PASS' for x in r7.values())
latest=r7['round7_verification'];extensions=r7['round7_extensions_verification']
assert latest['S6_subgroups']==271 and latest['S6_classes']==11
assert latest['square_function_images_checked']==119
assert latest['previously_open_KILL_rows_closed']==20
assert latest['complementary_KILL_excluded']
assert latest['entire_compensated_inner_family_from_X_KILL_excluded']
assert latest['c32_full_interval']==[18,20] and latest['c40_full_interval']==[23,25]
assert not latest['exact_full_ranks_resolved']
assert not latest['two_independent_VOA_methods_verified']
assert extensions['C4']['exact_full_rank']==30
assert extensions['C4']['arbitrary_conformal_extensions_closed']
assert extensions['C2']['exact_inner_rank']==25
assert extensions['C2']['full_pointwise_kernel_classified']
assert extensions['C2']['exact_full_rank']==25
assert extensions['C2']['full_frame_kernel_constraint_rank']==75
texfiles = [ROOT / "K14_REPORT.tex"]+[ROOT/'results'/name for name in
    ('round2_c2_proof.tex','round3_proof.tex','round3_continuation.tex',
     'round4_frontier.tex','round4_continuation.tex','round5_e8_absorption.tex',
     'round5_compensated.tex','round5_continuation.tex','round6_progress.tex',
     'round7_quantum_bound.tex','round7_c4_extensions.tex','round7_c2_reduction.tex')]
pdf = ROOT / "results" / "qa" / "K14_REPORT.pdf"
assert pdf.stat().st_mtime >= max(x.stat().st_mtime for x in texfiles)
log = (ROOT / "results" / "qa" / "K14_REPORT.log").read_text()
assert not re.search(r"Overfull|Undefined control sequence|LaTeX Error|undefined references|Citation .*undefined",log)
info = subprocess.run(["pdfinfo",str(pdf)],check=True,capture_output=True,text=True,timeout=15).stdout
pages = int(re.search(r"Pages:\s+(\d+)",info).group(1))
render=json.loads((ROOT/'results/qa/round7_render.json').read_text())
assert render['status']=='PASS' and render['pages']==pages
assert render['renderer_peak_rss_bytes']<3*1024**3
resources = {p.stem:json.loads(p.read_text()) for p in (ROOT / "results" / "resources").glob("round[234567]_*.json")
             if not p.stem.endswith('_processes')}
assert len(resources) >= 12
assert all(x["peak_rss_bytes"] < 3*1024**3 for x in resources.values())
compiler=json.loads((ROOT/'results/resources/report_compiler.json').read_text())
assert compiler['compiler_peak_rss_bytes']<3*1024**3
gap_processes=json.loads((ROOT/'results/resources/round6_gap_processes.json').read_text())
assert all(p['peak_rss_bytes']<3*1024**3 for p in gap_processes['processes'])
current32=dict(inner_lower=17,inner_upper=19,full_lower=18,full_upper=20,exact_inner_rank=None,exact_full_rank=None)
current40=dict(inner_lower=22,inner_upper=24,full_lower=23,full_upper=25,exact_inner_rank=None,exact_full_rank=None)
checks = dict(status="NOT-KILLED",round=7,best_nonlattice_attained={"32":20,"40":25,"48":30},
    whole_nonlattice_class_resolved=False,target_1_complete=False,
    targets_2_to_4_complete=False,
    exact_new_families={"E6^8 inversion":{"c":48,"inner":29,"full":30},
                        "D5^8 inversion":{"c":40,"inner":25,"full":25},
                        "A7^4 A1^4 inversion":{"c":32,"inner":18,"full":20},
                        "A3^8 E8 inversion":{"c":32,"inner":20,"full":20},
                        "A3^8 E8 inversion tensor E8":{"c":40,"inner":25,"full":25},
                        "all conformal C4,1^8 extensions":{"c":48,"full":30},
                        "all conformal C2,1^16 extensions":{"c":40,"inner":25,"full":25}},
    priority_complete=True,
    priority_KILL_excluded=True,priority_exact_rank_resolved=False,
    priority_witness_inner_intersection=17,priority_witness_outer_rank=1,
    involutions_verified=2**18-1,
    involution_verification_scope='131071 toral elements by arithmetic, 131072 outer elements by transport and conjugacy; not two independent VOA methods',
    smallest_charge_realized_frontier=current32,
    compensated_companion=current40,
    complementary_weight_ten=current32,complementary_companion=current40,
    compensated_inner_family_complete=True,
    compensated_inner_family_scope='Schellekens No.5 anomalous inner supports with E8 class 2A; up to two passive E8 spectators',
    arbitrary_conformal_C4_extensions_complete=True,
    arbitrary_conformal_C2_inner_rank=25,
    arbitrary_conformal_C2_full_group_complete=True,
    compensated_outer_group=comp['outer_group'],
    universal_E8_spectator_theorem=True,
    spectator_consequences=spectator['consequences'],
    round3_glue_classification=r3['round3_glue']['full_root_D4_plus_abelian_family'],
    round3_Z3_families=r3['round3_next_families']['order_three_family'],
    round4_Z3_families=continuation['order_three_family']+continuation['additional_charge40_order_three_families'],
    round4_D8_structural_reduction=continuation['D8_structural_reduction'],
    round5_continuation=r5['round5_continuation'],
    round6_verification=verification,
    round7_verification=latest,round7_extension_verification=extensions,
    certificate_sha256={name:hashlib.sha256((ROOT/'results'/(name+'.json')).read_bytes()).hexdigest() for name in r3names+r4names+r5names+r6names+r7names+('round4_outer_probe',)},
    report_sources_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in texfiles},
    report_pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),report_pages=pages,
    report_build="Tectonic 0.17.0; no overfull boxes or unresolved references",
    layout_visually_checked=args.visual_checked,final_message_characters=len(status),
    finite_certificate_checks=data["certificate_verification"],
    round2_outer_classes=752,round3_outer_classes=808,round4_outer_classes=752,
    round4_nonreal_orbit_profiles=35802,python_resource_checks=resources,
    compiler_resource_check=compiler,
    renderer_resource_check=render,
    round6_gap_processes=gap_processes,
    gap_workspace_limit_bytes=2*1024**3,
    kill_proposed=False,two_method_kill_certificate_claimed=False)
(ROOT / "results" / "deliverable_checks.json").write_text(json.dumps(checks,indent=2)+"\n")
print(json.dumps({"status":"PASS","report_pages":pages,
                  "layout_visually_checked":args.visual_checked,
                  "final_message_characters":len(status)},indent=2))
