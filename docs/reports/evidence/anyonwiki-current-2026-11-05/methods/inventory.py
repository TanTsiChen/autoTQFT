"""Read the pinned catalogue and correlate all three supplied data views."""
from pathlib import Path
import collections
import hashlib
import json
import os
import re
import subprocess
import zipfile

ROOT = Path(os.environ['ANYONWIKI_DIR'])
OUT = Path(os.environ['ANYONWIKI_RECHECK_RUN'])
PIN = 'a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc'

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob_digest(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()

tree = subprocess.check_output(['git', '-C', str(ROOT), 'ls-tree', '-r', '-z', PIN])
tracked = {}
for entry in tree.split(b'\0'):
    if entry:
        fields, name = entry.split(b'\t', 1)
        tracked[name.decode()] = fields.split()[2].decode()

def original(relative):
    raw = (ROOT / relative).read_bytes()
    if tracked.get(relative) != git_blob_digest(raw):
        raise ValueError('Source differs from pinned Git blob: ' + relative)
    return raw

catalogue_path = 'pages/Lists/losmffc.md'
catalogue = original(catalogue_path).decode()
paths = re.findall(r'link (data/NumericCategories/(FR_[^/]+)/data_([^ /]+)\.zip)', catalogue)
if len(paths) != 989 or len({row[0] for row in paths}) != 989:
    raise ValueError('Unexpected catalogue denominator or duplicate archive')
aggregate_path = 'data/NumericCategories.zip'
aggregate_bytes = original(aggregate_path)
aggregate = zipfile.ZipFile(ROOT / aggregate_path)
aggregate_names = set(aggregate.namelist())
records = []
token_counts = collections.Counter()
all_paths = {}
for archive_path, ring, category in paths:
    raw = original(archive_path)
    archive = zipfile.ZipFile(ROOT / archive_path)
    catname = 'cat_' + category
    record = {'id': ring + '__' + catname, 'ring': ring, 'category': catname,
              'rank': int(ring.split('_')[1]), 'archive': archive_path,
              'archive_sha256': digest(raw), 'files': {}, 'issues': []}
    for kind, name in [('N', ring + '_structconst.txt'),
                       ('F', category + '_pentsol.txt'),
                       ('R', category + '_hexsol.txt'),
                       ('pivotal', category + '_pivsol.txt')]:
        candidates = [n for n in archive.namelist() if Path(n).name == name]
        if not candidates:
            record['files'][kind] = None
            if kind in ('N', 'F'): record['issues'].append('missing_' + kind)
            continue
        if len(candidates) != 1:
            raise ValueError('Ambiguous archive member ' + record['id'] + ' ' + name)
        content = archive.read(candidates[0])
        location = 'data/NumericCategories/' + ring + '/'
        if kind != 'N': location += catname + '/'
        location += name
        loose = original(location) if location in tracked else None
        aggregate_member = 'FusionCategories/' + ring + '/'
        if kind != 'N': aggregate_member += catname + '/'
        aggregate_member += name
        agg = aggregate.read(aggregate_member) if aggregate_member in aggregate_names else None
        rows = [line.split() for line in content.decode().splitlines() if line.strip()]
        item = {'archive_member': candidates[0], 'sha256': digest(content),
                'bytes': len(content), 'rows': len(rows), 'loose_path': location,
                'loose_equal': loose == content, 'aggregate_member': aggregate_member,
                'aggregate_equal': agg == content}
        if kind in ('F', 'R'):
            width = 8 if kind == 'F' else 5
            keys = collections.Counter('|'.join(row[:-2]) for row in rows if len(row) == width)
            item['malformed_rows'] = [i for i, row in enumerate(rows, 1) if len(row) != width]
            item['duplicate_keys'] = {key: n for key, n in keys.items() if n > 1}
            token_counts.update(tuple(row[-2:]) for row in rows if len(row) == width)
        if loose != content: record['issues'].append(kind + '_loose_differs')
        if agg != content: record['issues'].append(kind + '_aggregate_differs')
        record['files'][kind] = item
        all_paths[location] = digest(content)
    records.append(record)
    if len(records) % 100 == 0: print(json.dumps({'catalogue_records': len(records)}), flush=True)

aggregate_categories = {str(Path(n).parent) for n in aggregate_names if n.endswith('_pentsol.txt')}
listed_categories = {'FusionCategories/' + r['ring'] + '/' + r['category'] for r in records}
summary = {'source_commit': PIN, 'catalogue_sha256': digest(catalogue.encode()),
           'aggregate_sha256': digest(aggregate_bytes), 'catalogue_records': len(records),
           'ranks': dict(sorted(collections.Counter(r['rank'] for r in records).items())),
           'supplied_R': sum(r['files']['R'] is not None for r in records),
           'aggregate_categories': len(aggregate_categories),
           'aggregate_only': sorted(aggregate_categories - listed_categories),
           'listed_only': sorted(listed_categories - aggregate_categories),
           'source_view_issues': {r['id']: r['issues'] for r in records if r['issues']},
           'unique_numeric_pairs': len(token_counts), 'numeric_pair_occurrences': sum(token_counts.values()),
           'rows_with_input_issues': {r['id']: {k: {'malformed': v.get('malformed_rows'), 'duplicate': v.get('duplicate_keys')}
                for k, v in r['files'].items() if v and (v.get('malformed_rows') or v.get('duplicate_keys'))}
                for r in records if any(v and (v.get('malformed_rows') or v.get('duplicate_keys')) for v in r['files'].values())}}
(OUT / 'inventory.json').write_text(json.dumps({'summary': summary, 'records': records}, indent=2) + '\n')
(OUT / 'numeric-pairs.json').write_text(json.dumps([{'re': k[0], 'im': k[1], 'occurrences': n}
    for k,n in token_counts.most_common()], indent=2) + '\n')
print(json.dumps(summary, indent=2))
