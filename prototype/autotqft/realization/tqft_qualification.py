"""Receive a derived category qualification without changing its mathematical subject.

The mathematical producer owns qualification. These readers check association
and expose its original report; serialization and a matching binding are not a
new proof, a property record, or evidence of microscopic realization.
"""

from copy import deepcopy
from functools import cached_property
from pathlib import Path

from autotqft.evidence.exact_json import loads_source_json, reject_floats


BRANCH_SUBJECTS = {
    'state_sum': 'Drinfeld_center_of_input',
    'bosonic_modular': 'given_braiding',
    'fermionic_anyon': 'given_braiding',
}


def worker_report(path, category):
    """Reopen the exact report selected from a theory run, never a pasted summary."""
    from autotqft.evidence.files import read_regular
    from autotqft.search.candidate import resolve_file
    from autotqft.search.programs.retained import read_qualification

    path = Path(path).absolute()
    if path.parent.name != "tqft" or not path.stem.isascii() or not path.stem.isdecimal():
        raise ValueError("Select a theory run's tqft/NNNN.json report.")
    ordinal = int(path.stem)
    if ordinal < 1 or path.name != f"{ordinal:04d}.json":
        raise ValueError("Select the original TQFT report name.")
    root = path.parent.parent
    ledger = loads_source_json(read_regular(Path(resolve_file(root, "worker/ledger.json"))), allow_float=True)
    reports = ledger.get("tqft_reports")
    if not isinstance(reports, list) or len(reports) < ordinal or not isinstance(reports[ordinal-1], dict):
        raise ValueError("No such TQFT report in the selected run.")
    entry = reports[ordinal-1]
    raw = read_qualification(root, entry, ordinal)
    report = check_qualification(raw, category)
    if (entry.get("result_id") != report["retained_result_reference"]["artifact_id"] or
            entry.get("extension_id") != report.get("extension_result_reference", {}).get("artifact_id") or
            any(entry.get(key) != report[key] for key in ("scope", "status"))):
        raise ValueError("TQFT report association differs from the selected occurrence.")
    name = "spin.json" if report["scope"] == "selected_spin_torus" else "qualification.json"
    return name, "topological_qualification", raw


class PredictionSources:
    """Read the fixed inputs of one task. Retain only category bindings and navigation metadata."""

    def __init__(self, kinds, resources):
        self.kinds = dict(kinds)
        self.resources = resources

    @cached_property
    def category(self):
        key = next((name for name, kind in self.kinds.items() if kind == "category"), None)
        if key is None:
            raise ValueError("No original category is bound to this task.")
        source = loads_source_json(self.resources[key], allow_float=True)
        subject = (source["construction_context"]["subject"] if "construction_context" in source
                   else source["retained_result"]["body"]["artifacts"]["complete_presentation"])
        return {"retained_result_reference": source["retained_result_reference"],
                "construction_context": {"subject": subject},
                "presentation_summary": source.get("presentation_summary", {}),
                "complete_presentation": {k: v for k, v in source.get("complete_presentation", {}).items()
                                          if k in ("labels", "unit")},
                "mathematical_properties": {"reference": source.get("mathematical_properties", {}).get("reference")}}

    def bound_report(self, name):
        """Check the original report against the selected task subject."""
        from autotqft.realization.tqft_interpretation import check_supplied_interpretation

        kind, raw = self.kinds.get(name), self.resources[name]
        if kind == "physical_interpretation":
            if not raw.lstrip().startswith(b"{"):
                raise ValueError("Select a structured interpretation.")
            return check_supplied_interpretation(raw, self.category)
        if kind == "topological_qualification":
            return check_qualification(raw, self.category)
        raise ValueError("Select a report for the original category.")

    def read(self, name, *, branch=None):
        """Resolve the prediction for a comparison or its replay."""
        kind = self.kinds.get(name)
        if kind == "physical_interpretation" and branch is not None:
            raise ValueError("Select a supplied interpretation without a qualification branch.")
        if kind == "topological_qualification" and branch is None:
            raise ValueError("Select the original qualification branch explicitly.")
        if kind != "reference":
            return self.bound_report(name)
        # An alternative may describe a different category. An explicit
        # qualification branch still requires the original bound report.
        raw = self.resources[name]
        if branch is not None:
            return check_qualification(raw, self.category)
        original = loads_source_json(raw, allow_float=True)
        if (not isinstance(original, dict) or not original.get("complete_presentation_reference")
                or not original.get("retained_result_reference")):
            raise ValueError("An independent prediction must retain its category association.")
        from autotqft.verification.qualification import GENERAL_PROFILE
        if original.get('profile') == GENERAL_PROFILE:
            from autotqft.realization.tqft_interpretation import check_supplied_interpretation, check_braiding_subject
            if original['retained_result_reference'] == self.category['retained_result_reference']:
                return check_supplied_interpretation(raw, self.category)
            if original['complete_presentation_reference'] == self.category['construction_context']['subject']:
                # A different proof of the same presentation has the same braiding scope.
                check_braiding_subject(self.category, original)
        return original

    @cached_property
    def _index(self):
        return _prediction_index(self)

    def index(self):
        return deepcopy(self._index)


