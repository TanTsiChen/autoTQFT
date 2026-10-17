"""Reproduce the finite checks and verify deliverable integrity, not theorems.

Run with `python scripts/verify_validity.py` in conda instrMCPdev.
This intentionally does not turn any unresolved mathematical claim into PASS.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    logs = ROOT/'results/verification'
    logs.mkdir(exist_ok=True)
    runs = []
    for filename in ('check_rank_arguments.py', 'check_schellekens.py'):
        script = ROOT/'scripts'/filename
        result = subprocess.run([sys.executable, str(script)], cwd=ROOT,
                                text=True, capture_output=True, timeout=60)
        log = logs/(script.stem+'.txt')
        log.write_text(result.stdout+result.stderr)
        runs.append(dict(script=str(script.relative_to(ROOT)),
                         exit_code=result.returncode, sha256=digest(script),
                         log=str(log.relative_to(ROOT))))
        assert result.returncode == 0, result.stderr

    data = json.loads((ROOT/'results/schellekens_bounds.json').read_text())
    assert len(data['rows']) == 46
    assert len(data['excluded_numbers']) == 23
    assert len(data['unresolved_numbers']) == 23
    assert set(data['excluded_numbers']).isdisjoint(data['unresolved_numbers'])
    ranks = json.loads((ROOT/'results/rank_checks.json').read_text())
    assert ranks['monster_rank'] == dict(
        lower=15, upper=22, exact=None,
        source='GLS Table 5.6.1 pp.303,308; MS Lemma 6.11')

    tex = (ROOT/'B905_VALIDITY.tex').read_text()
    citations = {item for group in re.findall(r'\\cite\{([^}]+)\}', tex)
                 for item in group.split(',')}
    bibliography = set(re.findall(r'\\bibitem\{([^}]+)\}', tex))
    assert citations <= bibliography, citations-bibliography
    message = (ROOT/'final_message.md').read_text()
    assert len(message) < 3000
    assert 'unresolved' in message.lower() and 'SURVIVES (OPEN)' in message

    build = json.loads((ROOT/'results/latex_build.json').read_text())
    assert build['exit_code'] == 0
    assert build['tex_sha256'] == digest(ROOT/'B905_VALIDITY.tex')
    assert build['pdf_sha256'] == digest(ROOT/'results/B905_VALIDITY.pdf')
    log = (ROOT/'results/B905_VALIDITY.log').read_text()
    assert 'undefined references' not in log.lower()
    assert 'Overfull' not in log

    # Compare only supplied files that are present, against the previous
    # round's existing manifest. Missing optional files are recorded, not read
    # as a claim that they were provided in this round.
    previous = json.loads((ROOT/'inputs/results/verification.json').read_text())
    input_checks, unavailable_inputs, differing_inputs = [], [], []
    for record in previous['artifacts']:
        path = ROOT/'inputs'/record['path']
        if path.exists():
            current = digest(path)
            if current != record['sha256']:
                # The supplied final message is a short final reply, whereas
                # the old manifest describes a 2,195-character artifact. This
                # discrepancy must be preserved, never fixed by editing inputs.
                assert record['path'] == 'final_message.md', str(path)
                differing_inputs.append(dict(path=str(path.relative_to(ROOT)),
                    prior_manifest_sha256=record['sha256'], supplied_sha256=current,
                    note='Supplied content differs from the older manifest; this audit only reads it.'))
            else:
                input_checks.append(str(path.relative_to(ROOT)))
        else:
            unavailable_inputs.append(record['path'])
    for record in previous['script_runs']:
        path = ROOT/'inputs'/record['script']
        if path.exists():
            assert digest(path) == record['sha256'], str(path)
            input_checks.append(str(path.relative_to(ROOT)))

    # Retained source bytes must match the latest logged successful write.
    latest = {}
    for line in (ROOT/'results/literature/requests.jsonl').read_text().splitlines():
        record = json.loads(line)
        if record.get('file') and record.get('sha256'):
            latest[record['file']] = record
    for path, record in latest.items():
        assert digest(ROOT/path) == record['sha256'], path

    names = ['B905_VALIDITY.tex', 'final_message.md',
             'results/B905_VALIDITY.pdf', 'results/rank_checks.json',
             'results/schellekens_bounds.json', 'results/schellekens_table.tex',
             'results/literature/inspection_manifest.json']
    report = dict(
        status='PASS: reproducibility and artifact checks only',
        utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        conda_environment=os.environ['CONDA_DEFAULT_ENV'], python=sys.version,
        script_runs=runs, bibliography_entries=len(bibliography),
        final_message_characters=len(message), nonlattice_rows=46,
        additional_rank16_exclusions=23,
        supplied_files_matching_prior_manifest=input_checks,
        supplied_files_differing_from_prior_manifest=differing_inputs,
        optional_prior_artifacts_not_present=unavailable_inputs,
        logged_source_files_hash_checked=len(latest),
        artifacts=[dict(path=name,sha256=digest(ROOT/name)) for name in names],
        mathematical_limitations=[
            'Exact Monster 2-rank remains unresolved; 15 <= m2(M) <= 22 only.',
            'No exhaustive Monster or VOA elementary-subgroup enumeration.',
            'VOA, group, and categorical proofs are mathematical arguments, not machine-checked.',
            'The global law and the c=24 rank-16 problem remain open in this audit.'])
    (ROOT/'results/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in
                      ('artifacts','supplied_files_matching_prior_manifest')},indent=2))


if __name__ == '__main__':
    main()
