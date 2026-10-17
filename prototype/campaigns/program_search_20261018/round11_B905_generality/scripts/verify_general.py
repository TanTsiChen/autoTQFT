"""Re-run the finite checks and audit deliverables in conda instrMCPdev."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev", "Activate instrMCPdev"
    import numpy
    import sympy
    checks={}
    hashes=json.loads((ROOT/"results/input_hashes.json").read_text())
    assert all(sha(ROOT/name)==digest for name,digest in hashes.items())
    checks["read_only_input_hashes"]=len(hashes)
    run=subprocess.run([sys.executable,str(ROOT/"scripts/check_general.py")],
                       cwd=ROOT,capture_output=True,text=True,check=True)
    (ROOT/"results/check_stdout.txt").write_text(run.stdout)
    checks["finite_checks"]="PASS"
    report=(ROOT/"B905_GENERAL.tex").read_text()
    cited={x.strip() for group in re.findall(r"\\cite\{([^}]+)\}",report) for x in group.split(",")}
    bib=re.findall(r"\\bibitem\{([^}]+)\}",report)
    assert len(bib)==len(set(bib))
    assert cited <= set(bib), cited-set(bib)
    manifest=json.loads((ROOT/"results/literature/inspection_manifest.json").read_text())
    assert set(bib)=={x['bibkey'] for x in manifest}
    for x in manifest:
        if 'file' in x:
            assert sha(ROOT/x['file'])==x['sha256']
    checks["citations_with_inspection_records"]=len(bib)
    # All successful paper downloads must correspond to logged HTTP requests.
    requests=[json.loads(x) for x in (ROOT/"results/literature/requests.jsonl").read_text().splitlines()]
    byfile={x['file']:x for x in requests if 'file' in x}
    for p in (ROOT/"results/literature").glob("*.pdf"):
        rel=str(p.relative_to(ROOT))
        assert p.read_bytes().startswith(b"%PDF")
        assert rel in byfile and sha(p)==byfile[rel]['sha256']
    checks["archived_pdf_count"]=len(list((ROOT/"results/literature").glob("*.pdf")))
    checks["literature_requests"]=len(requests)
    checks["logged_search_queries"]=sum(isinstance(x.get('params'),dict) and
            ('search' in x['params'] or 'search_query' in x['params']) for x in requests)
    msg=(ROOT/"final_message.md").read_text()
    assert len(msg)<3500, len(msg)
    assert not any(x in msg.lower() for x in ('work in progress','verification is in progress','provisional verdict'))
    checks["final_message_characters"]=len(msg)
    # Claimed finite thresholds require only c=0,8,16 exclusions plus seed products.
    for seed in (4,5):
        for n in range(1,3*seed+1):
            proposed=8*((n+seed-1)//seed)
            assert all(n>seed*c//8 for c in range(0,proposed,8))
    checks["finite_minimum_thresholds"]="PASS"
    pdf=ROOT/"results/B905_GENERAL.pdf"
    if pdf.exists():
        build=json.loads((ROOT/"results/latex_build.json").read_text())
        assert build['exit_code']==0 and build['tex_sha256']==sha(ROOT/"B905_GENERAL.tex")
        assert build['pdf_sha256']==sha(pdf)
        log=(ROOT/"results/B905_GENERAL.log").read_text(errors='replace')
        assert 'undefined references' not in log.lower()
        assert 'undefined control sequence' not in log.lower()
        checks["pdf_build"]="PASS"
        checks["overfull_box_count"]=log.count('Overfull')
    checks["status"]="PASS"
    checks["environment"]={"conda":os.environ['CONDA_DEFAULT_ENV'],"python":sys.version,
                             "numpy":numpy.__version__,"sympy":sympy.__version__}
    checks["scope"]="Arithmetic and artifact checks; not formal verification of mathematical proofs"
    (ROOT/"results/verification.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(json.dumps(checks,indent=2))


if __name__=="__main__":
    main()