def prediction_index(kinds, resources):
    """One-shot lookup outside a running session."""
    return PredictionSources(kinds, resources).index()


def _prediction_index(sources):
    from autotqft.evidence.tqft import report_index
    from autotqft.verification.qualification import GENERAL_PROFILE, observable_index

    index = {}
    for name, kind in sources.kinds.items():
        if kind not in ("topological_qualification", "physical_interpretation"):
            continue
        if kind == "topological_qualification":
            index[name] = report_index(sources.bound_report(name))
            continue
        # Research notes remain readable, but only bound interpretations
        # can supply predictions for the selected category.
        try:
            original = sources.bound_report(name)
        except ValueError:
            continue
        if original["profile"] == GENERAL_PROFILE:
            view = {key: original.get(key) for key in ("profile", "status", "reason")}
            data = original.get("derived_data")
            if original["status"] == "interpreted" and isinstance(data, dict):
                view.update(data_path=["derived_data"], fields=sorted(data),
                            physical_scope=original.get("physical_scope"))
                scope = original.get("physical_scope")
                if isinstance(scope, dict) and scope.get("basis") in ("fermion_orbits", "simple_objects"):
                    view["observables"] = observable_index(data, ["derived_data"], basis=scope["basis"],
                                                           s_convention=scope.get("S"))
                if isinstance(data.get("reduced"), dict):
                    view.update(reduced_path=["derived_data", "reduced"], reduced_fields=sorted(data["reduced"]))
            index[name] = view
    return index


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
        from autotqft.evidence.tqft import selected_fermion
        selected_fermion(report)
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
            from autotqft.verification.qualification import check_spin_report
            check_spin_report(report, embedding.values())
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
            data = branch['data']
            presentation = category['complete_presentation']
            if name != 'state_sum' and isinstance(data, dict) and 'labels' in data and (
                    data['labels'] != presentation['labels'] or data.get('unit') != presentation['unit']):
                raise ValueError('Qualification coordinates differ from the selected complete presentation.')
    return report


def select_branch(report, branch):
    """Expose a caller-selected branch; do not choose a replacement target."""
    if branch == 'spin_torus':
        from autotqft.evidence.tqft import selected_fermion
        from autotqft.verification.qualification import check_spin_report
        if report.get('scope') != 'selected_spin_torus':
            raise ValueError('spin_torus selects an original supplied spin-refinement report.')
        available = report.get('status') == 'evaluated' and isinstance(report.get('data'), dict)
        if available:
            check_spin_report(report, report['embedding'].values() if 'embedding' in report else None)
        return {'branch': branch, 'report_status': report.get('status'),
                'subject': 'selected_modular_extension_of_given_braiding',
                # Preserve the producer's report disposition. Individual maps
                # keep their own PROVED/UNRESOLVED status; no aggregate proof
                # label is manufactured from an evaluated report.
                'status': report.get('status'),
                'unitary': True if available else None,
                'extension_unitarizable': report.get('extension_unitarizable'),
                'reason': report.get('reason'),
                'mapping_class_actions_complete': report.get('data', {}).get('mapping_class_actions_complete')
                    if available else False,
                'extension_result_reference': report.get('extension_result_reference'),
                'extension_presentation_reference': report.get('extension_presentation_reference'),
                'requested_fermion': selected_fermion(report), 'embedding': report.get('embedding')}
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
