"""Readable, linked views of existing research evidence, without scientific grading."""

from __future__ import annotations

import argparse
from collections import Counter
import html
import json
import os
from pathlib import Path
from urllib.parse import quote

from autotqft.realization import numerical_storage, study_handoff, research_invocation
from autotqft.lattice import materials
from autotqft.realization.lattice_task import read_task


def text(value):
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)
    result = html.escape(str(value))
    for character in ('\\', '|', '[', ']', '*', '_', '`'):
        result = result.replace(character, '\\'+character)
    return result


def link(path, label, base):
    path = Path(path)
    if (path.parent / materials.INDEX).is_file():
        path, _ = materials.location(path.parent, path.name)
    return '['+text(label)+']('+quote(os.path.relpath(Path(path).resolve(), Path(base).resolve()), safe='/.-_')+')'


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']*len(headers))+' |'] +
        ['| '+' | '.join(text(v).replace('\n', '<br>') for v in row)+' |' for row in rows])+'\n'


def numerical_report(run, *, base):
    """Reopen spectra and analyses; never derive a new observable or fit."""
    from autotqft.realization.numerical_program import research_context
    from autotqft.realization.numerical_storage import study_root
    run = Path(run)
    root = study_root(run)
    data = root
    if not (data/'inputs/model.json').is_file():
        data = data/'computation/numerical'
    physical = json.loads(study_handoff.read_file(data, 'inputs/model.json'))
    study = study_handoff.reopen_numerical(run, physical)
    files = study['files']
    history = json.loads(files['inputs/history.json']) if 'inputs/history.json' in files else {'studies': []}
    context = research_context(study['input_bindings'], history,
        research=json.loads(files.get('inputs/research.json', b'null')))
    rows = []
    for label, source in [('Historical study '+str(i), old) for i, old in enumerate(history['studies'], 1)] + [('Current study', study)]:
        for ref in source['runs']:
            record = json.loads(source['files'][ref['resource']])
            request = json.loads(source['files']['plans/'+record['plan']+'/request.json'])
            model = json.loads(source['files'][record['model']['resource']])
            summary = json.loads(source['files'][record['summary']['resource']]) if record.get('summary') else {}
            quality = summary.get('quality', {})
            coverage = quality.get('coverage', 'unavailable')
            if summary.get('basis', {}).get('sector'):
                coverage = ('complete selected sector' if quality.get('complete_selected_sector') and
                            quality.get('status') == 'passed_returned_pair_checks' else coverage+' in selected sector')
                coverage += '; global ordering not asserted here'
            rows.append([label, record['plan'], model['instance']['shape'], model['instance']['periodic'],
                record['status'], record.get('reason', ''), record.get('dimension', request.get('dimension')),
                len(summary.get('energies', [])), coverage])
    analysis = json.loads(files[study['analysis']['resource']])
    result = ['### Numerical evidence\n',
        '**Numerical research inputs:** '+
        ('supplier-declared target answers: '+context['current']['target_answers']
         if context['current'] else 'no explicit current research packet')+
        '; earlier research declarations: '+text([row['target_answers'] for row in context['history']])+'. '+text(context['scope'])+'\n',
        f"New recorded run attempts: {len(study['attempts'])}. Historical studies: {len(history['studies'])}. "
        f"New measurements: {len(study.get('measurements', []))}. "
        'Historical computations are not independent new repetitions.\n',
        table(['Study', 'Experiment', 'Shape', 'Periodic axes', 'Outcome', 'Reason', 'Dimension', 'States', 'Coverage'], rows),
        link(data/('inputs/model.md' if (data/'inputs/model.md').is_file() else 'inputs/model.json'),
             'Physical numerical definition', base)+'; '+
        link(root/'analysis.json', 'Original frozen numerical analysis', base)+'.\n']
    for field, heading in [('measurements', 'Measurements'), ('size_analyses', 'Measurement and size analyses'), ('sector_analyses', 'Sector analyses')]:
        selected = study.get(field, [])
        if selected:
            result.append('#### '+heading+'\n')
        for ref in selected:
            value = json.loads(files[ref['resource']])
            request = value['request']
            if field == 'size_analyses' and 'samples' in request:
                kind = {'action_matrix': 'action', 'relative_twists': 'relative twist',
                        'modular_s': 'complex S'}.get(request['quantity'], 'entropy')
                comparisons = value['result'].get('comparisons_to_first', [])
                if request['quantity'] == 'modular_s':
                    kind = {'phase_fixed_two_cut_overlap': 'complex two-cut overlap (S unresolved)',
                            'three_cut_S': 'conditional complex three-cut S'}.get(
                                (comparisons[0] if comparisons else value['result']).get('compared_quantity'), kind)
                result.append('- '+link(root/ref['resource'], ref['resource'], base)+
                    ': retained '+kind+' comparison, '+text(request['comparison'])+', quantity '+
                    text(request['quantity'])+', selected samples '+text(request['samples'])+
                    ', outcome '+text(value['result']['status'])+
                    (', empirical agreement '+text(value['result']['within_tolerance'])+
                     ', correspondence '+text(value['result'].get('physical_correspondence',
                         (value['result'].get('frame_comparison') or {}).get('status', 'unavailable')))
                     if request['quantity'] in {'relative_twists', 'modular_s'} else '')+
                    (', area-law analysis '+text(value['result']['area_law']['status'])+
                     ', fitted constant range (nats) '+text(value['result']['area_law']['constant_range_nats'])+
                     ' (empirical intercept, not established TEE)' if 'area_law' in value['result'] else '')+'.\n')
                continue
            if field == 'size_analyses' and 'measurement' in request:
                measurement_path = root/request['measurement']
                if not measurement_path.is_file() and request['measurement'].startswith('history/'):
                    # Text-only history exposes virtual resources backed by
                    # this retained container, not standalone state files.
                    measurement_path = data/'inputs/history.json'
                result.append('- '+link(root/ref['resource'], ref['resource'], base)+
                    ': retained correlation analysis, measurement '+
                    link(measurement_path, request['measurement'], base)+
                    ', state '+text(request['state'])+', onsite operators '+text(request['operators'])+
                    ', reciprocal fractions '+text(request['momenta'])+
                    (', conditional second moments '+text(request['second_moment']) if 'second_moment' in request else '')+
                    ', outcome '+text(value['result']['status'])+'.\n')
                continue
            result.append('- '+link(root/ref['resource'], ref['resource'], base)+': '+
                text(request.get('kind', field))+', sources '+text(next((request[k] for k in
                    ('plan', 'plans', 'sector_analysis', 'sector_analyses', 'candidate_plans', 'mes_bases') if k in request), None))+
                ', prefixes '+text(request.get('qs', 'all returned'))+', outcome '+
                text(value.get('status', value.get('result', {}).get('status')))+'.\n')
    for interpretation in analysis.get('modular_interpretations', []):
        source = interpretation['measurement']['resource']
        path = root/source
        if not path.is_file() and source.startswith('history/'):
            path = data/'inputs/history.json'
        result.append('- Physical modular interpretation of '+link(path, source, base)+
            ': vacuum column '+text(interpretation['vacuum_column'])+', complex S retained; relative twists '+
            ('retained' if interpretation['relative_twist'] is not None else 'not extracted')+
            ', original quality '+text(interpretation['source_status'])+'. '+text(interpretation['reason'])+
            ' Matrices and S-derived dimensions are in the frozen analysis; original diagnostics remain in the source.\n')
    result += ['#### Numerical interpretation and limits\n', text(analysis['observations'])+'\n',
               text(analysis['limitations'])+'\n', '**Next numerical questions:** '+text(analysis['next_questions'])+'\n']
    return '\n'.join(result)


