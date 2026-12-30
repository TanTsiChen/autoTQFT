"""Render the manuscript data index and model pages from the checked catalog."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
REPO = 'https://github.com/TanTsiChen/autoTQFT'


def model_page(row, stages, *, packaged=False):
    """Use the same manuscript scope in the repository and package README."""
    name = row['id']
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
        raise ValueError('Invalid collection identifier')
    timing = row['timing']
    publication = (f"Release: [v1]({row['publication_url']})."
                   if row.get('publication_url') else 'Status: local review; not published.')
    lines = [
        '# ' + row['title'], '',
        f"Manuscript: SI {row['section']}. {publication}",
        '', row['scope'], '', row['outcome'],
    ]
    lines += ['', '## Scientific research stages', '']
    for stage in stages:
        count = len(stage['artifacts'])
        unit = 'file' if count == 1 else 'files'
        lines.append('- **' + stage['title'] + '**: ' + stage['description']
                     + f' ({count} logical {unit}.)')
    if packaged:
        manifests = ('[File manifest](MANIFEST.json), '
                     '[stage-to-artifact links](TRAJECTORY.json), '
                     '[file checksums](CHECKSUMS.json).')
    else:
        manifests = (f'[File manifest](manifests/{name}.files.json), '
                     f'[stage-to-artifact links](manifests/{name}.trajectory.json), '
                     f'[file checksums](manifests/{name}.checksums.json).')
    lines += [
        '', manifests, '',
        'Identical payloads are stored once and their logical paths are restored for',
        'replay. Original and exported digests and export changes are recorded per file.',
    ]
    if row.get('figure_data'):
        lines += ['', '## Figure data', '']
        for item in row['figure_data']:
            drawings = ', '.join('`' + p + '`' for p in item['manuscript_sources'])
            lines.append(f"- **{item['figure']}**: `{item['data']}`. "
                         f'Manuscript drawing sources: {drawings}.')
    lines += [
        '', '## Execution and earlier publication', '',
        f"Retained research-process starts range from `{timing['first_recorded_start']}` "
        f"to `{timing['last_recorded_start']}` ({timing['anchors']} event anchors). "
        'These are process start timestamps, not a continuous calculation interval.',
        '',
        'File digests identify the retained source versions. Earlier publication',
        'commits are listed separately below.', '',
    ]
    for pub in row['publications']:
        if not re.fullmatch('[0-9a-f]{7,40}', pub['commit']):
            raise ValueError('Invalid publication commit')
        lines.append(f"- [`{pub['commit']}`]({REPO}/commit/{pub['commit']}): {pub['scope']}")
    if not row['publications']:
        lines.append('No earlier publication is linked for this model study.')
    if row.get('context_note'):
        lines += ['', row['context_note']]
    lines += [
        '', '## Inspect and replay', '', 'In an unpacked collection:', '',
        '```sh', 'python read_package.py . --restore ../model-replay',
        'python -m pip install -r requirements-replay.txt',
        'python ../model-replay/replay.py', '```', '',
        'This verifies the packaged files and replays the recorded numerical reductions.',
        'The original calculation scripts and scientific records are also included.',
        'A replay uses the recorded outputs; it does not perform a new eigensolve or',
        'entropy optimization. Rerunning the original calculations requires their',
        'numerical dependencies and specified inputs.', '',
        'The research stages include the retained negative and unresolved results.',
        'Human-interaction records, raw conversations, outer coordination sessions',
        'and machine-access information are excluded.',
    ]
    if not packaged and row.get('asset'):
        asset = row['asset']
        download = (f"[Download {asset['filename']}]({asset['url']}) ({asset['bytes']:,} bytes)."
                    if asset.get('url') else
                    f"`{asset['filename']}` ({asset['bytes']:,} bytes). No download is available.")
        lines += [
            '', '## Package and checksum', '', download,
            '', f"SHA-256: `{asset['sha256']}`.", '', asset['scope'],
        ]
    return '\n'.join(lines) + '\n'


def render(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / 'catalog.json').read_text())
    release = catalog.get('release')
    publication = (f"[Download release v1]({release['url']}) · [SHA-256 checksums](SHA256SUMS)."
                   if release else 'Local review draft. These collections have not been published.')
    overview = [
        '# Scientific records for the manuscript lattice studies', '',
        publication, '',
        'The packages bring together the data, calculation scripts and scientific',
        'records supporting the manuscript results and their research trajectories.',
        'Each model page links the research stages to their original artifacts.',
        'Data files read directly by manuscript figures are identified separately.', '',
        '| Model | Manuscript | Scientific scope | Records |',
        '| --- | --- | --- | --- |',
    ]
    for row in catalog['collections']:
        name = row['id']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
            raise ValueError('Invalid collection identifier')
        stages = json.loads((root / 'manifests' / (name + '.trajectory.json')).read_text())['stages']
        (root / (name + '.md')).write_text(model_page(row, stages))
        overview.append(
            f"| [{row['title']}]({name}.md) | SI {row['section']} | {row['scope']} | "
            f"{row['logical_files']} logical files, {row['unique_payloads']} stored payloads |")
    overview += [
        '',
        'The Fibonacci collection starts with category inputs and verification, then',
        'the condensation proposal and the bosonic and spin-bilayer investigations.',
        'The other collections connect their model constructions to the numerical',
        'studies reported in SI I and J. Scientific limitations are stated with the results.',
        '', '[Catalog](catalog.json) and [review results](REVIEW.json) are machine-readable.',
        'Regenerate this index and the model pages with `python render_index.py`.',
        'The model archives are distributed as GitHub Release assets.', '',
        'The [Table S2 benchmark release](' + REPO + '/releases/tag/table-s2-benchmark-data-v1)',
        'is a separate dataset.', '',
        'The review covers the packaged content, source bindings, privacy checks and',
        'recorded numerical reductions. The collection scope is the manuscript and',
        'its scientific research trajectory.',
    ]
    (root / 'README.md').write_text('\n'.join(overview) + '\n')


if __name__ == '__main__':
    render()
