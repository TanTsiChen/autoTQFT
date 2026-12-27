"""Explicit numerical questions at the role boundary; no numerical session."""

import re
import json


TARGET_FIELDS = frozenset({"target", "source", "physical_scope", "predictions"})


def validate_research(research, *, for_research=False):
    """Validate explicit research text, without asserting its scientific claims.

    Reuse the realization resource kinds. The entire input is bound once;
    nested citations grant no filesystem or other-role access. Historical
    readers preserve exposure; new research excludes target-aware inputs.
    """
    if (not isinstance(research, dict) or set(research) - {'target_answers', 'selection_context'} != {'question', 'resources'} or
            not isinstance(research['question'], str) or not research['question'].strip() or
            not isinstance(research['resources'], dict)):
        raise ValueError('Research requires a question and explicit text resources.')
    if 'target_answers' in research and research['target_answers'] not in ('not_supplied', 'supplied'):
        raise ValueError('Declare target_answers as not_supplied or supplied; omission retains unknown exposure.')
    if for_research and research.get('target_answers') != 'not_supplied':
        raise ValueError('New numerical research requires target_answers=not_supplied; supplied or unknown target context remains comparison evidence only.')
    if ('selection_context' in research and
            research['selection_context'] != 'target_aware_lattice_proposer'):
        raise ValueError('Unknown research-question selection context.')
    seen = set()
    for name, resource in research['resources'].items():
        # Keep this transport check local: detached numerical jobs do not
        # load category readers or lattice-proposal preparation code.
        if not isinstance(name, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]*\.(json|md|txt)', name):
            raise ValueError('Use a flat .json, .md or .txt research resource name.')
        if (name.casefold() in seen or not isinstance(resource, dict) or
                set(resource) != {'kind', 'text'} or
                resource['kind'] not in {'category', 'target', 'physical_interpretation', 'topological_qualification', 'reference', 'target_aware_analysis'} or
                not isinstance(resource['text'], str) or not resource['text'].strip()):
            raise ValueError('Invalid or ambiguous research resource.')
        if for_research and resource['kind'] != 'reference':
            raise ValueError('Category, interpretation, qualification and target-aware resources belong to independent comparison, not numerical research.')
        if for_research:
            try:
                value = json.loads(resource['text'])
            except ValueError:
                value = None
            if isinstance(value, dict):
                schema = value.get('schema')
                if (TARGET_FIELDS <= value.keys() or
                        value.get('format') == 'lattice-research-catalogue@1' or
                        isinstance(schema, str) and schema in {
                            'testset-literature-asset@1', 'testset-literature-assets@1'}):
                    raise ValueError('Target-aware research catalogues cannot be relabeled as blind numerical references.')
        seen.add(name.casefold())