def lattice_report(run, *, base):
    """Render recorded research and dispositions without calling them learning."""
    run = Path(run)
    archive = study_handoff.reopen_lattice_run(run)
    manifest, inputs, _ = read_task(run/'lattice/inputs')
    result = ['### Lattice proposer research\n',
        link(run/'lattice/inputs'/study_handoff.target_name(inputs), 'Selected target', base)+'; '+
        link(run/'lattice/inputs/brief.md', 'Research goal', base)+'.\n',
        f"Model submissions in this context: {len(archive['revisions'])}. "
        f"Research records: {len(archive['research'])}. Retention counts do not establish method improvement.\n"]
    for ref in archive['research']:
        value = json.loads(materials.read(run/'lattice', ref['resource'], ref))
        if value.get('operation') == 'research_note':
            for item in value['files']:
                result.append('- Research material: '+link(run/'lattice'/item['resource'],
                    Path(item['resource']).name, base)+'. This is not a model submission.\n')
        if value.get('operation') == 'construction_principle':
            result.append('- '+link(run/'lattice'/ref['resource'], value['title'], base)+'.\n')
            for item in value.get('files', []):
                if item['resource'].endswith('.md'):
                    result.append('  '+link(run/'lattice'/item['resource'], 'Argument and assumptions', base)+'.\n')
    for revision in archive['revisions']:
        name = revision['revision']
        result.append('- '+link(run/'lattice/revisions'/name/'model.json', 'Model '+name, base)+'; '+
            link(run/'lattice/revisions'/name/'source.md', 'Source formula', base)+'; '+text(revision['status'])+'.\n')
    checks = [entry for entry in manifest['files'] if entry['kind'] == 'construction_check']
    if checks:
        result.append('#### Supplied construction checks\n\n'
                      'Row counts below summarize recorded outcomes; they are not confidence scores. '
                      'Each original report supplies the exact claims, premises and evidence.\n')
    for entry in checks:
        review = json.loads(inputs[entry['name']])
        result.append('- '+link(run/'lattice/inputs'/entry['name'], entry['name'], base)+
            '; qualification '+text(review.get('qualification', 'not separately qualified'))+
            '; recorded rows '+text(dict(Counter(row['status'] for row in review['checks'])))+'.\n')
    decision = archive.get('decision')
    if decision:
        result += ['**Recorded research disposition:** '+text(decision['action'])+
                   (' / '+text(decision['stop_kind']) if decision.get('stop_kind') else '')+'.\n',
                   text(decision['reason'])+'\n']
    else:
        result.append('No completed research disposition is recorded in this context.\n')
    return '\n'.join(result)


