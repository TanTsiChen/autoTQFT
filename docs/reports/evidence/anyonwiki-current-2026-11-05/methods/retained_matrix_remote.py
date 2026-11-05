"""Bind finished rewrites before using the existing complete matrix verifier."""
from pathlib import Path
import os,shutil,subprocess,sys
run=Path(__file__).resolve().parents[1];scalar=run/'scalar'
(scalar/'sources').mkdir(parents=True,exist_ok=False)
for name in ('prepare_finished_fields.py','bind_field_inputs.jl'):
 shutil.copyfile(run/'sources'/name,scalar/'sources'/name)
(run/'logs').mkdir(exist_ok=True)
with (run/'logs/field-binding.log').open('x') as log:
 subprocess.run([sys.executable,str(scalar/'sources/prepare_finished_fields.py')],env=os.environ,stdout=log,stderr=subprocess.STDOUT,check=True)
subprocess.run([sys.executable,str(run/'sources/matrix_fields_remote.py')],env=dict(os.environ,ANYONWIKI_COMPILED_RUN=str(scalar)),check=True)
