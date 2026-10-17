"""Replay all exact evidence. Requires the instrMCPdev conda environment."""
import hashlib
import json
import os
from pathlib import Path
import sys

import symmetry_exact
import group_exact
import card_certificates

ROOT=Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev', 'Activate instrMCPdev first.'
    manifest=json.loads((ROOT/'results/input_hashes.json').read_text())
    before={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (ROOT/'inputs').rglob('*') if p.is_file()}
    assert before==manifest
    symmetry_exact.run()
    group_exact.run()
    card_certificates.run()
    after={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (ROOT/'inputs').rglob('*') if p.is_file()}
    assert after==before
    symmetry_exact.save('validation.json',dict(status='PASS',environment=os.environ['CONDA_DEFAULT_ENV'],
        python=sys.version,input_hashes_verified=len(before),
        caveats=['Categorical/VOA construction inputs are cited, not generated.',
                 'No exhaustive nonabelian SmallGroups census.',
                 'No SURVIVES verdict or novelty certification follows from these arithmetic checks.']))
    print('All exact checks passed; inputs unchanged:',len(before))


if __name__=='__main__':main()
