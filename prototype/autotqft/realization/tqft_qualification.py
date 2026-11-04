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
    if branch not in BRANCH_SUBJECTS:
        raise ValueError('Select state_sum, bosonic_modular or fermionic_anyon explicitly.')
    selected = report.get('interpretations', {}).get(branch)
    return {'branch': branch, 'report_status': report.get('status'),
            'subject': BRANCH_SUBJECTS[branch],
            'status': selected.get('status') if selected is not None else 'UNRESOLVED',
            'unitary': selected.get('unitary') if selected is not None else None,
            'reason': selected.get('reason') if selected is not None else report.get('reason')}
