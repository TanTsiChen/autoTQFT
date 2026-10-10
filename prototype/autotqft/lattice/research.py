"""Lattice research decisions over explicitly selected scientific products.

This operation has no Worker, provider, solver or execution-loop dependency.
Its caller supplies checked product references; a decision requests work and
does not certify a construction, check, numerical result or phase.
"""

from copy import deepcopy
import json

from autotqft.lattice.checks import binding


def read_decision(raw, *, read, required_sources=()):
    """Read one selected decision and its materials, without scanning a run.

    Recovery discovers the original decision reference. This scientific reader
    receives its bytes and validates only the references the decision selects.
    """
    record = json.loads(raw)
    rebuilt = decide(action=record['action'], reason=record['reason'], sources=record['sources'],
        candidate=record.get('candidate'), checks=record.get('checks', []),
        numerical_research=record.get('numerical_research'), stop_kind=record.get('stop_kind'),
        required_sources=required_sources)
    if any(record.get(key) != value for key, value in rebuilt.items()):
        raise ValueError('The retained decision changed its declared meaning.')
    refs = [*record['sources'], *([record['candidate']] if record.get('candidate') else [])]
    refs.extend(ref for request in record.get('checks', [])
                for ref in [*request['subjects'].values(), *request['resources']])
    for ref in refs:
        if binding(read(ref)) != {key: ref[key] for key in ('sha256', 'byte_count')}:
            raise ValueError('Missing or changed selected research material.')
    return record


def decide(*, action, reason, sources, candidate=None, checks=(),
           numerical_research=None, stop_kind=None, required_sources=()):
    """Record one next action, with the same meaning before and after feedback.

    Candidate is an original record reference, not an ordinal inferred from
    submission order. Checks name their exact subjects, questions and allowed
    material. Required feedback remains evidence even when the selected candidate
    changes; it does not acquire authority over that new candidate.
    """
    if action not in {"research", "check", "study", "stop"}:
        raise ValueError("Select research, check, study or stop.")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("A research decision needs a reason and intended next work.")
    if not sources or len({r['resource'] for r in sources}) != len(sources):
        raise ValueError("Cite distinct retained sources for the decision.")
    if not set(required_sources) <= {r['resource'] for r in sources}:
        raise ValueError("Address every supplied required feedback source.")
    if action == 'study' and candidate is None:
        raise ValueError("A numerical study needs an explicitly selected candidate.")
    if action == 'check':
        if not checks:
            raise ValueError("Select the exact subject, question and material for checking.")
    elif checks:
        raise ValueError("Check requests accompany the check action.")
    if numerical_research is not None and action != 'study':
        raise ValueError("A numerical research question accompanies the study action.")
    if action == 'stop':
        if stop_kind not in {'pause', 'abandon_candidate', 'complete_episode'}:
            raise ValueError("Specify pause, abandon_candidate or complete_episode.")
        if stop_kind == 'abandon_candidate' and candidate is None:
            raise ValueError("Candidate abandonment needs its selected candidate.")
    for check in checks:
        if not check.get('subjects') or any(not isinstance(name, str) or not name.strip()
                                            for name in check['subjects']):
            raise ValueError("A check needs explicitly named subject materials.")
        if not isinstance(check['question'], str) or not check['question'].strip():
            raise ValueError("A check needs an explicit question.")
    return deepcopy({
        'operation': 'lattice_decision', 'action': action, 'reason': reason,
        'sources': sources,
        **({'candidate': candidate} if candidate is not None else {}),
        **({'checks': list(checks)} if checks else {}),
        **({'numerical_research': numerical_research} if numerical_research is not None else {}),
        **({'stop_kind': stop_kind} if action == 'stop' else {}),
        **({'ignored_inputs': ['stop_kind']} if action != 'stop' and stop_kind is not None else {}),
        'decision_authority': 'lattice_research_choice_not_a_scientific_verdict',
    })
