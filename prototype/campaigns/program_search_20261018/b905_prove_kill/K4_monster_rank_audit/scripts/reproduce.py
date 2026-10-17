"""Regenerate the mathematical audit using only independent K4 code/data."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    root=Path(__file__).resolve().parent.parent
    os.chdir(root)
    assert 'instrMCPdev' in sys.executable, 'Activate the instrMCPdev conda environment first'
    out=root/'results'
    out.mkdir(exist_ok=True)
    steps=[
      ['zsh','scripts/gap.sh','-q','scripts/export_mathieu.g'],
      [sys.executable,'scripts/build_leech.py'],
      [sys.executable,'scripts/prepare_search.py'],
      ['clang++','-std=c++17','-O3','-Wall','-Wextra','scripts/evaluate.cpp','-o','scripts/evaluate'],
      ['scripts/evaluate'],
      [sys.executable,'scripts/audit_signs.py'],
      ['clang++','-std=c++17','-O3','-Wall','-Wextra','scripts/pure_signs.cpp','-o','scripts/pure_signs'],
      ['scripts/pure_signs'],
      [sys.executable,'scripts/aggregate.py'],
      [sys.executable,'scripts/atlas_model.py'],
      [sys.executable,'scripts/lower_bound.py'],
      [sys.executable,'scripts/verify.py'],
    ]
    started=time.time()
    for i,cmd in enumerate(steps,1):
        print(f'{i}/{len(steps)}: '+ ' '.join(cmd),flush=True)
        with (out/f'reproduce_{i:02d}.log').open('w') as log:
            subprocess.run(cmd,check=True,stdout=log,stderr=subprocess.STDOUT)
        if i==1:
            # GAP can return exit code zero after entering a break loop.
            text=(out/'reproduce_01.log').read_text()
            assert 'Error,' not in text
            d=json.loads((out/'mathieu.json').read_text())
            assert len(d['elementary_classes'])==752
    mixed=json.loads((out/'mixed_scan.json').read_text())
    pure=json.loads((out/'pure_sign_scan.json').read_text())
    lower=json.loads((out/'lower_bound.json').read_text())
    assert mixed['parameters']==2040404 and mixed['maximum']==15
    assert pure['maximum']==15 and lower['order']==32768
    result=dict(status='PASS',python=sys.executable,seconds=time.time()-started,
                independent_upper_bound=15,independent_lower_bound=15,
                gap_runtime_only='../K1/gap',mmgroup_used=False,K1_scripts_used=False)
    (out/'reproduction.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':main()
