"""Receive a derived category qualification without changing its mathematical subject.

The mathematical producer owns qualification. These readers check association
and expose its original report; serialization and a matching binding are not a
new proof, a property record, or evidence of microscopic realization.
"""

from autotqft.evidence.exact_json import loads_source_json, reject_floats


BRANCH_SUBJECTS = {
    'state_sum': 'Drinfeld_center_of_input',
    'bosonic_modular': 'given_braiding',
    'fermionic_anyon': 'given_braiding',
}


def check_qualification(raw, category):
    """Check a selected original report's scope/bindings, without native work.

    Keep all derived data, chosen structures, reasons and operational nonresults.
    This does not authenticate an independently edited mathematical assertion.
    Task/material owners retain the original bytes and their recorded bindings.
    """
    report = loads_source_json(raw, allow_float=True)
    subject = category['construction_context']['subject']
    if (not isinstance(report, dict) or
            report.get('retained_result_reference') != category['retained_result_reference'] or
            report.get('complete_presentation_reference') != subject):
        raise ValueError('Qualification must bind the selected original category and presentation.')
    if report.get('scope') == 'selected_spin_torus':
        from autotqft.evidence.reference import validate
        if category['presentation_summary']['completeness'] != 'complete_N_F_R':
            raise ValueError('A selected spin refinement needs the original complete N/F/R parent.')
        # These are the producer's original associations, not new category
        # verification. In particular, never reconstruct an extension on read.
        for key in ('extension_result_reference', 'extension_presentation_reference'):
            validate(report.get(key))
        if 'extension_metric_property_reference' in report:
            validate(report['extension_metric_property_reference'])
        embedding = report.get('embedding')
        labels = category['complete_presentation']['labels']
        if (not isinstance(embedding, dict) or set(embedding) != set(labels) or
                any(not isinstance(value, str) or not value for value in embedding.values()) or
                len(set(embedding.values())) != len(labels) or
                not isinstance(report.get('embedding_convention'), str)):
            raise ValueError('Retain the supplied complete parent embedding and its convention.')
        if report.get('status') == 'unresolved':
            if report.get('data') is not None or not isinstance(report.get('reason'), str):
                raise ValueError('A spin-refinement nonresult retains its reason and no predictions.')
        elif report.get('status') == 'evaluated' and isinstance(report.get('data'), dict):
            reject_floats(report['data'])
        else:
            raise ValueError('Expected the original selected genus-one spin qualification.')
        return report
    scope = ('fixed_NF_and_given_braiding' if
             category['presentation_summary']['completeness'] == 'complete_N_F_R' else 'fixed_NF')
    if report.get('scope') != scope:
        raise ValueError('Qualification scope differs from the selected complete NF/NFR input.')
    if 'metric_property_reference' in report and report['metric_property_reference'] != (
            category.get('mathematical_properties', {}).get('reference')):
        raise ValueError('Qualification requires its selected original metric property evidence.')
    branches = report.get('interpretations')
    if report.get('status') == 'unresolved':
        if branches != {} or not isinstance(report.get('reason'), str):
            raise ValueError('Operational qualification nonresults retain their reason and no predictions.')
        return report
    if report.get('status') != 'evaluated' or not isinstance(branches, dict) or set(branches) != set(BRANCH_SUBJECTS):
        raise ValueError('Expected the original category-level qualification report.')
    for name, branch in branches.items():
        if (not isinstance(branch, dict) or branch.get('subject') != BRANCH_SUBJECTS[name] or
                branch.get('status') not in {'PROVED', 'DISPROVED', 'UNRESOLVED'} or
                not isinstance(branch.get('reason'), str)):
            raise ValueError('Qualification branches preserve their original subject and scoped conclusion.')
        if branch.get('data') is not None:
            reject_floats(branch['data'])
    return report


def select_branch(report, branch):
    """Expose a caller-selected branch; do not choose a replacement target."""
    if branch == 'spin_torus':
        if report.get('scope') != 'selected_spin_torus':
            raise ValueError('spin_torus selects an original supplied spin-refinement report.')
        available = report.get('status') == 'evaluated' and isinstance(report.get('data'), dict)
        return {'branch': branch, 'report_status': report.get('status'),
                'subject': 'selected_modular_extension_of_given_braiding',
                # Preserve the producer's report disposition. Individual maps
                # keep their own PROVED/UNRESOLVED status; no aggregate proof
                # label is manufactured from an evaluated report.
                'status': report.get('status'),
                'unitary': True if available else None,
                'reason': report.get('reason'),
                'mapping_class_actions_complete': report.get('data', {}).get('mapping_class_actions_complete')
                    if available else False,
                'extension_result_reference': report.get('extension_result_reference'),
                'extension_presentation_reference': report.get('extension_presentation_reference'),
                'embedding': report.get('embedding')}
    if report.get('scope') == 'selected_spin_torus':
        raise ValueError('Select spin_torus for a selected spin-refinement report.')
    if branch not in BRANCH_SUBJECTS:
        raise ValueError('Select state_sum, bosonic_modular, fermionic_anyon or spin_torus explicitly.')
    selected = report.get('interpretations', {}).get(branch)
    return {'branch': branch, 'report_status': report.get('status'),
            'subject': BRANCH_SUBJECTS[branch],
            'status': selected.get('status') if selected is not None else 'UNRESOLVED',
            'unitary': selected.get('unitary') if selected is not None else None,
            'reason': selected.get('reason') if selected is not None else report.get('reason')}
