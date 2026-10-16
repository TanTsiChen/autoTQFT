"""One-command clean replay. Run after activating <local-python-env>."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
if os.environ.get('CONDA_DEFAULT_ENV') != '<local-python-env>':
    raise SystemExit('Activate the required conda environment <local-python-env> first.')
for script in ['run_groups.py','mechanisms.py','high_power.py','audit.py']:
    print('\nRunning '+script,flush=True)
    subprocess.run([sys.executable,str(root/'scripts'/script)],cwd=root,check=True)
