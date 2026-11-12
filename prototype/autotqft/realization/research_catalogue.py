"""Import existing scientific products into the common research catalogue.

Producer-specific reading belongs here, outside the storage/query core.
Neither import nor export changes a source's scientific authority. Local input
paths are operator configuration and are omitted from catalogue provenance.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
from pathlib import Path
import re

from autotqft.lattice import catalogue, materials
from autotqft.lattice.checks import binding
from autotqft.realization import resource_read


def record(kind, title, *, raw, source, resource, data, scope=None, authority=None,
           origin_kind='project', relations=(), statements=()):
    value = {'kind': kind, 'title': title,
             'origin': {'kind': origin_kind, 'source': source, 'resource': resource,
                        'binding': binding(raw)},
             'data': data, 'relations': list(relations), 'statements': list(statements)}
    if scope is not None:
        value['scope'] = scope
    if authority is not None:
        value['origin']['authority'] = authority
    # This adapter builds a description; the public catalogue ingest/read
    # boundary validates it. Building references is not another acceptance step.
    return value


def document(raw, *, kind, title, source, resource, scope=None, authority=None,
             origin_kind='project', relations=(), statements=()):
    """Retain an explicitly selected report/note and any separately declared claims.

    Text is preserved, not classified by keywords. A no-go, supported phase or
    novelty assertion is never inferred from a title, stop reason or exit code.
    """
    return record(kind, title, raw=raw, source=source, resource=resource,
                  scope=scope, data={'text': raw.decode('utf-8')}, authority=authority,
                  origin_kind=origin_kind, relations=relations, statements=statements)


def literature_records(raw, *, source):
    """Translate a reviewed seed inventory without imposing its limits on the DB.

    Includes benchmark controls as controls, not as initial topological assets.
    The original curated catalogue remains the authority for paper attribution.
    """
    data = json.loads(raw)
    if data.get('schema') != 'testset-literature-assets@1':
        raise ValueError('Select the reviewed testset literature catalogue.')
    rows, models, papers = [], {}, {}
    authority = 'reviewed_literature_attribution_not_project_reproduction'
    def add(kind, title, pointer, scope, body, relations=()):
        value = record(kind, title, raw=raw, source=source,
                       resource='catalogue.json#'+pointer, scope=scope, data=body,
                       authority=authority, origin_kind='literature', relations=relations)
        rows.append(value)
        return catalogue.identifier(value)
    for paper in data['sources']:
        papers[paper['source_id']] = add('evidence', paper['title'], 'sources/'+paper['source_id'],
            {'source_version': paper['version'], 'inspection': data['scope']}, paper)
    orders = {row['order_id']: row for row in data['orders']}
    for model in data['models']:
        models[model['case_id']] = add('model', model['label'], 'models/'+model['case_id'],
            {'physical_reference': model['reference_match'],
             'parameters': model.get('literature_reference_parameters'),
             'case_alias': model['case_id']},
            {'literature_model': model, 'literature_order': orders.get(model['order_id']),
             'physical_input_source_commit': data['source_commit'],
             'scientific_status': 'source_claims_only', 'novelty_assessment': 'not_assessed'},
            [{'relation': 'described_in', 'record': papers[ref['source_id']]} for ref in model['references']])
    for study in data['studies']:
        add('evidence', study['case_id']+': '+study['method'], 'studies/'+study['study_id'],
            {key: study[key] for key in ('parameters', 'geometry', 'applicability', 'limitations')},
            {'literature_study': study, 'observable_conventions': data['observable_conventions']},
            [{'relation': 'studies', 'record': models[study['case_id']]},
             {'relation': 'reported_in', 'record': papers[study['source_id']]}])
    return rows


def lattice_records(run, *, source):
    """Index committed original outputs, including failed and unselected attempts.

    Use the existing complete-run reader. File layout discovery and original
    qualification stay with that owner; no inference or numerical work runs.
    """
    from autotqft.realization.study_handoff import read_lattice_run
    result, inputs = read_lattice_run(run, checkpoint=True)
    files = {'inputs/'+name: raw for name, raw in inputs.items()}
    files.update(result['files'])
    # Available inputs remain with their original owner. Their presence does
    # not make every indexed item a result or citation of this research run.
    rows, selected = [], {}
    def add(kind, title, name, scope, data, relations=()):
        value = record(kind, title, raw=files[name], source=source, resource=name,
                       scope=scope, data=data, authority='original_research_product_not_phase_verdict',
                       relations=relations)
        rows.append(value)
        selected[name] = catalogue.identifier(value)
        return value
    for item in result['revisions']:
        prefix = 'revisions/'+item['revision']+'/'
        scope = {key: item.get(key) for key in
                 ('model_binding', 'source_binding', 'physical_conditions_binding')}
        data = {'submission': item,
                'model_text': files[prefix+'model.json'].decode('utf-8'),
                'source_text': files[prefix+'source.md'].decode('utf-8'),
                'novelty_assessment': 'not_assessed'}
        if 'physical_conditions_binding' in item:
            data['physical_conditions_text'] = files[prefix+'physical_conditions.json'].decode('utf-8')
        if item['status'] == 'definition_valid_proposal':
            data['proposal'] = json.loads(files[prefix+'proposal.json'])
        parent = 'revisions/'+str(item.get('predecessor'))+'/record.json'
        links = [{'relation': 'revision_of', 'record': selected[parent]}] if parent in selected else []
        add('model' if item['status'] == 'definition_valid_proposal' else 'research',
            item['revision']+': '+item['status'], prefix+'record.json', scope, data, links)
    for ref in result['research']:
        name = ref['resource']
        item = json.loads(files[name])
        text = {}
        for dependency in item.get('files', []):
            key = dependency['resource']
            if key in files and Path(key).suffix in {'.md', '.txt', '.json', '.py'}:
                try:
                    text[key] = files[key].decode('utf-8')
                except UnicodeDecodeError:
                    pass  # The original binding remains in the retained record.
        refs = [*item.get('sources', []), *item.get('feedback', [])]
        refs += [item[key] for key in ('predecessor', 'candidate') if item.get(key)]
        links = [{'relation': 'references', 'record': selected[r['resource']]}
                 for r in refs if r['resource'] in selected]
        add('evidence' if item['operation'] == 'proposal_calculation' else 'research',
            item.get('title', item['operation']+': '+name), name,
            {'input_binding': result['input_binding'],
             'interpretation': 'Original attempted question; retained outcomes are not automatic exclusions.'},
            {'record': item, 'text_files': text}, links)
    for item in result['responses']:
        name = item['resource']
        if name in files:
            subject = 'revisions/'+item['revision']+'/record.json'
            links = [{'relation': 'responds_to', 'record': selected[subject]}] if subject in selected else []
            links += [{'relation': 'references', 'record': selected[ref['resource']]}
                      for ref in item['feedback'] if ref['resource'] in selected]
            add('research', 'Research response: '+item['decision'], name,
                {'subject': item['subject']}, {'record': json.loads(files[name])}, links)
    return rows, {'source': source, 'selection': 'committed lattice outputs',
                  'ledger_binding': result['ledger_binding'], 'input_binding': result['input_binding'],
                  'records': len(rows),
                  'omitted': ['Original input materials/catalogues are not imported as outputs.',
                              'Uncommitted drafts and native conversation history remain with their owners.'],
                  'scope': 'Committed outputs of this supplied run only, not its complete research history.'}


def task_resource(value):
    """One content-named, target-aware research resource for existing task inputs."""
    catalogue.read_snapshot(value)
    raw = (catalogue.encoded(value)+'\n').encode()
    name = 'research-catalogue-'+binding(raw)['sha256']+'.json'
    return name, 'research_catalogue', raw


def inquiry_records(program, request, *, source):
    """Index one original ordinary-file inquiry, without entering its research.

    Program supplies question/investment provenance; Host reads the committed
    role products. Native transcripts, scratch and peer inquiries are excluded.
    Descriptions preserve producer assertions, never infer a phase or novelty.
    """
    original, manifest, deliveries = program.read_episode_reports(request)
    inputs = {}
    for name, ref in json.loads(manifest.raw)['inputs'].items():
        path = Path(ref['file'])
        inputs[name] = materials.select(path.parent, path.name, ref)

    def description(raw):
        text = raw.decode('utf-8')
        try:
            value = resource_read.json_value(text)
            catalogue.encoded(value).encode('utf-8')
        except ValueError:
            return {'text': text}
        return {'json': value}

    rows = []
    scope = {'original_request': original['request'],
             'input_bindings': {name: binding(value.raw) for name, value in inputs.items()}}
    # Acceptance adds investment context, not a different physical input or
    # question. Later reports/decisions keep that context beside stable roots.
    inquiry_scope = {**scope, **({'inquiry': original['scope']} if 'scope' in original else {})}
    def add(kind, title, resource, raw, data, *, scope=scope, role=None, relations=()):
        row = record(kind, title, raw=raw, source=source, resource=resource,
                     scope={**scope, **({'role': role} if role else {})}, data=data,
                     authority='retained_research_description_not_scientific_acceptance',
                     relations=relations)
        rows.append(row)
        return catalogue.identifier(row)

    physical = {name: description(value.raw) for name, value in inputs.items() if name != 'question.json'}
    model = (add('model', 'Physical inputs: '+source, 'episode.json', manifest.raw,
                 {'physical_inputs': physical, 'novelty_assessment': 'not_assessed'})
             if 'model.json' in inputs else None)
    question = add('research', original['purpose'], 'episode.json#question', manifest.raw,
                   {'purpose': original['purpose'],
                    'question': description(inputs['question.json'].raw) if 'question.json' in inputs else None,
                    **({'selected_inputs': physical} if model is None else {})},
                   relations=[{'relation': 'studies', 'record': model}] if model else [])
    reports, missing = {}, []
    omitted = ['Native conversations, uncommitted scratch and peer inquiry histories.',
               'Unselected owner materials and input catalogue contents.',
               'Native deliveries not yet received into a Host role receipt.']
    for role in ('numerical', 'comparison'):
        if role not in deliveries:
            missing.append(role)
            continue
        files = deliveries[role]
        links = [{'relation': 'answers', 'record': question}]
        if model:
            links.append({'relation': 'studies', 'record': model})
        if role == 'comparison' and 'numerical' in reports:
            links.append({'relation': 'interprets', 'record': reports['numerical']})
        report_links = list(links)
        for name, value in files.items():
            if name == 'report':
                continue
            evidence = add('evidence', role+': '+name, role+'/'+name, value.raw,
                           description(value.raw), scope=inquiry_scope, role=role, relations=links)
            report_links.append({'relation': 'cites', 'record': evidence})
        reports[role] = add('assessment' if role == 'comparison' else 'evidence',
                            role+' report: '+source, role+'/report', files['report'].raw,
                            description(files['report'].raw), scope=inquiry_scope, role=role, relations=report_links)

    for decision in original.get('decisions', []):
        if decision['disposition'] == 'association':
            continue  # Alias bookkeeping is not another scientific decision.
        evidence = []
        links = [{'relation': 'concerns', 'record': question}]
        resource = 'investment/decisions/'+str(decision['ordinal'])
        for index, ref in enumerate(decision['evidence']):
            if isinstance(ref, dict) and 'file' in ref:
                path = Path(ref['file'])
                value = materials.select(path.parent, path.name, ref)
                evidence.append(binding(value.raw))
                selected = resource+'/evidence/'+str(index)
                media, compression = mimetypes.guess_type(path.name)
                text_format = (media is None or media.startswith('text/') or
                               media.endswith(('+json', '+xml')) or media in {
                                   'application/json', 'application/xml', 'application/javascript',
                                   'application/x-tex', 'application/x-latex', 'application/yaml',
                                   'application/x-yaml'})
                data = None
                # Decodability alone does not make an archive or raw state a
                # text document. Unknown extensions may still hold ordinary
                # notes; escaped JSON control characters remain valid text.
                if (text_format and compression is None and
                        not re.search(rb'[\x00-\x08\x0b\x0e-\x1f\x7f]', value.raw)):
                    try:
                        data = description(value.raw)
                    except UnicodeDecodeError:
                        pass
                if data is None:
                    data = {'description': 'Binary owner evidence; content remains with the original owner.'}
                    omitted.append(selected+': binary content is not embedded; only its binding is retained.')
                cited = add('evidence', 'Owner-selected decision evidence', selected, value.raw,
                            data, scope=inquiry_scope,
                            relations=[{'relation': 'concerns', 'record': question}])
                links.append({'relation': 'cites', 'record': cited})
            else:
                evidence.append(ref)
        value = {key: decision[key] for key in ('ordinal', 'disposition', 'reason', 'decided_at')}
        value['evidence'] = evidence
        raw = (catalogue.encoded(value)+'\n').encode()
        add('research', 'Owner decision: '+decision['disposition'],
            resource, raw, value, scope=inquiry_scope, relations=links)
    return rows, {'source': source, 'selection': 'one original ordinary-file inquiry',
                  'original_request': original['request'], 'input_binding': binding(manifest.raw),
                  'records': len(rows), 'missing_role_deliveries': missing,
                  'omitted': omitted,
                  'scope': 'Retained inputs, committed role products and owner decisions; no inferred phase or novelty.'}


def import_manifest(path, manifest):
    """Compose explicitly selected sources before committing their shared index.

    Paths stay in this private operator manifest. Source keys are persistent
    attribution labels, not evidence of mathematical/physical distinctness.
    """
    rows, coverage = [], []
    for entry in manifest['sources']:
        source = entry['source']
        if entry['kind'] == 'literature':
            file = Path(entry['path'])
            raw = materials.read(file.parent, file.name, entry.get('binding'))
            selected = literature_records(raw, source=source)
            scope = {'source': source, 'selection': 'reviewed literature catalogue',
                     'binding': binding(raw), 'records': len(selected), 'omitted': []}
        elif entry['kind'] == 'lattice_run':
            selected, scope = lattice_records(entry['path'], source=source)
        elif entry['kind'] == 'inquiry':
            from autotqft.realization.research_investment import Program
            selected, scope = inquiry_records(Program(entry['program']), entry['request'], source=source)
        elif entry['kind'] == 'document':
            file = Path(entry['path'])
            raw = materials.read(file.parent, file.name, entry.get('binding'))
            selected = [document(
                raw, source=source, resource=entry['resource'], kind=entry['record_kind'],
                title=entry['title'], **{key: entry[key] for key in ('scope', 'authority') if key in entry},
                relations=entry.get('relations', []), statements=entry.get('statements', []))]
            scope = {'source': source, 'selection': 'explicit document', 'binding': binding(raw),
                     'records': 1, 'omitted': [], 'scope': 'Original text; no inferred scientific classification.'}
        elif entry['kind'] == 'snapshot':
            file = Path(entry['path'])
            raw = materials.read(file.parent, file.name, entry.get('binding'))
            value = catalogue.read_snapshot(json.loads(raw))
            selected = [{key: item for key, item in row.items() if key != 'id'} for row in value['records']]
            scope = {'source': source, 'selection': 'previous catalogue snapshot',
                     'binding': binding(raw), 'original_coverage': value['coverage'], 'records': len(selected)}
        else:
            raise ValueError('Unknown producer adapter; select literature, lattice_run, inquiry, document or snapshot.')
        rows.extend(selected)
        coverage.append(scope)
    return catalogue.ingest(path, rows, coverage={'sources': coverage,
        'scope': 'Explicit selections only; missing records are not evidence of novelty or impossibility.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', required=True)
    sub = parser.add_subparsers(dest='command', required=True)
    add = sub.add_parser('import')
    add.add_argument('--manifest', required=True)
    query = sub.add_parser('query')
    query.add_argument('--query', default='')
    query.add_argument('--kind', choices=sorted(catalogue.KINDS))
    query.add_argument('--origin')
    query.add_argument('--aspect')
    query.add_argument('--status')
    query.add_argument('--offset', type=int, default=0)
    query.add_argument('--count', type=int, default=20)
    export = sub.add_parser('export')
    export.add_argument('--record', action='append')
    export.add_argument('--related', nargs='*', metavar='RELATION',
                        help='Receive subject statements and these incoming relations from selected records.')
    export.add_argument('--previous', help='Compare with this frozen snapshot without changing it.')
    export.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.command == 'import':
        result = import_manifest(args.database, json.loads(Path(args.manifest).read_bytes()))
    elif args.command == 'query':
        result = catalogue.query(args.database,
            **{key: getattr(args, key) for key in ('query', 'kind', 'origin', 'aspect', 'status', 'offset', 'count')})
    else:
        value = catalogue.snapshot(args.database, selected=args.record, related=args.related)
        raw = (catalogue.encoded(value)+'\n').encode()
        result = {'records': len(value['records']), **binding(raw)}
        if args.previous:
            previous_raw = Path(args.previous).read_bytes()
            previous = catalogue.read_snapshot(json.loads(previous_raw))
            old_ids = {row['id'] for row in previous['records']}
            new_ids = {row['id'] for row in value['records']}
            result.update(previous=binding(previous_raw),
                          added_records=sorted(new_ids-old_ids),
                          omitted_records=sorted(old_ids-new_ids))
        with Path(args.output).open('xb') as stream:
            stream.write(raw)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
