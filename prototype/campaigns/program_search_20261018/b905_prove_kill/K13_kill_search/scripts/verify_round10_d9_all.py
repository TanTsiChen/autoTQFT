"""Sequential independent replay of all round-10 certificates."""
from pathlib import Path
import json
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    subprocess.run(['c++','-O2','-std=c++17',str(ROOT/'scripts/check_rup.cpp'),'-o',str(ROOT/'results/round10_check_rup')],check=True)
    full=json.loads((ROOT/'results/round9_d9_full_images.json').read_text())
    for rec in full['records']:
        if rec.get('anomaly_free_rank_upper_from_toral_form',0)>25:
            subprocess.run([sys.executable,str(ROOT/'scripts/verify_round10_d9.py'),'--class-index',str(rec['class_index'])],check=True,cwd=ROOT)
    for script in ['verify_round10_d9_kernel_bounds.py','verify_round10_d9_hyperplanes.py','round10_d9_catalog.py']:
        subprocess.run([sys.executable,str(ROOT/'scripts'/script)],check=True,cwd=ROOT)


if __name__=='__main__':main()
