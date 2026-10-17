"""Reproduce all K7 results, preserving the read-only input boundary."""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def input_hashes():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((ROOT/"inputs").rglob("*")) if p.is_file()}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev", "Activate instrMCPdev."
    before = input_hashes()
    scripts = ["glue_models.py","lattice_models.py","exclusion_certificates.py",
               "a5_exclusion.py","d10_exclusion.py","a7_partial.py","a7_exclusion.py",
               "verify_a7_orbifold.py","verify_independent.py"]
    for name in scripts:
        subprocess.run([sys.executable,str(ROOT/"scripts"/name)],cwd=ROOT,check=True)
    assert before == input_hashes(), "Read-only input contents changed."
    names = ["A5_4D4_exclusion.json","A7_2D5_2_exclusion.json","A9_2D6_exclusion.json",
             "A11D7E6_exclusion.json","D10E7_2_exclusion.json"]
    verdicts = []
    for name in names:
        d = json.loads((ROOT/"results"/name).read_text())
        verdicts.append(dict(lattice=d["lattice"],verdict=d["verdict"],
                             full_rank_upper_bound=d.get("full_rank_bound",d.get("full_rank_upper_bound")),
                             result_file="results/"+name))
    assert sum(v["verdict"] == "EXCLUDED" for v in verdicts) == 5
    assert len((ROOT/"final_message.md").read_text()) < 2500
    out = dict(KILL=False, all_five_cases_excluded=True, new_full_exclusions=5,
               new_full_exclusions_this_continuation=1,
               lattices=verdicts, unresolved_images={},
               scope="Five complete full-group exclusions. The last A7 images close by central orbifold transport to D10E7^2.",
               external_context="The other 66 holomorphic c=24 exclusions are supplied by the user, not reverified in K7.")
    (ROOT/"results/verdicts.json").write_text(json.dumps(out,indent=2)+"\n")
    files = sorted((ROOT/"scripts").glob("*.py"))+sorted((ROOT/"scripts").glob("*.g"))
    files += [ROOT/"K7_REPORT.tex",ROOT/"final_message.md",ROOT/"TODO.md"]
    result_files = sorted((ROOT/"results").glob("*.json"))
    result_files = [p for p in result_files if p.name != "reproduction.json"]
    manifest = dict(all_checks_passed=True, environment=os.environ["CONDA_DEFAULT_ENV"],
                    python_version=sys.version, scripts_run=scripts, inputs_unchanged=True,
                    input_sha256=before,
                    artifact_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                    result_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in result_files})
    (ROOT/"results/reproduction.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