def episode_report(sources, *, base):
    """Reopen the complete category/model/check/study/comparison/feedback join."""
    episode = study_handoff.inspect_episode(**sources)
    candidate = episode['candidate_summary']
    proposal = Path(sources['proposal_run'])/'lattice/revisions'/sources['revision']
    target = 'target.json' if episode['category'].get('source_scope') == 'supplied_hypothesis' else 'category.json'
    result = ['### Selected scientific subject\n',
        link(Path(sources['proposal_run'])/'lattice/inputs'/target, 'Selected target', base)+'; '+
        link(proposal/'source.md', 'Source formula and mechanism claims', base)+'; '+
        link(proposal/'model.json', 'Mechanical lattice definition', base)+'.\n',
        'Target binding: `'+candidate['category_binding']['sha256']+'`.\n',
        'Model binding: `'+candidate['model_binding']['sha256']+'`.\n',
        '### Independent candidate checks\n']
    for path, review in zip(sources['checks'], episode['checks']):
        result.append(link(path, 'Original check report', base)+': qualification '+text(review['report'].get('qualification', 'not separately qualified'))+'.\n')
        result.append(table(['Scope/area', 'Outcome', 'Claim'],
            [[row.get('area'), row['status'], row['claim']] for row in review['report']['checks']]))
    result.append(numerical_report(sources['numerical_run'], base=base))
    summary = candidate.get('summary')
    result += ['### Separate target-aware interpretation\n',
        link(Path(sources['comparison_run'])/'comparison/assessment.json', 'Frozen comparison and evidence references', base)+'.\n']
    if summary:
        result += [text(summary['hypothesis'])+'\n', '**Scope:** '+text(summary['scope'])+'\n',
                   table(['Assessment axis', 'Recorded interpretation'], list(summary['assessment'].items())),
                   '**Evidence strength:** '+text(summary['evidence_strength'])+'\n',
                   text(summary['reasoning'])+'\n', '**Limits:** '+text(summary['limitations'])+'\n']
    for alternative in candidate.get('tested_alternatives', []):
        result.append('**Alternative hypothesis:** declared origin '+text(alternative.get('origin', 'unknown'))+
                      '; result '+text(alternative['result'])+'.\n')
        other = alternative.get('summary')
        if other:
            result += [text(other['hypothesis'])+'\n', '**Scope:** '+text(other['scope'])+'\n',
                table(['Assessment axis', 'Recorded interpretation'], list(other['assessment'].items())),
                '**Evidence strength:** '+text(other['evidence_strength'])+'\n',
                text(other['reasoning'])+'\n', '**Limits:** '+text(other['limitations'])+'\n']
    result += ['**Alternatives:** '+text(candidate['alternatives'])+'\n',
               '**Missing evidence:** '+text(candidate['missing_evidence'])+'\n',
               lattice_report(sources['feedback_run'], base=base)]
    return '\n'.join(result)


