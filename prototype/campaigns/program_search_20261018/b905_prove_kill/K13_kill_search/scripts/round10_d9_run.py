"""Resolve the thirteen images sequentially, with a certificate before each next image."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    parser=argparse.ArgumentParser()
    parser.add_argument('--recompute',action='store_true',help='Rebuild each certificate even if a verified copy exists')
    args=parser.parse_args()
    source = json.loads((ROOT/'results/round9_d9_full_images.json').read_text())
    indices = [r['class_index'] for r in source['records']
               if r.get('anomaly_free_rank_upper_from_toral_form',0)>25]
    completed = []
    for index in indices:
        verification = ROOT/'results'/f'round10_d9_verification_{index}_0.json'
        if args.recompute or not verification.exists():
            for script,kind in [('round10_d9_mixed.py','mixed'),('round10_d9_full_anomaly.py','anomaly'),
                                ('round10_d9_sat.py','sat'),('verify_round10_d9.py','verification')]:
                log = ROOT/'results'/f'round10_d9_{kind}_{index}_0.log'
                print(index,'START',script,flush=True)
                with log.open('w') as stream:
                    subprocess.run([sys.executable,str(ROOT/'scripts'/script),'--class-index',str(index)],
                                   check=True,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        result = json.loads(verification.read_text())
        assert result['status'] == 'PASS_NO_ANOMALY_FREE_FULL_IMAGE_LIFT'
        for name,digest in result['source_sha256'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
        completed.append(index)
        todo_path = ROOT/'TODO.md'
        todo = todo_path.read_text()
        marker = f'Round 10: exclude every anomaly-free lift surjecting onto full image `(class {index}, section 0)`'
        if marker not in todo:
            todo += f'\n- [x] {marker}; independent arithmetic and RUP certificate verified.\n'
            todo_path.write_text(todo)
        progress = dict(status='PASS_ALL_13_FULL_IMAGES_EXCLUDED' if completed==indices else 'IN_PROGRESS',
                        completed_full_images=completed,total_full_images=len(indices),
                        full_branch_closed=False,proper_subimages_excluded=False,
                        status_line='STATUS: NOT-KILLED; classes_closed=175/175; bw40_branches_closed=0/4')
        (ROOT/'results/round10_d9_progress.json').write_text(json.dumps(progress,indent=2)+'\n')
        print(index,'CERTIFICATE VERIFIED',len(completed),'/',len(indices),flush=True)


if __name__ == '__main__':
    main()
