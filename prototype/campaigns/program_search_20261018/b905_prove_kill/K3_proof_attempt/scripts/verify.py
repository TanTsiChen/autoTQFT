"""Recheck stored mathematical certificates. This is not a formal proof checker."""
from fractions import Fraction as Q
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy
import scipy
import sympy

from bootstrap import parameterized_constraints, evaluate
from full_sector import c16_witness, positive_basis_identities

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    probes=json.loads((ROOT/"results/bootstrap.json").read_text())["records"]
    assert len(probes)==15
    for rec in probes:
        k,n=rec["c"]//8,rec["n"]
        coefficients=[Q(x) for x in rec["analytic_basis_coefficients"]]
        coeff,blocks,rows,labels,sizes=parameterized_constraints(k,n)
        assert coefficients[0]==1
        assert sum(coefficients[j]*2**(6*(k-j)) for j in range(k+1))==Q(2**(8*k),2**n)
        series=evaluate(blocks,coefficients[1:-1])
        assert all(z>=0 for block in series for z in block)
        assert sum(sizes)==4**n
        assert series[0][0]==1 and series[1][0]==series[2][0]==0
        assert rec["lp_success"]
    saved=json.loads((ROOT/"results/full_sector.json").read_text())
    assert saved["witness"]==c16_witness()
    assert saved["positive_basis_checks"]==positive_basis_identities()
    code=json.loads((ROOT/"results/structural_checks.json").read_text())
    assert code["RM_1_4"]["weight_enumerator"]=={"0":1,"8":30,"16":1}
    for path,sha in json.loads((ROOT/"results/input_hashes.json").read_text()).items():
        assert digest(ROOT/path)==sha,path
    for item in json.loads((ROOT/"results/literature/inspections.json").read_text()):
        assert digest(ROOT/item["path"])==item["sha256"]
    final=(ROOT/"final_message.md").read_text()
    assert len(final)<3000
    text=(ROOT/"K3_REPORT.tex").read_text()
    assert text.count("\\begin{document}")==text.count("\\end{document}")==1
    assert text.count("\\begin{proof}")==text.count("\\end{proof}")
    import re
    labels=set(re.findall(r"\\label\{([^}]+)\}",text))
    references=set(re.findall(r"\\(?:eqref|ref)\{([^}]+)\}",text))
    assert references<=labels,references-labels
    out=dict(status="PASS",environment=os.environ["CONDA_DEFAULT_ENV"],python=sys.executable,
             versions=dict(numpy=numpy.__version__,scipy=scipy.__version__,sympy=sympy.__version__),
             exact_lp_certificates_checked=len(probes),full_sector_labels_checked=saved["witness"]["labels_checked"],
             final_message_characters=len(final),input_files_checked=len(json.loads((ROOT/"results/input_hashes.json").read_text())),
             report_sha256=digest(ROOT/"K3_REPORT.tex"),
             limitations=["No proof of B905 or VOA existence","No unrestricted integer-bootstrap exclusion","Finite q-series tests supplement, not replace, the written all-order proofs"])
    (ROOT/"results/verification.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