def write_loop_report(loop, output):
    """Write one derived Markdown report, preserving every original artifact."""
    root, destination = Path(loop).resolve(strict=True), Path(output).resolve()
    if destination.is_relative_to(root):
        raise ValueError('Write the derived report outside the original research allocation.')
    state = json.loads(study_handoff.read_file(root, 'result.json'))
    sections = ['# Research allocation evidence\n',
        'This is a linked view of original evidence, not a new calculation, scientific verification or admission decision. '
        'Agent interpretations retain their original scope and authority.\n',
        '**Operational outcome:** '+text(state['status'])+'.\n',
        link(root/'result.json', 'Original allocation outcome', destination.parent)+'.\n']
    rounds = sorted(root.glob('round-[0-9][0-9][0-9][0-9].json'))
    shown = set()
    for path in rounds:
        record = json.loads(study_handoff.read_file(root, path.name))
        owners = [value for key, value in record['sources'].items()
                  if key.endswith('_run') or key == 'category_root']
        owners.extend(numerical_storage.study_owners(record['sources']['numerical_run']))
        numerical_storage.require_external_output(destination, owners)
        sections += ['## '+text(path.stem)+'\n', episode_report(record['sources'], base=destination.parent)]
        shown.add(Path(record['sources']['feedback_run']).resolve())
    if not rounds:
        first = root/'proposal-run'
        if (first/'worker/ledger.json').is_file():
            sections += ['## Initial research context\n', lattice_report(first, base=destination.parent)]
            shown.add(first.resolve())
    checks = state.get('check_route', {})
    contexts = [state.get('construction_research', {}).get('research_run'),
                (checks.get('candidate') or {}).get('proposal_run'), checks.get('research_run'),
                checks.get('research', {}).get('research_run')]
    contexts += [item.get('research_run') for item in state.get('research_continuations', [])]
    selected = list(dict.fromkeys(Path(run).resolve() for run in contexts if run is not None))
    selected = [run for run in selected if run not in shown]
    for ordinal, run in enumerate(selected):
        if destination.is_relative_to(run):
            raise ValueError('Write the derived report outside the original research evidence.')
        heading = 'Latest retained research context' if ordinal == len(selected)-1 else 'Retained research context'
        sections += ['## '+heading+'\n', lattice_report(run, base=destination.parent)]
    if not rounds:
        sections.append('No completed candidate → numerical study → comparison → feedback episode '
                        'is recorded in this allocation. This does not refute a category or a candidate.\n')
    if state['status'] in research_invocation.INCOMPLETE:
        sections.append('The invocation did not authorize automatic continuation. '
                        'Original attempts, diagnostics and any validated delivery are retained; '
                        'this operational status is not a scientific conclusion.\n')
    if state['status'] == 'numerical_research_paused':
        context = Path(state['numerical_context'])
        numerical_storage.require_external_output(destination, numerical_storage.study_owners(context))
        sections += ['## Unfinished numerical research\n', text(state['research_pause']['reason'])+'\n',
                     link(context/'worker/ledger.json', 'Original paused checkpoint', destination.parent)+
                     '. Existing jobs and evidence remain with their original owners; this pause is not a physical conclusion.\n']
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('x', encoding='utf-8') as stream:
        stream.write('\n'.join(sections))
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--loop', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(write_loop_report(args.loop, args.output))


if __name__ == '__main__':
    main()
