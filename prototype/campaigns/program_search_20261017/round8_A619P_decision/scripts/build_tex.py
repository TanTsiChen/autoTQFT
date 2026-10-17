"""Attempt a bounded local TeX build; do not install packages or claim success on timeout."""
from pathlib import Path
import json
import os
import shutil
import signal
import subprocess

ROOT = Path(__file__).resolve().parents[1]
assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
OUT = ROOT / 'results' / 'build'
OUT.mkdir(parents=True, exist_ok=True)
compiler = shutil.which('pdflatex')
result = {'compiler': compiler, 'pdf_built': False, 'passes': []}
if compiler:
    command = [compiler, '--disable-installer', '-interaction=nonstopmode',
               '-halt-on-error', '-output-directory=' + str(OUT),
               str(ROOT / 'A619P_DECISION.tex')]
    result['command'] = command
    for n in (1, 2):
        process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        try:
            stdout, _ = process.communicate(timeout=20)
            status = {'pass': n, 'exit_code': process.returncode}
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, _ = process.communicate()
            status = {'pass': n, 'timeout_seconds': 20}
        (OUT / f'pass_{n}.txt').write_bytes(stdout)
        result['passes'].append(status)
        if status.get('exit_code') != 0:
            break
    result['pdf_built'] = bool(len(result['passes']) == 2 and
        result['passes'][-1].get('exit_code') == 0 and
        (OUT / 'A619P_DECISION.pdf').is_file())
(ROOT / 'results' / 'tex_build.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
