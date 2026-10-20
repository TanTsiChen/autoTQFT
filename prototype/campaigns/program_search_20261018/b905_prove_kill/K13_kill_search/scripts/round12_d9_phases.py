"""Produce or independently replay all remaining rank-19 phase certificates."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys

from round10_d9_mixed import ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--index', type=int)
    parser.add_argument('--family', choices=['rank19','parent37','parent58_phases'], default='rank19')
    parser.add_argument('--available', action='store_true', help='Replay only producer certificates already present.')
    parser.add_argument('--replay', action='store_true', help='Repeat arithmetic and RUP even when a verified output exists.')
    parser.add_argument('--recompute', action='store_true', help='Replace cached producer certificates.')
    args = parser.parse_args()
    source = ROOT/'results'/f'round12_d9_{args.family}.json'
    data = json.loads(source.read_text())
    for candidate in data['orbits']:
        i = candidate['orbit_index']
        if candidate['status'] != 'REQUIRES_CUBIC_ANOMALY' or (args.index is not None and i != args.index):
            continue
        prefix = ROOT/'results'/f'round12_d9_{args.family}_anomaly_{i}'
        if not args.verify:
            if prefix.with_suffix('.json').exists() and not args.recompute:
                record = json.loads(prefix.with_suffix('.json').read_text())
                assert record['source_sha256'][str(source.relative_to(ROOT))] == hashlib.sha256(source.read_bytes()).hexdigest()
                assert record['status'] == 'UNSAT_PENDING_INDEPENDENT_REPLAY'
                continue
            subprocess.run([sys.executable, str(ROOT/'scripts/round11_d9_candidate_anomaly.py'),
                            '--family', args.family, '--index', str(i)], check=True)
            record = json.loads(prefix.with_suffix('.json').read_text())
            if record['status'] != 'UNSAT_PENDING_INDEPENDENT_REPLAY':
                print('SAT candidate needs explicit full-involution checks:', i, flush=True)
                return
        else:
            if args.available and not prefix.with_suffix('.json').exists():
                continue
            destination = ROOT/'results'/f'round12_d9_{args.family}_verification_{i}.json'
            if destination.exists() and not args.replay:
                prior = json.loads(destination.read_text())
                assert prior['status'].startswith('PASS')
                for name, digest in prior['source_sha256'].items():
                    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
                continue
            from verify_round11_d9_phase import verify
            result = verify(candidate, prefix.with_suffix('.json'))
            paths = [source, ROOT/'results/round6_bw40_d9.json', prefix.with_suffix('.json'),
                     prefix.with_suffix('.cnf'), prefix.with_suffix('.rup'), ROOT/'scripts/check_rup.cpp']
            result.update(orbit_index=i, orbit_size=candidate['orbit_size'],
                          maximum_resident_set_bytes=peak_bytes(),
                          source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
            destination.write_text(json.dumps(result, indent=2)+'\n')
            print('verified orbit', i, result['status'], flush=True)


if __name__ == '__main__':
    main()
