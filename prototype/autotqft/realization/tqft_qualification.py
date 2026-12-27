"""Receive a derived category qualification without changing its mathematical subject.

The mathematical producer owns qualification. These readers check association
and expose its original report; serialization and a matching binding are not a
new proof, a property record, or evidence of microscopic realization.
"""

from copy import deepcopy
from functools import cached_property
from pathlib import Path

from autotqft.evidence.exact_json import loads_source_json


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
    report = read_bound_result(raw, category)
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
        return _subject(source)

    @cached_property
    def supplied(self):
        from autotqft.realization.lattice_task import supplied_target
        for name, kind in self.kinds.items():
            if kind == 'target':
                value = supplied_target(self.resources[name])
                return {'resource': name, 'target': value['target'], 'source': value['source'],
                        'physical_scope': value['physical_scope'], 'fields': sorted(value['predictions'])}
        return None

    def origin(self, name):
        """The task selects the original hypothesis. A reference may quote its exact bytes."""
        kind = self.kinds.get(name)
        if kind == "reference":
            kind = next((k for key, k in self.kinds.items()
                         if k in {"topological_qualification", "target"}
                         and self.resources[key] == self.resources[name]), kind)
        return kind

    def read(self, name, *, branch=None):
        """Resolve a computed result, a supplied physical target or a separate hypothesis."""
        kind = self.origin(name)
        if kind == "topological_qualification":
            report = _read_associated(self.resources[name], self.category)
            if "profile" in report and branch is not None:
                raise ValueError("A direct result has no qualification branch.")
            return report
        if kind not in {"target", "reference"}:
            raise ValueError("Select a computed TQFT result or an independent reference hypothesis.")
        report = loads_source_json(self.resources[name], allow_float=True)
        if not isinstance(report, dict):
            raise ValueError("An independent reference must specify its theoretical prediction.")
        return report

    @cached_property
    def _index(self):
        return _prediction_index(self) if "topological_qualification" in self.kinds.values() else {}

    def index(self):
        return deepcopy(self._index)


def prediction_index(kinds, resources):
    """One-shot lookup outside a running session."""
    return PredictionSources(kinds, resources).index()


def _prediction_index(sources):
    from autotqft.evidence.tqft import report_index
    from autotqft.verification.qualification import observable_index

    index = {}
    for name, kind in sources.kinds.items():
        if kind != "topological_qualification":
            continue
        original = _read_associated(sources.resources[name], sources.category)
        if "profile" not in original:
            index[name] = report_index(original)
            continue
        if "profile" in original:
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


def _subject(category):
    subject = (category["construction_context"]["subject"] if "construction_context" in category
               else category["retained_result"]["body"]["artifacts"]["complete_presentation"])
    return {"retained_result_reference": category["retained_result_reference"],
            "complete_presentation_reference": subject}


def _read_associated(raw, subject, *, note=False):
    """Check the declared subject once. Notes without a binding remain ordinary context."""
    try:
        report = loads_source_json(raw, allow_float=True)
    except ValueError:
        if note:
            return
        raise
    if note and (not isinstance(report, dict) or subject.keys().isdisjoint(report)):
        return
    if not isinstance(report, dict) or any(report.get(k) != v for k, v in subject.items()):
        raise ValueError("The result belongs to a different category input.")
    if not note:
        return report


def read_bound_result(raw, category, *, note=False):
    return _read_associated(raw, _subject(category), note=note)


def select_branch(report, branch):
    """Expose a caller-selected branch; do not choose a replacement target."""
    if branch == 'spin_torus':
        from autotqft.evidence.tqft import selected_fermion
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
