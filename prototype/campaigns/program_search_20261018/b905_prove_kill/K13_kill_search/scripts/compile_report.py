"""Optional offline Tectonic build; caches and outputs remain inside K13."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess

ROOT=Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    parser=argparse.ArgumentParser()
    parser.add_argument('--engine',default='/private/tmp/b905-tectonic-arm/tectonic')
    parser.add_argument('--bundle',default=str(ROOT.parent/'K2/tools/tex-bundle'))
    args=parser.parse_args()
    engine,bundle=Path(args.engine),Path(args.bundle)
    assert engine.is_file() and (bundle/'SHA256SUM').is_file()
    output=ROOT/'results'
    cache=output/'tectonic-cache'
    cache.mkdir(exist_ok=True)
    env=os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache),TECTONIC_INTERNAL_TEST_ROOT=str(cache),
               SOURCE_DATE_EPOCH='1792368000')
    command=[str(engine),'-X','compile','--bundle',str(bundle),'--outdir',str(output),
             '--keep-logs','--keep-intermediates','K13_REPORT.tex']
    with (output/'latex_build.txt').open('w') as stream:
        try:
            result=subprocess.run(command,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=50)
            code=result.returncode
        except subprocess.TimeoutExpired:
            code=124
    pdf=output/'K13_REPORT.pdf'
    inputs=sorted(ROOT.glob('*.tex'))+sorted(output.glob('*table.tex'))+sorted(output.glob('round6_*.tex'))
    manifest=dict(command=command,exit_code=code,pdf_exists=pdf.exists(),
                  engine_sha256=hashlib.sha256(engine.read_bytes()).hexdigest(),
                  input_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs})
    if pdf.exists():manifest['pdf_sha256']=hashlib.sha256(pdf.read_bytes()).hexdigest()
    (output/'latex_build.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k!='input_sha256'},indent=2))
    if code:print((output/'latex_build.txt').read_text()[-6000:])
    raise SystemExit(code)


if __name__=='__main__':main()
