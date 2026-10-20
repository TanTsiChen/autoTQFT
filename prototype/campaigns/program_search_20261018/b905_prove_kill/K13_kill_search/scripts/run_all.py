"""Reproduce the recorded finite search, or only independent verification."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--verify-only',action='store_true');args=parser.parse_args()
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev', 'Activate instrMCPdev first'
    commands=[] if args.verify_only else [
        ['fetch_sources.py'],['witnesses.py'],['graph_glue.py'],
        ['search_codes.py','--samples','1','--codes40','17'],['root_phases.py'],
        ['neighbor_trials.py'],['z4_frames.py'],['ternary_frames.py'],
        ['refined_glue.py','--c','32','--max-d','16'],
        ['refined_glue.py','--c','40','--max-d','16'],['routes.py'],['bw_tower.py'],
        ['resolve_continuation.py'],['extremal48.py'],['graph_continuation.py'],
        ['codes48.py'],['graph_permutations.py'],['nonlattice48.py'],['orbifold_followup.py'],
        ['replay_conway_round4.py'],['replay_baby_round4.py'],['orbifold_round4.py'],
        ['transport_round5.py'],['neighbours_round5.py'],['semispin_round6.py'],
        ['round6_e8.py'],['round6_e8_quantum.py'],['round6_pure_b.py'],['round6_e8_purea.py'],
        ['round6_e8_purea8.py'],['round6_e8_d4.py'],['round6_e8_mixed_higha.py'],['quarter_round6.py'],
        ['compensation_round6.py'],['round6_bw40.py'],['round6_bw_sylow.py'],['classes_round6.py']]
    if args.verify_only:
        commands += [['replay_conway_round4.py'],['replay_baby_round4.py'],['transport_round5.py']]
    commands += [['verify_witnesses.py'],['verify_refined.py'],['verify_orbifold_followup.py'],
                 ['verify_continuation.py'],['verify_orbifold_round4.py'],['verify_round5.py'],
                 ['verify_semispin_round6.py'],['verify_round6_e8.py'],['verify_round6_e8_quantum.py'],
                 ['verify_round6_pure_b.py'],['verify_round6_e8_purea.py'],
                 ['verify_round6_e8_purea8.py'],['verify_round6_e8_d4.py'],
                 ['verify_round6_e8_mixed_higha.py'],
                 ['verify_quarter_round6.py'],['verify_round6_bw40.py'],['verify_round6_bw_sylow.py'],
                 ['verify_classes_round6.py'],['verify_classes_round7.py'],
                 ['round7_bw40.py'],['verify_round7_bw40.py'],['verify_round8_d9.py'],
                 ['verify_round9_d9.py'],['round9_d9_catalog.py'],
                 ['verify_round10_d9_all.py'],['verify_round11_d9_all.py'],
                 ['verify_round12_d9_all.py'],['validate.py']]
    for name,*arguments in commands:
        print('Running',name,*arguments,flush=True)
        subprocess.run([sys.executable,str(ROOT/'scripts'/name),*arguments],cwd=ROOT,check=True)


if __name__=='__main__':main()
