"""Audit all 175 rows and replay the fourteen new certificates in closure order."""
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    original = json.loads((ROOT/'results/classes_round6.json').read_text())
    current = json.loads((ROOT/'results/classes_round7.json').read_text())
    assert original['classes_closed'] == 161
    assert current['classes_closed'] == current['classes_exact'] == 175
    assert current['classes_unresolved'] == 0 and current['unresolved_route_families'] == 3
    old = {r['class_id']: r for r in original['records']}
    new = {r['class_id']: r for r in current['records']}
    assert len(old) == len(new) == 175 and set(old) == set(new)
    assert all(old[k] == new[k] for k in old if old[k]['closed'])
    history = current['round7_closure_history']
    assert [r['class_id'] for r in history] == [r['class_id'] for r in original['records'] if not r['closed']]
    assert len(history) == 14
    closed = {k for k in old if old[k]['closed']}
    certificate_hashes = {}
    counts = Counter()
    for index, event in enumerate(history, 1):
        assert event['sequence'] == index and event['classes_closed'] == 161+index
        key, artifact = event['class_id'], event['certificate']
        cert = json.loads((ROOT/artifact).read_text())
        assert key == cert['class_id'] and cert['predecessor'] in closed
        assert cert['c'] == new[key]['c']
        assert cert['full_rank_exact'] == new[key]['full_rank_exact'] == 5*cert['c']//8
        assert new[key]['closed'] and new[key]['remaining_obligation'] is None
        assert new[key]['gain_bound'] == 0
        assert digest(artifact) == event['certificate_sha256']
        subprocess.run([sys.executable, str(ROOT/'scripts/verify_round7_a2.py'), artifact],
                       cwd=ROOT, check=True)
        verification = json.loads((ROOT/artifact.replace('.json', '_verification.json')).read_text())
        assert verification['status'] == 'PASS' and verification['certificate_sha256'] == digest(artifact)
        certificate_hashes[artifact] = digest(artifact)
        counts[cert['c']] += 1
        closed.add(key)
    assert dict(counts) == {64: 5, 56: 4, 48: 3, 40: 2}
    with (ROOT/'results/classes_round7.csv').open() as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ['class', 'c', 'base rank', 'gain bound', 'verdict', 'certificate']
        csv_rows = list(reader)
    assert len(csv_rows) == 175
    for a, b in zip(csv_rows, current['records']):
        assert a['class'] == b['class_id'] and int(a['c']) == b['c']
        assert a['verdict'] == b['verdict'] and a['gain bound'] == f'<= {b["gain_bound"]}'
    alltex = [ROOT/'K13_REPORT.tex', *ROOT.glob('round6_*.tex'), *ROOT.glob('round7_*.tex'),
              ROOT/'results/round6_bw40.tex', ROOT/'results/round6_bw_sylow.tex']
    labels = [label for path in alltex for label in re.findall(r'\\label\{([^}]+)\}', path.read_text())]
    assert len(labels) == len(set(labels))
    out = dict(status='PASS', classes_closed=175, classes_exact=175, new_classes=14,
        new_by_charge=dict(counts), sequential_closures=list(range(162, 176)),
        preserved_round6_ledger_sha256=digest('results/classes_round6.json'),
        current_ledger_sha256=digest('results/classes_round7.json'),
        current_csv_sha256=digest('results/classes_round7.csv'),
        certificate_sha256=certificate_hashes,
        scope='All 175 specified classes excluded; arbitrary BW40 is a separate unresolved task')
    (ROOT/'results/classes_round7_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print('PASS classes_closed=175/175; 14 certificates replayed in closure order')


if __name__ == '__main__':
    main()
