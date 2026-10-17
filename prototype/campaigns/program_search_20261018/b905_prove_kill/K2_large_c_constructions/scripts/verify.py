"""Reproduce exact results and check artifacts; does not machine-prove VOA theorems.

Run in instrMCPdev. --artifacts-only checks existing results after document edits.
The default regenerates the complete finite arithmetic, including 2^27 points.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import time

from exact import basis

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command,logname,timeout=180):
    start=time.monotonic()
    path=ROOT/"results"/"verification"/logname
    with path.open("w") as stream:
        result=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout)
    assert result.returncode==0,path.read_text()[-4000:]
    return dict(command=command,exit_code=result.returncode,elapsed_seconds=round(time.monotonic()-start,3),
                log=str(path.relative_to(ROOT)),log_sha256=digest(path))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts-only",action="store_true")
    args=parser.parse_args()
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    (ROOT/"results"/"verification").mkdir(exist_ok=True)
    before={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"inputs").rglob("*")) if p.is_file()}
    runs=[]
    if not args.artifacts_only:
        for name in ("barnes_wall.py","mixed_anomaly.py","bw_witness.py","routes.py","modular_constraints.py","e6_invariant.py"):
            runs.append(run([sys.executable,str(ROOT/"scripts"/name)],name+".txt"))
        runs.append(run(["clang","-O3","-Wall","-Wextra","scripts/e6_polar.c","-o","results/e6_polar"],"c_compile.txt"))
        runs.append(run(["results/e6_polar","results/e6_cubic_values.bin","results/e6_polar_slices.bin","results/e6_polar_counts.json"],"e6_exhaustive.txt"))
    previous=ROOT/"results"/"verification.json"
    if args.artifacts_only and previous.exists():
        runs=json.loads(previous.read_text()).get("script_runs",[])

    witnesses=json.loads((ROOT/"results"/"bw_witness.json").read_text())
    assert [(x["c"],x["group_rank"]) for x in witnesses]==[(32,18),(128,66)]
    assert all(x["types_in_four_projection_cosets"]==[0,0,0,0] for x in witnesses)
    mixed=json.loads((ROOT/"results"/"mixed_anomaly.json").read_text())
    for c,bound in ((32,19),(128,67)):
        row=next(x for x in mixed["cases"] if x["c"]==c)
        assert max([p["total_rank_upper_with_negation"] for p in row["profiles"]]
                   +[row["other_maximal_singular_orbit"]["total_rank_upper_with_negation"]])==bound
    invariant=json.loads((ROOT/"results"/"e6_invariant.json").read_text())
    counts=json.loads((ROOT/"results"/"e6_polar_counts.json").read_text())
    assert invariant["invariant_dimension_degrees_1_to_3"]==1
    assert invariant["degree_histogram"]=={"1":8,"2":186,"3":1514}
    assert counts["vectors_exhaustively_checked"]==2**27
    assert counts["zero_cubic_vectors_by_polar_rank"]=={"0":1,"10":139503,">=18":69193488}
    assert sum(counts["zero_cubic_vectors_by_polar_rank"].values())==invariant["exhaustive_cubic_value_counts"]["0"]
    assert 139504<2**18
    truth=(ROOT/"results"/"e6_cubic_values.bin").read_bytes()
    assert len(truth)==2**24
    monomials=invariant["polynomial_monomials"]
    slices=invariant["triple_polar_slices"]
    def f(v):
        return sum((v&m)==m for m in monomials)%2
    rng=random.Random(905)
    for _ in range(200):
        x,y,z=[rng.randrange(2**27) for _ in range(3)]
        assert f(x)==((truth[x//8]>>(x%8))&1)
        third=f(x^y^z)^f(x^y)^f(x^z)^f(y^z)^f(x)^f(y)^f(z)
        matrix=[0]*27
        for i in range(27):
            if x>>i&1:
                matrix=[a^b for a,b in zip(matrix,slices[i])]
        value=0
        for i in range(27):
            if y>>i&1:
                value^=(matrix[i]&z).bit_count()%2
        assert value==third
        rank=len(basis(matrix))
        assert rank%2==0
        if f(x)==0:
            assert rank in (0,10) or rank>=18
    modular=json.loads((ROOT/"results"/"modular_constraints.json").read_text())
    assert all(row["rational_exact_feasible"] for row in modular["probes"])
    assert next(row for row in modular["probes"] if row["c"]==16 and row["n"]==16)["all_order_aggregate_integrality"]

    tex=(ROOT/"K2_REPORT.tex").read_text()
    citations={entry for group in re.findall(r"\\cite\{([^}]+)\}",tex) for entry in group.split(",")}
    bibliography=set(re.findall(r"\\bibitem\{([^}]+)\}",tex))
    assert citations<=bibliography,citations-bibliography
    assert tex.count("\\begin{")==tex.count("\\end{")
    assert "NOT-KILLED" in tex
    message=(ROOT/"final_message.md").read_text()
    assert len(message)<3000 and "NOT-KILLED" in message
    assert "not proved" in message.lower()
    build_path=ROOT/"results"/"latex_build.json"
    build=None
    if build_path.exists():
        build=json.loads(build_path.read_text())
        assert build["exit_code"]==0, "Report typesetting has not passed"
        assert build["tex_sha256"]==digest(ROOT/"K2_REPORT.tex")
        assert build["pdf_sha256"]==digest(ROOT/"results"/"K2_REPORT.pdf")
        log=(ROOT/"results"/"K2_REPORT.log").read_text()
        assert "undefined references" not in log.lower()
        assert "Overfull" not in log
    after={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"inputs").rglob("*")) if p.is_file()}
    assert before==after
    (ROOT/"results"/"input_hashes.json").write_text(json.dumps(after,indent=2)+"\n")
    latest={}
    for line in (ROOT/"results"/"literature"/"requests.jsonl").read_text().splitlines():
        rec=json.loads(line)
        if "file" in rec and "sha256" in rec:
            latest[rec["file"]]=rec["sha256"]
    for name,sha in latest.items():
        assert digest(ROOT/name)==sha,name
    artifacts=[ROOT/"K2_REPORT.tex",ROOT/"final_message.md",ROOT/"TODO.md"]
    artifacts+=sorted((ROOT/"scripts").glob("*.py"))+sorted((ROOT/"scripts").glob("*.c"))
    artifacts+=[ROOT/"results"/name for name in ("barnes_wall.json","mixed_anomaly.json","bw_witness.json","modular_constraints.json","routes.json","e6_invariant.json","e6_polar_counts.json","e6_cubic_values.bin","e6_polar_slices.bin")]
    if build:
        artifacts.append(ROOT/"results"/"K2_REPORT.pdf")
    result=dict(status="PASS: exact arithmetic, exhaustive finite check, and artifact integrity; not formal verification of external mathematical theorems",
                timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                conda_environment=os.environ["CONDA_DEFAULT_ENV"],python=sys.version,script_runs=runs,
                final_message_characters=len(message),input_files_unchanged_during_verification=len(after),
                literature_files_hash_checked=len(latest),mathematical_verdict="NOT-KILLED",
                cubic_sample_cross_checks=200,cubic_exhaustive_points=2**27,
                claimed_group_witnesses=[dict(c=x["c"],rank=x["group_rank"],involutions=x["involutions_covered"]) for x in witnesses],
                limitations=["No classification of the full charge-32 or charge-128 automorphism groups' anomaly-free elementary subgroups",
                             "No proof that the global slope 5/8 is optimal",
                             "The modular n<=c theorem requires positivity of the fixed-point VOA modules",
                             "The all-length D_c^+ code case uses the triply-even bound stated in the question"],
                artifacts=[dict(path=str(p.relative_to(ROOT)),sha256=digest(p)) for p in artifacts])
    (ROOT/"results"/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({key:value for key,value in result.items() if key not in ("artifacts","script_runs")},indent=2))


if __name__=="__main__":
    main()
