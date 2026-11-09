"""Check preserved package bytes and bounded N/F/R exports after relocation.

This is a portability check. It does not repeat the remote construction or
the complete mathematical checks recorded in coordinate-checks.json.
"""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / 'source-data/rank26-category-data-20261108'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    raw = path.read_bytes()
    return json.loads(lzma.decompress(raw) if path.suffix == '.xz' else raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    started = time.perf_counter()
    manifest_path = BUNDLE / 'coordinate-package-manifest.json'
    manifest = read(manifest_path)
    for item in manifest['files']:
        path = (ROOT / item['path']).resolve()
        require(path.is_relative_to(ROOT), 'manifest path stays inside the packet')
        raw = path.read_bytes()
        require(len(raw) == item['bytes'], 'preserved file size: ' + item['path'])
        require(hashlib.sha256(raw).hexdigest() == item['sha256'],
                'preserved file digest: ' + item['path'])
    original = read(BUNDLE / 'coordinate-checks.json')
    require(len(original['negative_controls']) == 3 and
            all(x['rejected'] for x in original['negative_controls']),
            'original corruption-control evidence')
    exporter = ROOT / 'analysis/export_rank26_category_data.py'
    exports = {}
    with tempfile.TemporaryDirectory(prefix='rank26-import-') as temporary:
        for key, sector, options in (
                ('bosonic_N', 'bosonic', ['--N']),
                ('fermionic_N', 'fermionic', ['--N']),
                ('F5556', 'bosonic', ['--F', '5', '5', '5', '6']),
                ('Rhh1', 'fermionic', ['--R', '30', '30', '7'])):
            output = Path(temporary) / (key + '.json')
            subprocess.run([sys.executable, '-B', '-O', str(exporter), '--sector',
                            sector, *options, '--output', str(output)],
                           cwd=temporary, check=True)
            exports[key] = read(output)
    for key, name in (('bosonic_N', 'bosonic'), ('fermionic_N', 'fermionic')):
        require(exports[key] == read(BUNDLE / (name + '-fusion-data.json')),
                'relocated complete N export matches the original')
    require(exports['F5556'] == read(BUNDLE / 'examples/F_5_5_5_6.json'),
            'relocated F export matches the original')
    require(exports['F5556']['matrix'] == original['F_blocks'][0]['matrix'],
            'relocated F agrees with the remote equation-check receipt')
    require(exports['Rhh1'] == read(BUNDLE / 'examples/R_h_h_vacuum.json'),
            'relocated R export matches the original')
    minus_one = [['-1'] + ['0'] * 7, ['0'] * 8]
    require(exports['Rhh1']['matrix'] == [[minus_one]], 'fermion self-exchange')

    rmanifest = read(BUNDLE / 'R-symbols-manifest.json')
    fermionic_ids = set(exports['fermionic_N']['object_ids'])
    counts = dict(bosonic_blocks=0, bosonic_scalar_slots=0, fermionic_blocks=0,
                  fermionic_scalar_slots=0, recorded_balancing_blocks=0,
                  recorded_oriented_S_checks=0)
    for part in rmanifest['parts']:
        row = read(BUNDLE / part['path'])
        counts['recorded_balancing_blocks'] += row['balancing_blocks']
        counts['recorded_oriented_S_checks'] += part['S_checks']
        for block in row['R']:
            n = len(block['matrix'])
            require(all(len(r) == n for r in block['matrix']), 'square R block')
            counts['bosonic_blocks'] += 1
            counts['bosonic_scalar_slots'] += n * n
            if all(block[k] in fermionic_ids for k in ('a', 'b', 'c')):
                counts['fermionic_blocks'] += 1
                counts['fermionic_scalar_slots'] += n * n
    require(counts == dict(bosonic_blocks=5336, bosonic_scalar_slots=20912,
                           fermionic_blocks=1952, fermionic_scalar_slots=5480,
                           recorded_balancing_blocks=5336,
                           recorded_oriented_S_checks=676), 'complete R inventory')
    result = {
        'schema': 'rank26-coordinate-import-check-v1', 'passed': True,
        'scope': 'Byte-preserving relocation and bounded optimized N/F/R consumer replay; original remote mathematical checks reused without rerunning construction.',
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'original_manifest_sha256': hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        'preserved_files': len(manifest['files']),
        'preserved_bytes': sum(x['bytes'] for x in manifest['files']),
        'export_checks': list(exports), 'R_inventory': counts,
        'elapsed_seconds': time.perf_counter() - started,
    }
    text = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
