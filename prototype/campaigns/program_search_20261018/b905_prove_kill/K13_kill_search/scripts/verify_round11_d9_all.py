"""Replay all new round-11 arithmetic and rebuild its precise scope ledger."""
from pathlib import Path
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    commands=[['verify_round11_d9_rank22.py'],['verify_round11_d9_filtration.py'],
              ['verify_round11_d9_class58.py']]
    commands += [['verify_round11_d9_phase.py','--index',str(i)] for i in range(11)]
    commands += [['verify_round11_d9_rank20.py'],['round11_d9_catalog.py']]
    for command in commands:
        print('RUN',*command,flush=True)
        subprocess.run([sys.executable,str(ROOT/'scripts'/command[0]),*command[1:]],cwd=ROOT,check=True)


if __name__=='__main__':main()
