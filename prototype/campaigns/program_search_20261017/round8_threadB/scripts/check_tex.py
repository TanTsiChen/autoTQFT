"""Attempt PDF compilation with a bounded timeout, preserving any failure log."""
import json
import os
import signal
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
out=ROOT/"results"/"tex"
out.mkdir(exist_ok=True)
records=[]
for attempt in (1,2):
    log=out/f"compile_{attempt}.txt"
    command=["pdflatex","--disable-installer","-interaction=nonstopmode","-halt-on-error",
             "-output-directory="+str(out),str(ROOT/"FLAGSHIP.tex")]
    with log.open('w') as handle:
        p=subprocess.Popen(command,cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            code=p.wait(timeout=30)
            result={"attempt":attempt,"exit_code":code,"log":str(log.relative_to(ROOT))}
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL);p.wait()
            result={"attempt":attempt,"status":"timeout after 30 seconds","log":str(log.relative_to(ROOT))}
    records.append(result)
    if result.get('exit_code')!=0:break
status={"attempts":records,"pdf_exists":(out/'FLAGSHIP.pdf').exists(),
        "compiled":len(records)==2 and all(x.get('exit_code')==0 for x in records)}
(ROOT/'results'/'tex_validation.json').write_text(json.dumps(status,indent=2)+'\n')
print(json.dumps(status))
