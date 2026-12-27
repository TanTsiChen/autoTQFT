"""Target-aware comparison of frozen numerical results, with no execution tool."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
import json
import math
import re
from pathlib import Path
from autotqft.lattice import materials

import jsonschema

from autotqft.backends import exact_algebraic
from autotqft.realization.lattice_task import (
    JSON_SELECTION, JSON_SELECTIONS, JSON_KEYS, binding, json_text, read_task, target_name, text_page)
from autotqft.realization.research_question import TARGET_FIELDS


TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
REFS = {"type": "array", "items": TEXT, "minItems": 1, "uniqueItems": True}
REGISTERED_ANALYSES = {**REFS, "description":
    "Frozen numerical size/sector analysis IDs from describe.registered_analysis_resources, including history. "
    "Omit if unused. Other observations belong in evidence_resources. Selection does not establish prospective registration or independence."}
MODULAR_CORRESPONDENCE = {"type": "object", "properties": {
    "target_indices": {"type": "array", "minItems": 1, "uniqueItems": True,
                       "items": {"type": "integer", "minimum": 0},
                       "description": "Target label index for each measured column; one joint correspondence for S, twists and dimensions."},
    "s_direction": {"type": "string", "enum": ["forward", "inverse"]},
    "twist_direction": {"type": "string", "enum": ["forward", "inverse"]},
    "reason": TEXT}, "required": ["target_indices", "reason"], "additionalProperties": False,
    "description": "An explicit interpretation hypothesis, not an inferred anyon identification. Directions relate measured generators to the prediction; omit unresolved directions. No label or chirality fitting is performed."}

FERMION_ORBIT_CORRESPONDENCE = {
    "type": "object", "properties": {
        # Original category labels are opaque nonempty strings, not explanatory prose.
        "representatives": {"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 1, "uniqueItems": True,
            "description": "One original target label from each fermion orbit, in measured order. Either representative of an orbit is allowed; this is a supplied correspondence, not label identification."},
        "basis": {**TEXT, "description": "Explain the proposed physical basis, orbit labels and vacuum correspondence. The comparer does not establish this hypothesis."},
        "s": {"type": "object", "properties": {
            "direction": {"type": "string", "enum": ["forward", "inverse"]},
            "normalization": {"type": "string", "enum": ["unitary_fermion_orbits", "normalized_super_modular_parent"]},
            "physical_interpretation": {**TEXT, "description": "Explain the measured cycles/operation, spin/parity conditions and phase convention independently of agreement with the prediction. Omit this entire s block if unresolved."}},
            "required": ["direction", "normalization", "physical_interpretation"], "additionalProperties": False},
        "twist_squares": {"type": "object", "properties": {
            "direction": {"type": "string", "enum": ["forward", "inverse"]},
            "physical_interpretation": {**TEXT, "description": "Explain why these are vacuum-relative squared twists, with the physical operation, spin-sector maps and framing treatment. Raw overlap phases do not establish this. Omit this block if unresolved."}},
            "required": ["direction", "physical_interpretation"], "additionalProperties": False}},
    "required": ["representatives", "basis"], "additionalProperties": False}

SPIN_SURFACE = {'type': 'object', 'properties': {
    'sector': {'type': 'string', 'enum': ['00', '01', '10', '11']},
    'parity': {'type': 'string', 'enum': ['even', 'odd', 'total']},
    'even_product_eigenvalue': {'type': 'integer', 'enum': [-1, 1],
        'description': 'For a single conserved product grading, declare the eigenvalue assigned to even fermion parity.'},
    'physical_interpretation': TEXT},
    'required': ['sector', 'parity', 'physical_interpretation'], 'additionalProperties': False}
SPIN_MAP_CORRESPONDENCE = {'type': 'object', 'properties': {
    'operation': {'type': 'string', 'enum': ['S', 'T']}, 'direction': {'type': 'string', 'enum': ['forward', 'inverse']},
    'source_sector': {'type': 'string', 'enum': ['00', '01', '10', '11']},
    'target_sector': {'type': 'string', 'enum': ['00', '01', '10', '11']},
    'parity': {'type': 'string', 'enum': ['even', 'odd']},
    'source_indices': {**MODULAR_CORRESPONDENCE['properties']['target_indices'],
        'description': 'Original source-basis index for each measured input column, in the declared direction.'},
    'target_indices': {**MODULAR_CORRESPONDENCE['properties']['target_indices'],
        'description': 'Original target-basis index for each measured output row, in the declared direction.'},
    'coordinates': {'type': 'string', 'const': 'original_producer_bases'}, 'physical_interpretation': TEXT},
    'required': ['operation', 'direction', 'source_sector', 'target_sector', 'parity',
                 'source_indices', 'target_indices', 'coordinates', 'physical_interpretation'],
    'additionalProperties': False}
SPIN_PERIODS = (1, 0.5)
SPIN_RESIDUE_CORRESPONDENCE = {'type': 'object', 'properties': {
    'target_indices': {**MODULAR_CORRESPONDENCE['properties']['target_indices'],
        'description': 'Original object or orbit index for each measured spin residue.'},
    'period': {'type': 'number', 'enum': list(SPIN_PERIODS)}, 'direction': {'type': 'string', 'enum': ['forward', 'inverse']},
    'physical_interpretation': TEXT},
    'required': ['target_indices', 'period', 'direction', 'physical_interpretation'],
    'additionalProperties': False}
CHARGE_CONVENTIONS = {
    'congruence_mod_8': ('chiral_central_charge_mod_8', 8),
    'congruence_mod_half': ('chiral_central_charge_mod_half', 0.5),
    'absolute': ('absolute_chiral_central_charge', None)}
CENTRAL_CHARGE_CORRESPONDENCE = {'type': 'object', 'properties': {
    'meaning': {'type': 'string', 'enum': list(CHARGE_CONVENTIONS)},
    'orientation': {'type': 'string', 'enum': ['forward', 'reversed']}, 'physical_interpretation': TEXT},
    'required': ['meaning', 'orientation', 'physical_interpretation'], 'additionalProperties': False}
SELECTED_QUANTITIES = {
    'fermion_orbit_data': FERMION_ORBIT_CORRESPONDENCE,
    'spin_mapping_class': SPIN_MAP_CORRESPONDENCE,
    'topological_spins': SPIN_RESIDUE_CORRESPONDENCE,
    'chiral_central_charge': CENTRAL_CHARGE_CORRESPONDENCE}


def _omit_empty(params):
    """Drop null/empty optional values at the top level and inside list entries."""
    def clean(mapping):
        return {key: value for key, value in mapping.items() if value not in (None, "", [])}
    cleaned = clean(params) if isinstance(params, dict) else params
    if isinstance(cleaned, dict):
        for key, value in list(cleaned.items()):
            if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
                cleaned[key] = [clean(item) for item in value]
    return cleaned


def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": properties or {},
                  "required": list(required), "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import AUTHORITY, WorkerRefused
            # A model that fills every advertised field sends null, empty strings and
            # empty lists for optional parameters; those mean "omitted". The first
            # validation message is returned so the caller can correct its arguments.
            params = _omit_empty(params)
            error = next(jsonschema.Draft202012Validator(schema).iter_errors(params), None)
            if error is not None:
                raise WorkerRefused("invalid_request", "Invalid comparison arguments: " +
                                    ("/".join(str(p) for p in error.absolute_path) or "<root>") + ": " + error.message[:240])
            try:
                return {"authority": AUTHORITY, **function(params, worker.comparison_session)}
            except (ValueError, KeyError) as exc:
                raise WorkerRefused("invalid_request", str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", "Comparison artifact operation failed.") from exc
        call.parameters, call.__doc__ = schema, function.__doc__
        return call
    return decorate


class Session:
    def __init__(self, run_root, task_root, *, products=None):
        if not run_root or not task_root:
            raise ValueError("A fresh comparison session and prepared inputs are required.")
        manifest, inputs, raw_manifest = read_task(task_root, role="target_comparison")
        index = json.loads(inputs["handoff.json"])
        if (index["category_binding"] != binding(inputs[target_name(inputs)]) or
                index["model_binding"] != binding(inputs["proposal-model.json"])):
            raise ValueError("Comparison target/model does not match its handoff.")
        for ref in index["numerical_resources"].values():
            if binding(inputs[ref["name"]]) != {k: ref[k] for k in ("sha256", "byte_count")}:
                raise ValueError("Comparison numerical resource differs from its handoff.")
        analysis_ref = index["numerical"]["analysis"]
        analysis_name = index["numerical_resources"][analysis_ref["resource"]]["name"]
        if binding(inputs[analysis_name]) != {k: analysis_ref[k] for k in ("sha256", "byte_count")}:
            raise ValueError("Comparison initial analysis binding differs.")
        self.root = Path(run_root) / "comparison"
        self.root.mkdir(exist_ok=False)
        self.products = materials.product_root(run_root, "comparison", products)
        self.resources = materials.Files()
        self.kinds = {"inputs/" + e["name"]: e["kind"] for e in manifest["files"]}
        for name in inputs:
            self.store("inputs/" + name, inputs.selected(name))
        self.store("inputs/inputs.json", raw_manifest)
        self.index = index
        from autotqft.realization.tqft_qualification import PredictionSources
        self.predictions = PredictionSources(self.kinds, self.resources)
        self.inputs = {"inputs/" + e["name"]: e for e in manifest["files"]}
        self.ledger = {"input_binding": binding(raw_manifest), "assessment": None, "quantity_comparisons": []}

    def store(self, key, raw):
        original = materials.retain(self.products, key, raw)
        materials.retain(self.root, key, original)
        self.resources.add(key, original)
        return {"resource": key, **binding(original.raw)}


def analysis_resources(session):
    """Expose original current/historical analysis records without rerunning or upgrading them."""
    from autotqft.realization.numerical_program import experiment_reference
    mapping = session.index['numerical_resources']
    studies = [('current', session.index['numerical'])]
    if 'inputs/history.json' in mapping:
        history = json.loads(session.resources['inputs/'+mapping['inputs/history.json']['name']])
        studies.extend(('history/s%04d' % ordinal, old)
                       for ordinal, old in enumerate(history['studies'], 1))
    result = []
    for study, original in studies:
        for kind in ('size_analyses', 'sector_analyses'):
            for ref in original.get(kind, []):
                scoped = ref if study == 'current' else experiment_reference(study+'/', ref)
                key = 'inputs/'+mapping[scoped['resource']]['name']
                result.append({'resource': key, 'study': study, 'kind': kind, **binding(session.resources[key])})
    return result


@verb()
def describe(params, session):
    """List target, proposal and frozen numerical resources; expose no numerical execution tools."""
    from autotqft.realization.lattice_task import resource_description
    return {"role": "target_aware_comparison", "resources": [
        resource_description(key, raw, session.inputs, session.kinds.get(key, "comparison_record"))
        for key, raw in session.resources.items()],
        "tqft_predictions": session.predictions.index(),
        "supplied_target": deepcopy(session.predictions.supplied),
        "assessment_frozen": session.ledger["assessment"] is not None,
        "registered_analysis_resources": analysis_resources(session),
        "attempts": deepcopy(session.index["numerical"]["attempts"]),
        "limits": "Frozen evidence and deterministic finite-quantity comparisons; no raw-state estimator, numerical execution, upstream writes or phase admission."}


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": {"type": "integer", "minimum": 1}, "keys_only": JSON_KEYS, "json_path": JSON_SELECTION,
       "json_paths": JSON_SELECTIONS}, ("resource",))
def read(params, session):
    """Read bound text or selected JSON keys/indices in pages; never follow file paths or references.

    json_path selects exact object keys and array indices using the shared
    research reader. The complete original bytes and their binding are retained.
    """
    key = params["resource"]
    if key not in session.resources:
        raise ValueError("Unknown resource; use describe.")
    raw = session.resources[key]
    if key.endswith(".pdf"):
        raise ValueError("PDF source bytes are retained; read the accompanying extracted text.")
    return {"resource": key, **text_page(raw, params, default_characters=8000, max_characters=8000)}


def prefix_comparison_view(observation, numerical_summary):
    """Read old dense catalogues through their bound complete-spectrum evidence.

    Existing gap assessments remain authoritative for their original scope.
    A derived read view does not rewrite evidence or invent a screening policy.
    """
    rows = observation.get("prefixes", [])
    if (not rows or any("gap_assessment" in row for row in rows) or
            numerical_summary is None or numerical_summary.get("method") !=
            "numpy.linalg.eigh_complete_dense_reference"):
        return observation
    from autotqft.realization.spectral_window import complete_spectrum_prefixes
    derived = complete_spectrum_prefixes(numerical_summary)["prefixes"]
    if len(rows) != len(derived) or any(
            {key: row[key] for key in expected if key != "gap_assessment" and key in row} !=
            {key: value for key, value in expected.items() if key != "gap_assessment"}
            for row, expected in zip(rows, derived)):
        raise ValueError("Retained prefix catalogue does not match its complete spectrum.")
    return {**deepcopy(observation), "prefixes": [
        {**deepcopy(row), "gap_assessment": expected["gap_assessment"]}
        for row, expected in zip(rows, derived)],
        "gap_assessment_source": "derived_from_bound_complete_spectrum_summary"}


def _whole_space_union(observation):
    sector = observation.get('sector', {})
    dimension = sector.get('physical_full_dimension')
    return (observation.get('prefix_basis') == 'compared_sector_union' and
            type(dimension) is int and dimension > 0 and
            sector.get('scoped_dimension') == dimension)


def full_space_spectral_scope(observation):
    """Separate a union's physical denominator from its per-prefix coverage."""
    if 'sector' not in observation:
        return (observation.get('prefix_basis') not in ('complete_selected_sector', 'compared_sector_union')
                and observation.get('coverage_scope') != 'explicit_selected_sector')
    return _whole_space_union(observation) and observation['sector'].get('parity', 'total') == 'total'


def _spectral_scope_issue(observation, parity, even_product_eigenvalue=None):
    """Require the spectrum of the whole requested space, before testing any prefix."""
    if parity == 'total':
        return None if full_space_spectral_scope(observation) else 'global_sector_ordering_unavailable'
    sector = observation.get('sector', {})
    if not sector or _whole_space_union(observation):
        return 'parity_unresolved'
    observed = sector.get('parity')
    selection = sector.get('selection')
    if selection is not None:
        # A charge at a fixed momentum, or at a second fixed charge, is
        # only part of the parity space. A product symmetry alone does not
        # establish how to identify its eigenvalues with fermion parity.
        charges, label = selection.get('charges', []), selection.get('label', [])
        if (set(selection) != {'charges', 'label'} or len(charges) != 1
                or charges[0].get('kind') != 'product' or len(label) != 1 or label[0] not in (-1, 1)):
            return 'parity_unresolved'
        if even_product_eigenvalue is not None:
            assigned = 'even' if label[0] == even_product_eigenvalue else 'odd'
            if observed is not None and observed != assigned:
                return 'parity_mismatch'
            observed = assigned
    if observed not in ('even', 'odd'):
        return 'parity_unresolved'
    if observed != parity:
        return 'parity_mismatch'
    return None


def _has_gap_estimate(interval):
    return (isinstance(interval, (list, tuple)) and len(interval) == 2
            and all(type(x) in (int, float) and math.isfinite(x) for x in interval)
            and interval[0] <= interval[1])


def _original_spectral_hypothesis(value, plan, resources):
    """Recover a finite-prefix claim from its bound spectrum, including older comparisons."""
    prefix = '' if plan is None else plan + ':'
    dependencies = value.get('data_dependencies', {})
    keys = [prefix + name for name in ('prefixes', 'sector_analysis') if prefix + name in dependencies]
    if len(keys) != 1 or not resources:
        return None
    def read(reference):
        observation = value.get('observation', {})
        source = observation.get('resource') if observation.get('sha256') == reference.get('sha256') else None
        if source not in resources:
            handoff = json.loads(resources.get('inputs/handoff.json', b'{}'))
            entry = handoff.get('numerical_resources', {}).get(reference.get('resource'), {})
            source = 'inputs/' + entry.get('name', '')
        if source not in resources or binding(resources[source]) != {
                k: reference.get(k) for k in ('sha256', 'byte_count')}:
            return None
        return json.loads(resources[source])

    key = keys[0]
    spectrum = read(dependencies[key])
    if spectrum is None:
        return None
    if key.endswith('sector_analysis'):
        from autotqft.realization.conserved_sectors import spectral_screen
        spectrum = spectral_screen(spectrum['result'])
        if prefix + 'plan' in dependencies and spectrum['sector'].get('charge_label') is not None:
            request = read(dependencies[prefix + 'plan'])
            if request is None:
                return None
            spectrum['sector']['selection'] = {'charges': request['sector']['charges'],
                                                'label': spectrum['sector']['charge_label']}
    elif prefix + 'summary' in dependencies:
        spectrum = prefix_comparison_view(spectrum, read(dependencies[prefix + 'summary']))
    surface = value.get('request', {}).get('spin_surface') or value.get('spin_surface') or {}
    return spectral_hypothesis(value['predicted_dimension'], spectrum,
        geometry_supported=value.get('geometry_supported', True),
        parity=surface.get('parity', 'total'),
        even_product_eigenvalue=surface.get('even_product_eigenvalue'))


def _dimension_evidence(value, resources=None):
    """Supported finite prefixes, by instance. Recheck retained records before discrimination."""
    q = value.get('predicted_dimension')
    if type(q) is not int or q <= 0:
        return {}
    surface = value.get('request', {}).get('spin_surface') or value.get('spin_surface') or {}
    parity = surface.get('parity', 'total')
    if value.get('geometry_supported') is False or (
            parity == 'total' and value.get('global_sector_ordering_available') is False):
        return {}
    supported = {}
    for point in value.get('hypothesis_series', [value]):
        plan = point.get('plan')
        if 'hypothesis_series' in value and (not isinstance(plan, str) or not plan):
            continue
        analysis = point.get('hypothesis_analysis')
        if (isinstance(analysis, dict) and 'ordered_prefix_supported' not in analysis
                and analysis.get('status') == 'finite_spectral_estimates_available'):
            analysis = _original_spectral_hypothesis(value, plan, resources)
        if (not isinstance(analysis, dict) or analysis.get('q') != q or
                analysis.get('status') != 'finite_spectral_estimates_available' or
                analysis.get('ordered_prefix_supported') is not True or
                not _has_gap_estimate(analysis.get('gap_interval_estimate')) or
                _spectral_scope_issue(analysis, parity, surface.get('even_product_eigenvalue'))):
            continue
        supported[plan] = q
    return supported


def _dimension_comparison(value):
    """Keep theory and every diagnostic, including when no measured prefix tests the prediction."""
    if value.get('status') != 'prediction_unavailable':
        value['status'] = 'compared' if _dimension_evidence(value) else 'observation_unavailable'
    return value


def _entropy_evidence(value):
    """Only states with a finite subtraction can test the predicted vacuum-disk offset."""
    def finite(v):
        return type(v) in (int, float) and math.isfinite(v)

    expected = value.get("predicted_gamma_nats")
    if not finite(expected):
        return {}
    return {row["state_index"]: expected for row in value.get("states", [])
            if finite(row.get("observed_gamma_nats")) and finite(row.get("difference_nats"))}


def spectral_hypothesis(q, observation, *, geometry_supported, parity='total', even_product_eigenvalue=None):
    """Describe a proposed multiplicity on frozen spectra, independently of probe allocation.

    A target supplies a question, not ordered-index coverage or a ground-space
    identification. Returned gaps and supported finite estimates stay distinct.
    """
    rows = [row for row in observation.get("prefixes", []) if row["q"] == q]
    if len(rows) > 1:
        raise ValueError("A frozen spectrum repeats the requested prefix.")
    row = rows[0] if rows else {}
    gap = row.get("gap_assessment", {})
    interval = gap.get("gap_interval_estimate")
    ordered = gap.get("spectral_prefix_supported") is True
    scope_issue = _spectral_scope_issue(observation, parity, even_product_eigenvalue)
    if scope_issue:
        # Retain the original catalogue but do not label its gaps as
        # estimates for a different physical space.
        row, gap, interval, ordered = {}, {}, None, False
    status = ("geometry_unsupported" if not geometry_supported else
              "zero_dimension_has_no_spectral_prefix" if q == 0 else
              scope_issue if scope_issue else
              "prefix_not_returned" if not rows or row.get('evidence') == 'insufficient_returned_levels' else
              "ordered_spectrum_unresolved" if not ordered else
              "exterior_gap_unavailable" if not _has_gap_estimate(interval) else
              "finite_spectral_estimates_available")
    return {"q": q, "status": status, "ordered_prefix_supported": ordered,
            **{key: deepcopy(observation[key]) for key in ('sector', 'prefix_basis', 'coverage', 'coverage_scope')
               if key in observation},
            **({"gap_assessment_source": observation["gap_assessment_source"]}
               if "gap_assessment_source" in observation else {}),
            "blind_screen_candidate": (q in observation["candidate_q"]
                                       if not scope_issue and observation.get("candidate_q") is not None else None),
            "returned_internal_splitting": row.get("splitting", gap.get("returned_splitting")),
            "returned_exterior_gap": row.get("exterior_gap", gap.get("returned_exterior_gap")),
            "splitting_interval_estimate": deepcopy(gap.get("splitting_interval_estimate")),
            "gap_interval_estimate": deepcopy(interval),
            "finite_gap_resolved": status == "finite_spectral_estimates_available" and interval[0] > 0,
            "subspace_supported": gap.get("subspace_supported") is True,
            "ground_state_degeneracy": None, "bulk_gap": None,
            "scope": "Hypothesis-conditioned finite spectral description. Probe allocation is not a test of this multiplicity; neither a positive finite gap nor the proposed count identifies a physical ground manifold or a phase."}


def fermion_orbit_comparison(prediction, *, s=None, twist_squares=None,
                             correspondence=None, tolerance=None, qualification_branch=None):
    """Compare ordinary arrays with original qualified super-modular orbit data.

    Supply the output of the retained-category interpretation owner, after its
    original category association has been checked. This operation compares
    requested finite quantities; it does not verify a category or measurement.
    ``s`` is a square array; ``twist_squares`` is a vector already interpreted
    as vacuum-relative squared twists. Both use the same measured label order.
    Either quantity may be omitted, without loading the other prediction.

    ``correspondence`` follows FERMION_ORBIT_CORRESPONDENCE: representatives are
    original object labels, one per fermion orbit, in measured order. ``basis``
    records the proposed orbit/vacuum identification. Each optional observable
    block supplies its direction and physical interpretation; S also supplies
    its normalization. Missing blocks remain unresolved. Text records a supplied
    physical hypothesis, not proof of its premises. Keep the original evidence.

    Use the producer's normalized orbit S. A representative block
    of the normalized full super-modular parent instead has a factor 1/sqrt(2).
    This is not normalization relative to a modular extension. Predictions are
    expressed in the declared convention; measured arrays are never rescaled,
    rephased, permuted, repaired or squared. In particular, this operation does
    not turn a same-sized raw action into a twist across unknown spin sectors.

    Make separate calls for retained physical/label hypotheses and preserve all
    of their results. There is no search, ranking, preferred vacuum, automatic
    phase acceptance, ground-space count, TEE or full-spin-TQFT inference.
    """
    import numpy as np
    from autotqft.numerical.precision import double_array
    from autotqft.realization.observables import matrix_record

    if correspondence is not None:
        error = next(jsonschema.Draft202012Validator(FERMION_ORBIT_CORRESPONDENCE)
                     .iter_errors(correspondence), None)
        if error is not None:
            raise ValueError("Invalid fermion-orbit correspondence: " + error.message)
    if tolerance is not None and (type(tolerance) not in (int, float) or
            not math.isfinite(tolerance) or tolerance <= 0):
        raise ValueError("Use a finite positive comparison tolerance, or omit it.")
    observed = {}
    if s is not None:
        value = double_array(s, "Observed fermion-orbit S")
        if value.ndim != 2 or not len(value) or value.shape[0] != value.shape[1] or not np.all(np.isfinite(value)):
            raise ValueError("Observed S must be a finite nonempty square array.")
        observed['s'] = value
    if twist_squares is not None:
        value = double_array(twist_squares, "Observed squared twists")
        if value.ndim != 1 or not len(value) or not np.all(np.isfinite(value)):
            raise ValueError("Observed squared twists must be a finite nonempty vector.")
        observed['twist_squares'] = value[:, None]
    result = {
        'quantity': 'fermion_orbit_data', 'physical_regime': 'not_established_by_this_comparison',
        'correspondence': deepcopy(correspondence), 'tolerance': tolerance,
        'tolerance_scope': 'Maximum absolute complex-entry discrepancy, not a measurement-error bound or physical acceptance threshold.',
        'scientific_scope': 'Conditional finite S and vacuum-relative squared twists versus qualified fermion-orbit data. Supplied correspondences are hypotheses; neither a match nor bare sVec establishes fractionalized order or a unique physical phase.',
        'quantities': {key: {'status': 'prediction_unavailable', 'observed': matrix_record(value),
                            'predicted': None, 'difference': None, 'max_entry_discrepancy': None,
                            'within_comparison_tolerance': None} for key, value in observed.items()}}
    data, conventions = _prediction_parts(prediction, qualification_branch)
    if data is None or conventions.get('type') != 'fermionic_super_modular':
        return {**result, 'status': 'prediction_unavailable', 'prediction_status': prediction.get('status')}
    try:
        reduced = data['reduced']
        labels, pairs, reps = data['labels'], data['fermion_pairs'], reduced['representatives']
        q, vacuum = len(reps), reduced['vacuum_index']
        if (not q or len(labels) != 2*q or len(set(labels)) != 2*q or
                len(pairs) != q or any(len(pair) != 2 for pair in pairs) or
                type(vacuum) is not int or not 0 <= vacuum < q):
            raise ValueError('Invalid fermion-orbit coordinates.')
        pair_for = {label: frozenset(pair) for pair in pairs for label in pair}
        if (set(pair_for) != set(labels) or any(len(pair) != 2 for pair in pair_for.values()) or
                any(rep not in pair_for for rep in reps) or
                len({pair_for[rep] for rep in reps}) != q or
                pair_for[reps[vacuum]] != frozenset((data['unit'], data['local_fermion']))):
            raise ValueError('Invalid fermion-orbit coordinates.')
        orbit = {label: index for index, rep in enumerate(reps) for label in pair_for[rep]}
    except (KeyError, TypeError, ValueError):
        return {**result, 'status': 'prediction_unavailable', 'reason': 'Prediction needs consistent original labels and fermion-orbit coordinates.'}
    result.update(prediction_representatives=deepcopy(reps), prediction_fermion_pairs=deepcopy(pairs),
                  prediction_vacuum_orbit=vacuum, prediction_local_fermion=data['local_fermion'],
                  prediction_conventions=deepcopy(conventions), floating_point_certified=False)
    for row in result['quantities'].values():
        row['status'] = 'correspondence_unresolved'
    order = None
    if correspondence is not None:
        chosen = correspondence['representatives']
        if len(chosen) != q or any(label not in orbit for label in chosen):
            raise ValueError('Select one original target label from every fermion orbit.')
        order = [orbit[label] for label in chosen]
        if sorted(order) != list(range(q)):
            raise ValueError('Selected representatives must cover each fermion orbit exactly once.')
        result['predicted_vacuum_column'] = order.index(vacuum)
    if not observed:
        return {**result, 'status': 'observation_unavailable'}
    number = _theory_numbers()

    for key, value in observed.items():
        row = result['quantities'][key]
        shape = (q, q) if key == 's' else (q, 1)
        if value.shape != shape:
            row.update(status='dimension_mismatch', observed_shape=list(value.shape), predicted_shape=list(shape))
            continue
        convention = correspondence.get(key) if correspondence is not None else None
        if order is None or convention is None:
            continue
        try:
            # Optional observations remain optional in execution: a twist-only
            # comparison does not decode or allocate a predicted S matrix.
            if key == 's':
                expected = np.asarray([[number(v) for v in line] for line in reduced['normalized_S']], dtype=np.complex128)
            else:
                expected = np.asarray([number(v) for v in reduced['twist_squares']], dtype=np.complex128)[:, None]
            if expected.shape != shape or not np.all(np.isfinite(expected)):
                raise ValueError('Invalid prediction array.')
        except (KeyError, ValueError, TypeError, OverflowError,
                exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
            row.update(status='prediction_unavailable', reason='Requested prediction cannot be converted to finite binary64 data.')
            continue
        if key == 's':
            expected = expected if convention['direction'] == 'forward' else expected.conj().T
            expected = expected[np.ix_(order, order)]
            if convention['normalization'] == 'normalized_super_modular_parent':
                expected = expected / math.sqrt(2.)
        else:
            expected = expected if convention['direction'] == 'forward' else expected.conj()
            expected = expected[order]
        row['predicted'] = matrix_record(expected)
        with np.errstate(over='ignore', invalid='ignore'):
            delta = value-expected
            maximum = float(np.max(np.abs(delta)))
        if not np.all(np.isfinite(delta)) or not math.isfinite(maximum):
            row.update(status='arithmetic_unavailable', reason='The discrepancy is not representable in binary64.')
            continue
        row.update(status='compared_conditionally', difference=matrix_record(delta),
                   max_entry_discrepancy=maximum,
                   within_comparison_tolerance=maximum <= tolerance if tolerance is not None else None)
    compared = sum(row['status'] == 'compared_conditionally' for row in result['quantities'].values())
    return {**result, 'status': ('compared' if compared == len(observed) else
                               'partially_compared' if compared else 'unresolved'),
            'limitation': 'Original state precision, manifold coverage, cuts, physical operations and spin/parity correspondence remain independent obligations. Squared twists do not recover unsquared twists, an invertible sector, charge response or absolute central charge. Torus dimensions and disk entropy require separate comparisons.'}


def _prediction_parts(prediction, qualification_branch=None):
    """Read the producer's result, or an explicitly supplied reference hypothesis."""
    if prediction.keys() == TARGET_FIELDS:
        if qualification_branch is not None:
            raise ValueError("A supplied hypothesis has no qualification branch.")
        return prediction["predictions"] or None, prediction["physical_scope"]
    if "profile" in prediction or "scope" not in prediction:
        if qualification_branch is not None:
            raise ValueError("A direct interpretation has no qualification branch.")
        return (prediction.get("derived_data") if prediction.get("status") == "interpreted" else None,
                prediction.get("physical_scope", {}))
    from autotqft.realization.tqft_qualification import select_branch
    from autotqft.verification.qualification import direct_interpretation
    if qualification_branch is None:
        if prediction["scope"] == "selected_spin_torus":
            qualification_branch = "spin_torus"
        else:
            decision = direct_interpretation(prediction)
            if decision["status"] != "interpreted":
                return None, decision
            qualification_branch = decision["branch"]
    selected = select_branch(prediction, qualification_branch)
    if qualification_branch == "spin_torus":
        return (prediction.get("data") if prediction["status"] == "evaluated" else None,
                {**selected, "type": "fermionic_spin_torus"})
    if qualification_branch == "state_sum":
        branch = prediction.get("interpretations", {}).get("state_sum", {})
        return (branch.get("data") if branch.get("status") == "PROVED" and branch.get("unitary") is True else None,
                {**selected, "type": "bosonic_Drinfeld_center"})
    from autotqft.verification.tqft import direct_observables
    decision = direct_interpretation(prediction)
    if decision.get("branch") != qualification_branch:
        return None, decision
    result = direct_observables(prediction, include_twist_matrix=False)
    return result["derived_data"], {**selected, **result.get("physical_scope", {})}


def modular_quantity_comparison(prediction, observation, *, correspondence=None, tolerance=None,
                                qualification_branch=None):
    """Compare already extracted modular data under one explicit correspondence.

    Hu's raw/processed distinction and Xiao's inverse-twist branches are
    retained: compare complete complex arrays, never polar-repair a measured
    matrix or select its vacuum by closeness to a target. An empirical
    discrepancy tolerance is not an error estimate or physical qualification.
    """
    import numpy as np
    from autotqft.realization.observables import matrix_from_record, matrix_record
    from autotqft.realization.topological_observables import dimensions_from_s

    if correspondence is not None:
        error = next(jsonschema.Draft202012Validator(MODULAR_CORRESPONDENCE).iter_errors(correspondence), None)
        if error is not None:
            raise ValueError("Invalid modular correspondence: " + error.message)
    if tolerance is not None and (type(tolerance) not in (int, float) or not math.isfinite(tolerance) or tolerance <= 0):
        raise ValueError("Use a finite positive comparison tolerance, or omit it.")
    result = {"quantity": "modular_data", "physical_regime": "not_established_by_this_comparison",
        "correspondence": deepcopy(correspondence), "tolerance": tolerance,
        "tolerance_scope": "Maximum absolute complex-entry discrepancy; for normalized twists this is chord distance. It is not a state/observable error bound.",
        "scientific_scope": "Conditional finite S, relative twists and S-derived dimensions versus a bosonic modular prediction. No label search, vacuum selection, phase identification or numerical-accuracy certification."}
    data, conventions = _prediction_parts(prediction, qualification_branch)
    if data is None or conventions.get('type') != 'bosonic_unitary_modular':
        return {**result, 'status': 'prediction_unavailable', 'prediction_status': prediction.get('status')}
    labels, vacuum = data.get('labels'), data.get('vacuum_index')
    if not labels or type(vacuum) is not int or not 0 <= vacuum < len(labels):
        return {**result, 'status': 'prediction_unavailable', 'reason': 'Supply labels and a vacuum index.'}
    q = len(labels)
    number = _theory_numbers()

    def expected(field, shape):
        if field not in data:
            return None
        a = np.asarray(data[field], dtype=object)
        if a.shape != shape:
            raise ValueError('Prediction does not match the declared labels.')
        converted = np.array([number(x) for x in a.flat], dtype=np.complex128).reshape(shape)
        if not np.all(np.isfinite(converted)):
            raise ValueError('Nonfinite prediction.')
        return converted

    try:
        expected_s = expected('normalized_S', (q, q))
        expected_t = expected('twists', (q,))
        expected_d = expected('quantum_dimensions', (q,))
        expected_total = expected('total_quantum_dimension', ())
    except (KeyError, ValueError, TypeError, OverflowError,
            exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
        return {**result, 'status': 'prediction_unavailable', 'reason': 'Modular prediction conversion is unavailable.'}
    if all(v is None for v in (expected_s, expected_t, expected_d, expected_total)):
        return {**result, 'status': 'prediction_unavailable'}
    result.update(prediction_labels=deepcopy(labels), prediction_vacuum_index=vacuum,
                  prediction_conventions=deepcopy(conventions), floating_point_certified=False)
    kind, measured = observation.get('request', {}).get('kind'), observation.get('result', {})
    generator = (kind == 'mapping_class' and measured.get('word') in {'S', 'U*S^-1'}
                 and observation['request'].get('generator_product') == measured['word'])
    if kind != 'modular_s' and not generator:
        raise ValueError('Select an extracted modular S or a retained S/U*S^-1 interpretation, not an uninterpreted physical action.')
    result.update(source_status=measured.get('status'),
        source_diagnostics={k: deepcopy(v) for k, v in measured.items() if k not in {'S', 'T', 'candidates'}},
        source_request=deepcopy(observation['request']),
        dimension_origin='Derived from the same measured S: d_a=S_va/S_vv and D=1/S_vv; not an independent measurement.')
    if observation.get('status') != 'computed':
        return {**result, 'status': 'observation_unavailable'}
    if not generator and measured.get('S') is None:
        return {**result, 'status': 'observation_unavailable',
                'reason': 'Unresolved two-cut overlaps/conditioning are not an extracted S; original overlaps and ambiguities remain.'}
    branches = measured.get('candidates', []) if generator else [measured]
    if not branches:
        return {**result, 'status': 'observation_unavailable'}
    order = [int(i) for i in correspondence['target_indices']] if correspondence else None
    if order is not None and sorted(order) != list(range(q)):
        raise ValueError('The joint correspondence must be a permutation of all target label indices.')
    target_vacuum_column = order.index(vacuum) if order is not None else None
    rows = []
    def difference(value, expected):
        delta = value-expected if expected is not None else None
        maximum = float(np.max(np.abs(delta))) if delta is not None else None
        return {'observed': matrix_record(value),
            'predicted': matrix_record(expected) if expected is not None else None,
            'difference': matrix_record(delta) if delta is not None else None,
            'max_entry_discrepancy': maximum,
            'within_comparison_tolerance': maximum <= tolerance if maximum is not None and tolerance is not None else None}
    for branch in branches:
        v = branch.get('vacuum_column') if generator else target_vacuum_column
        row = {'vacuum_column': v, 'source_status': branch.get('status'),
               'source_diagnostics': {k: deepcopy(value) for k, value in branch.items()
                                      if k not in {'S', 'U', 'relative_twist', 'vacuum_column', 'status', 'dimensions'}}}
        rows.append(row)
        if branch.get('S') is None:
            row['status'] = 'observation_unavailable'
            continue
        s = matrix_from_record(branch['S'])
        if s.shape != (q, q):
            row.update(status='dimension_mismatch', observed_dimension=list(s.shape), predicted_dimension=q)
            continue
        if v is not None and (type(v) is not int or not 0 <= v < q):
            raise ValueError('A retained vacuum candidate is outside its measured frame.')
        matched = order is not None and v == target_vacuum_column
        row['status'] = ('correspondence_unresolved' if order is None else
                         'vacuum_correspondence_conflict' if not matched else 'compared_conditionally')
        oriented_s = None
        if matched and expected_s is not None and 's_direction' in correspondence:
            oriented_s = expected_s if correspondence['s_direction'] == 'forward' else expected_s.conj().T
            oriented_s = oriented_s[np.ix_(order, order)]
        row['S'] = difference(s, oriented_s)
        if branch.get('relative_twist') is not None:
            t = matrix_from_record(branch['relative_twist'])
            if t.shape != (q, q):
                raise ValueError('Relative twists and S must use the same measured columns.')
            expected = None
            if matched and expected_t is not None and 'twist_direction' in correspondence:
                expected = expected_t if correspondence['twist_direction'] == 'forward' else expected_t.conj()
                expected = np.diag(expected[order])
            row['relative_twist'] = difference(t, expected)
        if v is None:
            row['dimension_status'] = 'vacuum_or_nonzero_denominator_unavailable'
            continue
        ratios = dimensions_from_s(s, vacuum_column=v)
        row['dimension_status'] = ratios['status']
        row['dimension_diagnostics'] = {k: value for k, value in ratios.items()
            if k not in {'status', 'quantum_dimensions', 'total_quantum_dimension'}}
        if ratios['status'] != 'conditional_S_ratios':
            continue
        row.update(vacuum_row_imaginary_max=ratios['vacuum_row_imaginary_max'],
            vacuum_row_min_real=ratios['vacuum_row_min_real'],
            quantum_dimensions=difference(matrix_from_record(ratios['quantum_dimensions']), expected_d[order, None] if matched and expected_d is not None else None),
            total_quantum_dimension=difference(matrix_from_record(ratios['total_quantum_dimension']),
                expected_total.reshape(1, 1) if matched and expected_total is not None else None))
    for row in rows:
        if row['status'] == 'compared_conditionally' and not any(
                row.get(key, {}).get('predicted') is not None
                for key in ('S', 'relative_twist', 'quantum_dimensions', 'total_quantum_dimension')):
            row['status'] = 'no_common_observable'
    return {**result, 'status': 'compared' if any(row['status'] == 'compared_conditionally' for row in rows)
            else 'unresolved', 'branches': rows,
            'limitation': 'Every retained vacuum branch survives. Correspondence and directions are supplied hypotheses, not physical findings. Original state precision, manifold coverage, leakage, finite overlap and finite-size obligations remain; neither a small discrepancy nor a derived dimension settles them.'}


def _periodic_residue(value, period):
    """Reduce an exact theory value or binary64 rational without early rounding."""
    period = Fraction(period)
    residue = value % period
    return residue-period if residue >= period/2 else residue


def _residue_coordinates(path, values, period, periods):
    """Include all implied coarser residues in the same measured order."""
    coordinates = {(path, None): tuple(values)} if period is None else {}
    for modulus in periods:
        if modulus is not None and (period is None or Fraction(period) % Fraction(modulus) == 0):
            coordinates[path, modulus] = tuple(_periodic_residue(v, modulus) for v in values)
    return coordinates


def _theory_scalar(value, decode):
    if isinstance(value, dict) and set(value) == {'rational'}:
        value = {'rat': value['rational']}
    return value if type(value) is int else decode(value)


def _theory_numbers():
    """Share root order and binary64 conversion within one comparison."""
    from functools import cache
    decode = exact_algebraic.LiteralDecoder()
    convert = cache(complex)
    return lambda value: convert(_theory_scalar(value, decode))


def _selected_scalar_prediction(quantity, data, correspondence):
    """Select original theory scalars before conversion to measured precision.

    The comparer and assessment use the same order and direction. Keeping this
    read exact prevents a rounded representative from becoming a new theory
    prediction; numerical discrepancies still compare binary64 operands.
    """
    if quantity == 'chiral_central_charge':
        key, period = CHARGE_CONVENTIONS[correspondence['meaning']]
        values = [data[key]]
        inverse = correspondence['orientation'] == 'reversed'
    else:
        period = correspondence['period']
        source = data.get('reduced', {}) if period == 0.5 else data
        key = 'topological_spins_mod_half' if period == 0.5 else 'topological_spins_mod_1'
        labels = source['representatives'] if period == 0.5 else source['labels']
        order = correspondence['target_indices']
        if sorted(order) != list(range(len(labels))):
            raise ValueError('Spin-residue correspondence must cover every declared target label once.')
        if len(source[key]) != len(labels):
            raise ValueError('Spin residues do not match their original labels.')
        values = [source[key][int(i)] for i in order]
        inverse = correspondence['direction'] == 'inverse'
    decode = exact_algebraic.LiteralDecoder()
    selected = []
    for value in values:
        exact = _theory_scalar(value, decode)
        selected.append(-exact if inverse else exact)
    return selected, period


def _spin_map_identity(value):
    """Identify the original theory map, without changing binary64 diagnostics."""
    import sympy
    correspondence = value['correspondence']
    block = value['prediction_map'][correspondence['parity']]['matrix']
    decode = exact_algebraic.LiteralDecoder()
    matrix = sympy.Matrix([[_theory_scalar(v, decode) for v in row] for row in block])
    if correspondence['direction'] == 'inverse':
        matrix = matrix.inv(method='DM')
    matrix = matrix.extract([int(i) for i in correspondence['target_indices']],
                            [int(i) for i in correspondence['source_indices']])
    # Reuse the mathematical owner's canonical scalar encoding. Inverting a
    # rounded matrix can manufacture a difference between identical maps.
    return [[exact_algebraic.serialize(v) for v in row] for row in matrix.tolist()]


def selected_quantity_comparison(quantity, prediction, observation, *, qualification_branch=None,
                                correspondence=None, tolerance=None):
    """Compare an already extracted quantity in its supplied physical coordinates.

    This reads original theory outputs, never derives a category, discovers a
    spin refinement or estimates an observable from states. A coordinate claim
    is a supplied hypothesis. Preserve its independent physical justification.
    """
    import numpy as np
    from autotqft.numerical.precision import double_array
    from autotqft.realization.observables import matrix_from_record, matrix_record

    if quantity not in SELECTED_QUANTITIES:
        raise ValueError('Unknown selected quantity.')
    if correspondence is not None:
        error = next(jsonschema.Draft202012Validator(SELECTED_QUANTITIES[quantity])
                     .iter_errors(correspondence), None)
        if error is not None:
            raise ValueError('Invalid quantity correspondence: ' + error.message)
    if tolerance is not None and (type(tolerance) not in (int, float) or
            not math.isfinite(tolerance) or tolerance <= 0):
        raise ValueError('Use a finite positive comparison tolerance, or omit it.')

    def array(value):
        converted = matrix_from_record(value) if isinstance(value, dict) else double_array(value, 'Observed quantity')
        if not np.all(np.isfinite(converted)):
            raise ValueError('Observed quantities must be finite.')
        return converted

    if quantity == 'fermion_orbit_data':
        if not isinstance(observation, dict) or not set(observation) <= {'s', 'twist_squares'}:
            raise ValueError('Select an object containing only extracted s and/or twist_squares.')
        s = array(observation['s']) if 's' in observation else None
        t = array(observation['twist_squares']) if 'twist_squares' in observation else None
        if t is not None and t.ndim == 2 and t.shape[1] == 1:
            t = t[:, 0]
        return fermion_orbit_comparison(prediction, s=s, twist_squares=t,
            qualification_branch=qualification_branch, correspondence=correspondence, tolerance=tolerance)

    measured = array(observation)
    if quantity == 'chiral_central_charge':
        if measured.ndim != 0 or measured.imag != 0:
            raise ValueError('A central-charge observation is one finite real number.')
        measured = measured.reshape(1, 1)
    elif quantity == 'topological_spins':
        if measured.ndim == 2 and measured.shape[1] == 1:
            measured = measured[:, 0]
        if measured.ndim != 1 or not len(measured) or np.any(measured.imag != 0):
            raise ValueError('Topological spins are a nonempty real vector of spin residues, not twists.')
        measured = measured[:, None]
    elif measured.ndim != 2:
        raise ValueError('Select an extracted spin-sector map matrix.')
    result = {'quantity': quantity, 'observed': matrix_record(measured),
        'correspondence': deepcopy(correspondence), 'tolerance': tolerance,
        'tolerance_scope': 'Maximum entry discrepancy, circular for a declared congruence; not a measurement-error bound.',
        'physical_regime': 'not_established_by_this_comparison',
        'scientific_scope': 'Conditional comparison of a frozen extracted quantity in explicitly supplied coordinates. No target fitting, physical phase certification or numerical recomputation.',
        'floating_point_certified': False}
    data, conventions = _prediction_parts(prediction, qualification_branch)
    if data is None:
        return {**result, 'status': 'prediction_unavailable', 'prediction_status': prediction.get('status')}
    result['prediction_conventions'] = deepcopy(conventions)
    if correspondence is None:
        return {**result, 'status': 'correspondence_unresolved'}

    number = _theory_numbers()

    period = None
    try:
        if quantity == 'chiral_central_charge':
            key, _ = CHARGE_CONVENTIONS[correspondence['meaning']]
            if data.get(key) is None:
                return {**result, 'status': 'prediction_unavailable',
                        'reason': 'The selected theory output does not supply this central-charge meaning.'}
            values, period = _selected_scalar_prediction(quantity, data, correspondence)
            expected = np.asarray([[complex(v)] for v in values], dtype=np.complex128)
            result['absolute_chiral_central_charge'] = data.get('absolute_chiral_central_charge')
        elif quantity == 'topological_spins':
            period = correspondence['period']
            source = data.get('reduced', {}) if period == 0.5 else data
            key = 'topological_spins_mod_half' if period == 0.5 else 'topological_spins_mod_1'
            if key not in source:
                return {**result, 'status': 'prediction_unavailable', 'reason': 'This spin residue is not supplied by the selected theory.'}
            labels = source['representatives'] if period == 0.5 else source['labels']
            values, period = _selected_scalar_prediction(quantity, data, correspondence)
            expected = np.asarray([[complex(v)] for v in values], dtype=np.complex128)
            result['prediction_labels'] = deepcopy(labels)
        else:
            if conventions.get('type') != 'fermionic_spin_torus':
                return {**result, 'status': 'prediction_unavailable', 'reason': 'A spin map needs an original selected spin refinement.'}
            inverse = correspondence['direction'] == 'inverse'
            source, target = correspondence['source_sector'], correspondence['target_sector']
            original_source = target if inverse else source
            row = data['maps'][correspondence['operation']][original_source]
            expected_source, expected_target = row['source_sector'], row['target_sector']
            if inverse:
                expected_source, expected_target = expected_target, expected_source
            result.update(prediction_map=deepcopy(row),
                genus=data['genus'],
                prediction_source_basis=deepcopy(data['sectors'][expected_source][correspondence['parity']+'_basis']),
                prediction_target_basis=deepcopy(data['sectors'][expected_target][correspondence['parity']+'_basis']),
                spin_convention=data['spin_convention'], basis_convention=data['sector_basis_convention'],
                T_convention=data['T_convention'],
                mapping_class_actions_complete=data['mapping_class_actions_complete'])
            if (source, target) != (expected_source, expected_target):
                return {**result, 'status': 'correspondence_conflict', 'reason': 'The selected map connects different spin sectors.'}
            block = row[correspondence['parity']]
            if block['status'] != 'PROVED' or block.get('matrix') is None:
                return {**result, 'status': 'prediction_unavailable', 'reason': block.get('reason')}
            expected = np.asarray([[number(v) for v in line] for line in block['matrix']], dtype=np.complex128)
            if not expected.size:
                return {**result, 'status': 'empty_predicted_sector', 'reason': 'The selected parity sector has no topological states; no matrix comparison is made.'}
            # Odd splitting coordinates need not be orthonormal. The inverse
            # is not a conjugate transpose and no polar/Gram repair is made.
            if inverse:
                condition = float(np.linalg.cond(expected))
                result['prediction_inverse_condition_number'] = condition if math.isfinite(condition) else None
                if not math.isfinite(condition):
                    return {**result, 'status': 'prediction_unavailable', 'reason': 'The inverse is unavailable in binary64.'}
                expected = np.linalg.inv(expected)
            rows, columns = correspondence['target_indices'], correspondence['source_indices']
            if (sorted(rows) != list(range(expected.shape[0])) or
                    sorted(columns) != list(range(expected.shape[1]))):
                raise ValueError('Spin-map indices must cover both original bases exactly once.')
            rows, columns = [int(i) for i in rows], [int(i) for i in columns]
            expected = expected[np.ix_(rows, columns)]
    except (KeyError, TypeError, OverflowError, np.linalg.LinAlgError,
            exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
        return {**result, 'status': 'prediction_unavailable', 'reason': 'Requested original theory coordinates cannot be converted.'}
    if not np.all(np.isfinite(expected)) or period is not None and np.any(expected.imag != 0):
        return {**result, 'status': 'prediction_unavailable', 'reason': 'The prediction is not a finite value in the declared convention.'}
    result['predicted'] = matrix_record(expected)
    if measured.shape != expected.shape:
        return {**result, 'status': 'dimension_mismatch', 'observed_shape': list(measured.shape),
                'predicted_shape': list(expected.shape)}
    with np.errstate(over='ignore', invalid='ignore'):
        if period is not None:
            # Even independently reduced floats can cancel across a period
            # boundary. Subtract and wrap the exact binary64 input values,
            # then round once for the diagnostic; no precision is claimed
            # for the original measurement or algebraic-to-float conversion.
            delta = np.asarray([float(_periodic_residue(
                Fraction(float(a))-Fraction(float(b)), period))
                for a, b in zip(measured.real.flat, expected.real.flat)]).reshape(expected.shape)
        else:
            delta = measured-expected
        maximum = float(np.max(np.abs(delta)))
    if not np.all(np.isfinite(delta)) or not math.isfinite(maximum):
        return {**result, 'status': 'arithmetic_unavailable'}
    return {**result, 'status': 'compared_conditionally', 'difference': matrix_record(delta),
            'comparison_period': period, 'max_entry_discrepancy': maximum,
            'within_comparison_tolerance': maximum <= tolerance if tolerance is not None else None,
            'limitation': 'Original measurement quality, physical applicability and coordinate correspondence remain independent obligations. A congruence does not determine an absolute lift; spin maps do not identify a microscopic phase.'}


def finite_quantity_comparison(quantity, prediction, observation, model, *, genus=1, numerical_summary=None,
                               correspondence=None, tolerance=None, qualification_branch=None, spin_surface=None):
    """Compare retained quantities with conditional predictions, never fit a phase.

    Ordered-prefix coverage, state precision and geometry remain separate.
    An equality of finite quantities supplies no TQFT correspondence or bulk
    limit. All numerical candidates/states are retained, without target selection.
    """
    if quantity == 'modular_data':
        if spin_surface is not None:
            raise ValueError('A spin surface accompanies a closed-surface dimension, not ordinary modular data.')
        return modular_quantity_comparison(prediction, observation, correspondence=correspondence,
            tolerance=tolerance, qualification_branch=qualification_branch)
    if correspondence is not None or tolerance is not None:
        raise ValueError('Correspondence and discrepancy tolerance belong to modular-data comparisons.')
    result = {"quantity": quantity, "physical_regime": "not_established_by_this_comparison",
              "scientific_scope": "Finite quantities versus conditional theory predictions; no bulk extrapolation, complete-category identification or admission."}
    data, conventions = _prediction_parts(prediction, qualification_branch)
    if data is None:
        return {**result, "status": "prediction_unavailable", "prediction_status": prediction.get("status")}
    if quantity == "closed_surface_dimension":
        if spin_surface is not None:
            error = next(jsonschema.Draft202012Validator(SPIN_SURFACE).iter_errors(spin_surface), None)
            if error is not None:
                raise ValueError('Invalid spin-surface correspondence: ' + error.message)
            subject = conventions.get('type') if isinstance(conventions, dict) else None
            torus = (data if subject == 'fermionic_spin_torus' else
                     data.get('torus_ground_space') if subject == 'fermionic_super_modular' else None)
            if genus != 1 or not isinstance(torus, dict) or torus.get('genus') != 1:
                return {**result, 'status': 'prediction_unavailable', 'reason': 'No torus prediction for this subject and genus.'}
            row = torus.get('sectors', {}).get(spin_surface['sector'], {})
            parity = spin_surface['parity']
            if parity not in row.get('dimensions', {}):
                return {**result, 'status': 'prediction_unavailable', 'spin_surface': deepcopy(spin_surface),
                        'reason': 'The selected spin structure and parity require additional data.'}
            predicted = {'examples': [{'genus': 1, 'dimension': row['dimensions'][parity]}],
                         'assumptions': torus.get('surface_assumptions')}
            result.update(spin_surface=deepcopy(spin_surface), spin_convention=torus.get('spin_convention'),
                          prediction_sector=deepcopy(row), parity_correspondence='supplied_not_certified')
        elif conventions and conventions.get("type") in {"fermionic_super_modular", "fermionic_spin_torus"}:
            return {**result, "status": "prediction_unavailable", "reason": "Specify the spin structure and parity."}
        else:
            predicted = data.get("closed_surface_ground_space", {})
        examples = [row["dimension"] for row in predicted.get("examples", []) if row.get("genus") == genus]
        if len(examples) != 1 or type(examples[0]) is not int or examples[0] < (0 if spin_surface else 1):
            return {**result, "status": "prediction_unavailable"}
        instance = model["instance"]
        geometry = genus == 1 and len(instance["shape"]) == 2 and all(instance["periodic"])
        observation = prefix_comparison_view(observation, numerical_summary)
        rows = []
        for row in observation.get("prefixes", []):
            q, gap = row["q"], row.get("gap_assessment", {})
            rows.append({"q": q, "blind_screen_candidate": (q in observation["candidate_q"]
                         if observation.get("candidate_q") is not None else None),
                         "equals_predicted_dimension": q == examples[0],
                         "gap_assessment": deepcopy(gap)})
        analysis = spectral_hypothesis(examples[0], observation, geometry_supported=geometry,
                                       parity=spin_surface["parity"] if spin_surface else "total",
                                       even_product_eigenvalue=(spin_surface or {}).get("even_product_eigenvalue"))
        global_ordering = full_space_spectral_scope(observation) and analysis['ordered_prefix_supported']
        return _dimension_comparison({**result, "genus": genus, "predicted_dimension": examples[0],
                "prediction_assumptions": predicted.get("assumptions"),
                "geometry_supported": geometry, "global_sector_ordering_available": global_ordering,
                "prefixes": rows, "ground_state_degeneracy": observation.get("ground_state_degeneracy"),
                "hypothesis_analysis": analysis,
                "limitation": "All returned prefixes remain visible. No ground-state degeneracy is inferred. A selected sector does not establish global ordering or a physical parity assignment."})
    if quantity != "tee_gamma":
        raise ValueError("Unknown finite quantity comparison.")
    if spin_surface is not None:
        raise ValueError('A spin surface accompanies a closed-surface dimension, not disk TEE.')
    predicted = data.get("topological_entanglement_entropy", {})
    gamma = predicted.get("gamma_nats", {})
    argument = gamma.get("argument")
    if gamma.get("log_base") != "e":
        return {**result, "status": "prediction_unavailable"}
    if type(argument) is int and argument > 0:
        expected = math.log(argument)
    elif (isinstance(argument, dict) and set(argument) == {"rat"}
          and isinstance(argument["rat"], list) and len(argument["rat"]) == 2
          and all(type(x) is int and x > 0 for x in argument["rat"])
          and math.gcd(*argument["rat"]) == 1):
        expected = math.log(argument["rat"][0])-math.log(argument["rat"][1])
    elif isinstance(argument, dict) and set(argument) == {"coeffs", "root_index", "root_order"}:
        try:
            from sympy import log
            value = exact_algebraic.decode(argument)
            if value.is_positive is not True:
                return {**result, "status": "prediction_unavailable", "reason": "Gamma needs an established positive real argument."}
            # Convert the exact logarithm to binary64, without overflowing its
            # argument first. This is not a certified numerical error bound.
            expected = float(log(value))
        except (ValueError, TypeError, OverflowError,
                exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
            return {**result, "status": "prediction_unavailable", "reason": "Exact gamma argument conversion is unavailable."}
        if not math.isfinite(expected):
            return {**result, "status": "prediction_unavailable", "reason": "Gamma is not representable as a finite binary64 value."}
    else:
        return {**result, "status": "prediction_unavailable", "reason": "Gamma needs a positive integer, canonical rational or canonical real algebraic argument."}
    if observation.get("request", {}).get("kind") != "tee":
        raise ValueError("TEE comparison requires a recorded entropy subtraction, not ordinary entanglement entropy.")
    measured = observation.get("result", {})
    result.update(predicted_gamma_nats=expected, prediction_assumptions=predicted.get("assumptions"),
                  entropy_convention=predicted.get("entropy_convention"), floating_point_certified=False)
    if observation.get("status") != "computed" or measured.get("status") != "computed":
        return {**result, "status": "observation_unavailable", "observed_status": observation.get("status")}
    rows = []
    for state in measured["states"]:
        value = state["gamma_estimate_nats"]
        available = (state.get("status", "computed") == "computed" and
                     type(value) in (float, int) and math.isfinite(value))
        rows.append({"state_index": state["state_index"], "observed_gamma_nats": value,
            "difference_nats": value-expected if available else None})
    result["states"] = rows
    return {**result, "status": "compared" if _entropy_evidence(result) else "observation_unavailable",
            "geometry_obligation": measured.get("geometry_obligation"),
            "thermodynamic_gamma": measured.get("thermodynamic_gamma"),
            "limitation": "Finite measured differences only; assess state refinement, region geometry and finite-size effects from the numerical evidence. Equal gamma distinguishes only total quantum dimension."}


def _selected_observation(document, request, resource, *, extracted_paths=()):
    """Select only whole observables from a measurement or explicitly bound extraction."""
    key = re.sub(r'^history/s[0-9]{4}/', '', resource)
    if re.fullmatch(r'measurements/m[0-9]+\.json', key):
        if not isinstance(document, dict) or document.get('status') != 'computed':
            raise ValueError('The measurement did not complete.')
        root = 'result'
    elif key == 'analysis.json':
        root = 'modular_interpretations'
    elif key.startswith('extractions/') and extracted_paths:
        root = None
    else:
        raise ValueError('Select an extracted observation from the study.')

    def select(path, part=None):
        if not root and path not in extracted_paths:
            raise ValueError('Select a complete, explicitly retained observable.')
        if root and (not path or path[0] != root):
            raise ValueError('Select the measured result within the original numerical resource.')
        if root:
            # These fields are the producer's observables. Receipt metadata,
            # vacuum choices, diagnostics and fit parameters are not measured
            # central charges or spins simply because they contain numbers.
            fields = {
                'fermion_orbit_data': {'S', 'twist_squares'},
                'spin_mapping_class': {'S', 'matrix', 'holonomy'},
                'topological_spins': {'spins', 'topological_spins'},
                'chiral_central_charge': {'chiral_central_charge'},
            }
            allowed = fields.get(request.get('quantity'), set().union(*fields.values()))
            if request.get('quantity') == 'fermion_orbit_data' and part is not None:
                allowed = {'s': {'S'}, 'twist_squares': {'twist_squares'}}[part]
            tail = path[1:]
            if root == 'modular_interpretations':
                tail = tail[1:] if tail and type(tail[0]) in (int, float) else []
            elif tail[:1] == ['candidates']:
                if document.get('request', {}).get('kind') != 'mapping_class':
                    raise ValueError('Select a candidate from a mapping-class measurement.')
                tail = tail[2:] if len(tail) > 1 and type(tail[1]) in (int, float) else []
            if len(tail) != 1 or tail[0] not in allowed:
                raise ValueError('The selected field is not an extracted observation of this quantity.')
        selected = document
        for step in path:
            if isinstance(selected, dict):
                status = selected.get('status', selected.get('source_status'))
                if status is not None and not (isinstance(status, str) and (
                        status == 'computed' or status.startswith('computed_') or
                        status == 'conditional_candidates' and step == 'candidates')):
                    raise ValueError('The selected numerical result did not supply a computed observation.')
                if 'request' in selected and (status != 'computed' or step != 'result'):
                    raise ValueError('Select the computed measurement result.')
                if step in selected:
                    selected = selected[step]
                    continue
            elif (isinstance(selected, list) and type(step) in (int, float)
                    and 0 <= step < len(selected) and int(step) == step):
                selected = selected[int(step)]
                continue
            raise ValueError('The selected observation JSON path is absent.')
        return selected

    paths = request.get('observation_paths')
    return ({key: select(path, key) for key, path in paths.items()} if paths is not None else
            select(request.get('observation_path', [])))


@verb({"quantity": {"type": "string", "enum": ["closed_surface_dimension", "tee_gamma", "modular_data", *SELECTED_QUANTITIES]},
       "observation": TEXT, "prediction": TEXT, "genus": {"type": "integer", "minimum": 0},
       "qualification_branch": {"type": "string", "enum": ["state_sum", "bosonic_modular", "fermionic_anyon", "spin_torus"],
           "description": "Explicit subject of the original qualification. spin_torus needs a selected spin-refinement report; no extension is inferred."},
       "correspondence": {"oneOf": [MODULAR_CORRESPONDENCE, *SELECTED_QUANTITIES.values()]},
       "observation_path": {**JSON_SELECTION, "description": "Exact path to an already extracted selected quantity in this frozen numerical resource. No supplied replacement values or raw-state estimation."},
       "observation_paths": {'type': 'object', 'properties': {'s': JSON_SELECTION, 'twist_squares': JSON_SELECTION},
           'minProperties': 1, 'additionalProperties': False,
           'description': 'For fermion_orbit_data, select each already extracted array in the same original resource without repackaging it. Use instead of observation_path.'},
       "spin_surface": SPIN_SURFACE,
       "tolerance": {"type": "number", "exclusiveMinimum": 0, 'description':
           'Optional empirical modular-data comparison threshold: maximum absolute complex-entry '
           'discrepancy, or chord distance for normalized twists. This does not change numerical '
           'source checks, bound measurement error or establish the physical phase.'}},
      ("quantity", "observation", "prediction"))
def compare_quantity(params, session):
    """Compare frozen spectra, TEE or extracted modular data with conditional predictions.

    Modular data use one explicit label correspondence and generator directions.
    All vacuum branches remain; no target-fit alignment or numerical execution.
    """
    if session.ledger["assessment"] is not None:
        raise ValueError("Comparison is frozen; prepare a new context for another analysis.")
    if params['quantity'] not in {'modular_data', *SELECTED_QUANTITIES} and {'correspondence', 'tolerance'} & params.keys():
        raise ValueError('Correspondence and discrepancy tolerance belong to modular-data comparisons.')
    if params['quantity'] not in SELECTED_QUANTITIES and 'observation_path' in params:
        raise ValueError('Observation paths accompany selected extracted quantities only.')
    if params['quantity'] in SELECTED_QUANTITIES and 'genus' in params:
        raise ValueError('Genus accompanies a closed-surface dimension; selected spin maps are genus one.')
    if 'observation_paths' in params and (params['quantity'] != 'fermion_orbit_data' or 'observation_path' in params):
        raise ValueError('Separate array paths accompany fermion-orbit data instead of observation_path.')
    if params['quantity'] != 'closed_surface_dimension' and 'spin_surface' in params:
        raise ValueError('A spin surface accompanies a closed-surface dimension only.')
    observation, prediction = params["observation"], params["prediction"]
    if (session.kinds.get(prediction) not in {"target", "physical_interpretation", "topological_qualification", "reference"}
            or session.kinds.get(observation) not in {"blind_feedback", "numerical_evidence"}):
        raise ValueError("Select the supplied target, a computed TQFT result or a reference hypothesis, and an original frozen numerical resource.")
    mapping = session.index["numerical_resources"]
    qualification_branch = params.get('qualification_branch')
    predicted = session.predictions.read(prediction, branch=qualification_branch)
    if params['quantity'] in SELECTED_QUANTITIES:
        from autotqft.evidence.exact_json import loads_source_json
        original = loads_source_json(session.resources[observation], allow_float=True)
        originals = [{'resource': key, **{k: value[k] for k in ('sha256', 'byte_count')}}
                     for key, value in mapping.items() if 'inputs/'+value['name'] == observation]
        if len(originals) != 1:
            raise ValueError('The observation must belong to the original frozen numerical study.')
        key = originals[0]['resource']
        selected = _selected_observation(original, params, key,
                                         extracted_paths=mapping[key].get('extracted_paths', ()))
        result = selected_quantity_comparison(params['quantity'], predicted, selected,
            qualification_branch=qualification_branch, correspondence=params.get('correspondence'),
            tolerance=params.get('tolerance'))
        result['observation_scope'] = 'Already extracted value selected from the original numerical resource. The comparison does not certify its extraction, coordinate hypothesis or physical applicability; inspect the complete resource and original numerical analysis.'
        return _retain_quantity(params, session, result, predicted,
            {'selected_observation': originals[0], 'numerical_analysis': session.index['numerical']['analysis']})
    def read_numerical(ref):
        item = mapping[ref["resource"]]
        return json.loads(session.resources["inputs/" + item["name"]])
    runs = [{**read_numerical(ref), **ref} for ref in session.index["numerical"]["runs"]]
    from autotqft.realization.numerical_program import experiment_reference
    history = read_numerical({'resource': 'inputs/history.json'}) if 'inputs/history.json' in mapping else None
    size_refs = list(session.index['numerical'].get('size_analyses', []))
    sector_refs = list(session.index['numerical'].get('sector_analyses', []))
    measurement_refs = list(session.index['numerical'].get('measurements', []))
    analysis_refs = [session.index['numerical']['analysis']]
    for ordinal, old in enumerate(history['studies'] if history else [], 1):
        prefix = 'history/s%04d/' % ordinal
        for ref in old['runs']:
            scoped = experiment_reference(prefix, ref)
            record = read_numerical(scoped)
            # This is a scoped read view. Original record/array bytes and their
            # references remain unchanged in the numerical history.
            runs.append({**record, **scoped,
                'plan': prefix+record['plan'],
                **{field: experiment_reference(prefix, record[field]) for field in
                   ('model', 'arrays', 'summary', 'prefixes') if record.get(field)}})
        size_refs.extend(experiment_reference(prefix, ref) for ref in old.get('size_analyses', []))
        sector_refs.extend(experiment_reference(prefix, ref) for ref in old.get('sector_analyses', []))
        measurement_refs.extend(experiment_reference(prefix, ref) for ref in old.get('measurements', []))
        analysis_refs.append(experiment_reference(prefix, old['analysis']))
    size_matches = [ref for ref in size_refs
                    if "inputs/" + mapping[ref["resource"]]["name"] == observation]
    if params["quantity"] == "closed_surface_dimension":
        sources = [run for run in runs if run.get("prefixes") and
                   "inputs/" + mapping[run["prefixes"]["resource"]]["name"] == observation]
    else:
        from autotqft.realization.numerical_program import measurement_sources
        known = {key: {'resource': key, **{k: row[k] for k in ('sha256', 'byte_count')}}
                 for key, row in mapping.items()}
        matches = [row['source_run'] for ref in measurement_refs
                   if 'inputs/'+mapping[ref['resource']]['name'] == observation
                   for row in measurement_sources(read_numerical(ref), known, read_numerical, resource=ref['resource'])]
        sources = [run for run in runs if {k: run[k] for k in ('resource', 'sha256', 'byte_count')} in matches]
    def sector_observation(union):
        """Use the same ordered union and the same model in a series and at one size."""
        from autotqft.realization.conserved_sectors import spectral_screen
        compared = read_numerical(union)
        member = experiment_reference(union['resource'], {'resource': compared['request']['plans'][0]})['resource']
        name = 'plans/'+member.rsplit('/', 1)[-1]+'/request.json'
        plan = experiment_reference(member, {'resource': name})['resource']
        plan_ref = next(experiment_reference(union['resource'], ref) for ref in compared['sources']
                        if experiment_reference(union['resource'], ref)['resource'] == plan)
        request = read_numerical(plan_ref)
        spectrum = spectral_screen(compared['result'])
        # A union restricted to one charge includes the momentum sectors
        # of that charge. Preserve the grading proved for the source plans.
        label = spectrum['sector']['charge_label']
        if label is not None:
            spectrum['sector']['selection'] = {'charges': request['sector']['charges'], 'label': label}
        return spectrum, plan_ref, request

    sector_matches = [ref for ref in sector_refs if 'inputs/'+mapping[ref['resource']]['name'] == observation]
    if params['quantity'] == 'closed_surface_dimension' and len(sector_matches) == 1 and not sources:
        union, = sector_matches
        spectrum, plan_ref, request = sector_observation(union)
        model_ref = experiment_reference(plan_ref['resource'], request['model'])
        result = finite_quantity_comparison(params['quantity'], predicted, spectrum, read_numerical(model_ref),
            genus=params.get('genus', 1), qualification_branch=qualification_branch, spin_surface=params.get('spin_surface'))
        dependencies = {'sector_analysis': union, 'plan': plan_ref, 'model': model_ref}
    elif params["quantity"] == "closed_surface_dimension" and len(size_matches) == 1 and not sources:
        study = read_numerical(size_matches[0])
        if 'samples' in study['request']:
            raise ValueError('An entropy comparison is not ED spectral evidence for a closed-surface dimension.')
        if 'measurement' in study['request']:
            raise ValueError('A correlation analysis is not ED spectral evidence for a closed-surface dimension.')
        dependencies = {"size_analysis": size_matches[0]}
        points, family, identities = [], None, set()
        union_refs = study.get('source_sector_analyses')
        direct_unions = isinstance(union_refs, list)
        unions = {ref['resource']: ref for ref in union_refs} if direct_unions else union_refs or {}
        selected_keys = list(study['request'].get('plans', []))
        if direct_unions:
            selected_keys.extend(study['request'].get('sector_analyses', []))
        # Each size keeps its own spectral source; a series may contain both.
        for original_key in selected_keys:
            key = experiment_reference(size_matches[0]['resource'], {'resource': original_key})['resource']
            union = experiment_reference(size_matches[0]['resource'], unions[original_key]) if original_key in unions else None
            if union:
                spectrum, plan_ref, request = sector_observation(union)
            else:
                plan_name = experiment_reference(key, {'resource': 'plans/'+key.rsplit('/', 1)[-1]+'/request.json'})['resource']
                plan_ref = next(experiment_reference(size_matches[0]['resource'], ref) for ref in study['sources']
                                if experiment_reference(size_matches[0]['resource'], ref)['resource'] == plan_name)
                request = read_numerical(plan_ref)
            model_ref = experiment_reference(plan_ref['resource'], request['model'])
            model = read_numerical(model_ref)
            physical = deepcopy(model)
            shape = physical["instance"].pop("shape")
            periodic = physical["instance"].pop("periodic")
            identity = (tuple(shape), tuple(periodic))
            if identity in identities or family is not None and physical != family:
                raise ValueError("A size comparison needs distinct instances of the same physical definition and couplings.")
            identities.add(identity)
            family = physical
            if union:
                source = {'status': spectrum['status'], 'sector_analysis': union}
            else:
                selected = [run for run in runs if run["plan"] == key]
                if len(selected) > 1:
                    raise ValueError("A size comparison cannot silently select between repeated runs.")
                source = selected[0] if selected else {}
                spectrum = read_numerical(source["prefixes"]) if source.get("prefixes") else {}
            view = finite_quantity_comparison(params["quantity"], predicted, spectrum, model,
                genus=params.get("genus", 1),
                numerical_summary=read_numerical(source["summary"]) if source.get("summary") else None,
                qualification_branch=qualification_branch, spin_surface=params.get('spin_surface'))
            points.append({"plan": key, "instance": deepcopy(model["instance"]),
                'availability': 'retained_sector_union' if union else request['availability'],
                "run_status": source.get("status", "not_run"),
                "prediction_status": view["status"], "hypothesis_analysis": view.get("hypothesis_analysis")})
            dependencies[key + ":plan"] = plan_ref
            dependencies[key + ":model"] = model_ref
            dependencies.update({key + ":" + k: source[k]
                                 for k in ("arrays", "summary", "prefixes", "sector_analysis") if k in source})
        result = _dimension_comparison({"quantity": params["quantity"], "status": view["status"],
            "hypothesis_series": points,
            **{k: view[k] for k in ("spin_surface", "spin_convention", "parity_correspondence") if k in view},
            "predicted_dimension": view.get("predicted_dimension"), "genus": params.get("genus", 1),
            "prediction_assumptions": view.get("prediction_assumptions"),
            "original_size_request": deepcopy(study["request"]), "ground_state_degeneracy": None, "bulk_gap": None,
            "scientific_scope": "Hypothesis-conditioned finite spectra for every instance in the frozen size study; no new fit, geometry-family identification or phase inference. All competing prefixes remain in their original bound catalogues."})
    elif sources and (len(sources) == 1 or params['quantity'] != 'closed_surface_dimension'):
        source = sources[0]
        result = finite_quantity_comparison(params["quantity"], predicted, json.loads(session.resources[observation]),
            read_numerical(source["model"]), genus=params.get("genus", 1),
            correspondence=params.get('correspondence'), tolerance=params.get('tolerance'),
            qualification_branch=qualification_branch, spin_surface=params.get('spin_surface'),
            numerical_summary=read_numerical(source["summary"])
                if params["quantity"] == "closed_surface_dimension" and source.get("summary") else None)
        dependencies = {(str(i)+':'+k if len(sources) > 1 else k): row[k]
                        for i, row in enumerate(sources) for k in ('model', 'arrays', 'summary', 'prefixes') if k in row}
    else:
        raise ValueError("Select an original prefix catalogue, sector or size analysis, or bound TEE/modular measurement from this study.")
    if params['quantity'] == 'modular_data':
        # Physical interpretations were made before this target-aware context.
        # Retain every recorded selection without using the target to replace
        # it or suppress the original alternative vacuum branches.
        result['numerical_interpretations'] = []
        for ref in analysis_refs:
            for interpretation in read_numerical(ref).get('modular_interpretations', []):
                measured = experiment_reference(ref['resource'], interpretation['measurement'])
                if 'inputs/'+mapping[measured['resource']]['name'] == observation:
                    result['numerical_interpretations'].append({**deepcopy(interpretation),
                        'measurement': measured, 'analysis': deepcopy(ref)})
                    dependencies['interpretation:'+ref['resource']] = ref
    return _retain_quantity(params, session, result, predicted, dependencies)


def _retain_quantity(params, session, result, predicted, dependencies):
    """Use the same original-input ledger and cold reader for every quantity."""
    observation, prediction = params['observation'], params['prediction']
    qualification_branch = params.get('qualification_branch') or predicted.get('physical', {}).get('branch')
    if qualification_branch is None and predicted.get('scope') == 'selected_spin_torus':
        qualification_branch = 'spin_torus'
    if qualification_branch is not None:
        from autotqft.realization.tqft_qualification import select_branch
        result['qualification_selection'] = select_branch(predicted, qualification_branch)
    origin = session.predictions.origin(prediction)
    result.update(request=deepcopy(params),
        observation={"resource": observation, **binding(session.resources[observation])},
        prediction={"resource": prediction, **binding(session.resources[prediction])},
        prediction_origin=origin, targets_selected_category=origin == "topological_qualification",
        data_dependencies=dependencies,
        qualification="Deterministic comparison of retained quantities; physical interpretation and numerical producer qualification remain separate.")
    ref = session.store("quantities/q%04d.json" % (len(session.ledger["quantity_comparisons"])+1), json_text(result).encode())
    session.kinds[ref["resource"]] = "quantity_comparison"
    session.ledger["quantity_comparisons"].append(ref)
    return {**ref, "status": result["status"], "scope": result["scientific_scope"],
            **({"hypothesis_analysis": deepcopy(result["hypothesis_analysis"])}
               if "hypothesis_analysis" in result else {}),
            **({"hypothesis_series": deepcopy(result["hypothesis_series"])}
               if "hypothesis_series" in result else {})}


RELATIONS = ["compatible", "tension", "unresolved", "not_measured", "inapplicable"]

# The existing NUMERICAL_EVIDENCE_ASSESSMENT@v1 axes in docs/CORE_MODEL.md.
ASSESSMENT_AXES = {
    "direction": ["SUPPORTS_TARGET", "DISFAVORS_TARGET", "MIXED_EVIDENCE", "NO_DIRECTIONAL_EVIDENCE", "NOT_ASSESSED"],
    "discrimination": ["DISTINGUISHES_TARGET_WITHIN_TESTED_SET", "COMPATIBLE_WITH_MULTIPLE_HYPOTHESES",
                       "TARGET_NOT_COMPATIBLE", "NO_VALID_COMPARISON", "NOT_ASSESSED"],
    "robustness": ["ROBUST_ACROSS_REGISTERED_ANALYSES", "ANALYSIS_SENSITIVE", "CONFLICTING_ANALYSES", "NOT_ASSESSED"],
    "data_adequacy": ["ADEQUATE_FOR_REGISTERED_PROTOCOL", "INSUFFICIENT_DATA", "OUT_OF_DOMAIN",
                      "INVALID_OR_CORRUPT_DATA", "NOT_ASSESSED"],
}

SUMMARY = {"type": "object", "additionalProperties": False,
           "required": ["hypothesis", "scope", "assessment", "evidence_strength", "reasoning", "limitations"],
           "properties": {**{key: TEXT for key in (
               "hypothesis", "scope", "evidence_strength", "reasoning", "limitations")},
               "assessment": {"type": "object", "additionalProperties": False,
                              "required": list(ASSESSMENT_AXES),
                              "properties": {key: {"type": "string", "enum": values}
                                             for key, values in ASSESSMENT_AXES.items()}}},
           "description": "Candidate-level interpretation of the stated physical hypothesis at its declared scope. "
                          "Direction is not a vote over comparison rows: numerical quality or applicability failures "
                          "can weaken or remove support without supplying contrary physical evidence. "
                          "A physical tension needs an applicable prediction and discrepancy accounting for "
                          "numerical uncertainty and finite-size limitations. "
                          "Describe evidence strength with its basis; no acceptance score or calibrated probability is implied."}

CITATION_KINDS = {
    "target_resources": ("category", "target", "physical_interpretation", "topological_qualification", "reference", "numerical_evidence", "blind_feedback"),
    "evidence_resources": ("blind_feedback", "numerical_evidence", "reference", "quantity_comparison"),
}

CLAIM = {"type": "object", "additionalProperties": False,
         "required": ["claim", "assumptions", "relation", "reasoning", "limitations", "target_resources", "evidence_resources"],
         "properties": {"claim": TEXT, "assumptions": TEXT, "reasoning": TEXT, "limitations": TEXT,
                        "relation": {"type": "string", "enum": RELATIONS},
                        **{field: {**REFS, "description": "Available resource IDs with kinds: " + ", ".join(kinds) + "."}
                           for field, kinds in CITATION_KINDS.items()}}}


ALTERNATIVE = {"type": "object", "additionalProperties": False,
    "required": ["hypothesis_resource", "comparison_indices", "result"],
    "properties": {"hypothesis_resource": TEXT,
        "comparison_indices": {"type": "array", "minItems": 1, "uniqueItems": True,
                               "items": {"type": "integer", "minimum": 0}},
        "result": {"type": "string", "enum": ["compatible", "disfavored", "not_distinguished", "unresolved"]},
        "summary": SUMMARY,
        "origin": {"type": "string", "enum": ["supplied_before_study", "post_hoc", "unknown"],
                   "description": "Declared relative to the current numerical study. A prepared research input can precede it while depending on older data; preserve that history dependence in scope. This is not proof of prospective registration or independence."},
        "registered_analyses": REGISTERED_ANALYSES}}


def check_summary(summary, rows, selected):
    """Check factual prerequisites on one hypothesis's own comparison rows."""
    axes = summary['assessment']
    relations = {row['relation'] for row in rows}
    required = {"SUPPORTS_TARGET": {"compatible"}, "DISFAVORS_TARGET": {"tension"},
                "MIXED_EVIDENCE": {"compatible", "tension"}}.get(axes["direction"], set())
    if not required <= relations:
        raise ValueError("Directional summary lacks its stated compatible/tension comparisons.")
    if axes["discrimination"] == "TARGET_NOT_COMPATIBLE" and "tension" not in relations:
        raise ValueError("Target incompatibility requires a scoped tension comparison.")
    if axes["robustness"] == "ROBUST_ACROSS_REGISTERED_ANALYSES" and len(selected) < 2:
        raise ValueError("Robustness across registered analyses requires at least two actual analysis records.")
    if axes["data_adequacy"] == "ADEQUATE_FOR_REGISTERED_PROTOCOL" and not selected:
        raise ValueError("Protocol adequacy requires explicit frozen analysis records; it cannot imply a general phase protocol.")


def assessment_facts(params, session):
    """Require recorded objects behind strong labels, without grading physics."""
    rows = params["comparisons"]
    actual = {ref['resource'] for ref in analysis_resources(session)}
    supplied = {'inputs/'+ref['name'] for original, ref in session.index['numerical_resources'].items()
                if original.startswith(('inputs/', 'history/'))}

    def registered(keys):
        if len(set(keys)) != len(keys) or not set(keys) <= actual:
            raise ValueError("Registered analyses must name distinct frozen numerical size/sector analysis records from describe.registered_analysis_resources.")
        return [{"resource": key, **binding(session.resources[key])} for key in keys]

    selected = registered(params.get('registered_analyses', []))
    tested, seen = [], set()
    for alternative in params.get("tested_alternatives", []):
        key = alternative["hypothesis_resource"]
        identity = (key, alternative.get('summary', {}).get('hypothesis'))
        kind = session.kinds.get(key)
        if kind not in {'reference', 'numerical_evidence', 'blind_feedback'} or identity in seen:
            raise ValueError("Each tested alternative needs a distinct hypothesis with an available source.")
        if (kind != 'reference' or alternative['result'] == 'compatible') and 'summary' not in alternative:
            raise ValueError('A new or compatible alternative needs its own scoped assessment.')
        if 'summary' in alternative and 'origin' not in alternative:
            raise ValueError('An alternative assessment must state its declared origin.')
        # Current inputs include retained history. Their earlier data dependence
        # does not make them outputs of this study or establish independence.
        if kind != 'reference' and key not in supplied and alternative.get('origin') == 'supplied_before_study':
            raise ValueError('A current numerical output is not a hypothesis supplied before the study.')
        seen.add(identity)
        indices = [int(i) for i in alternative["comparison_indices"]]
        if any(i >= len(rows) or key not in rows[i]["target_resources"] for i in indices):
            raise ValueError("Each alternative must cite comparison rows for that hypothesis (zero-based indices).")
        if any(not rows[i]["evidence_resources"] for i in indices):
            raise ValueError("A tested alternative requires actual frozen evidence citations.")
        if alternative["result"] == "disfavored" and not any(rows[i]["relation"] == "tension" for i in indices):
            raise ValueError("A disfavored alternative requires a scoped tension comparison.")
        if alternative['result'] == 'compatible' and not any(rows[i]['relation'] == 'compatible' for i in indices):
            raise ValueError('A compatible alternative requires its own compatible comparison.')
        registered_alternative = registered(alternative.get('registered_analyses', []))
        if 'summary' in alternative:
            check_summary(alternative['summary'], [rows[i] for i in indices], registered_alternative)
        tested.append({**alternative, 'origin': alternative.get('origin', 'unknown'),
            'registered_analyses': registered_alternative,
            "hypothesis_resource": {"resource": key, **binding(session.resources[key])}})
    target_indices = _target_indices(rows, tested, session.kinds)
    if not target_indices:
        raise ValueError('The original target requires its own comparison rows.')
    check_summary(params['summary'], [rows[i] for i in target_indices], selected)
    citations = discrimination_citations(params)
    if citations is not None:
        quantities = {ref['resource']: json.loads(session.resources[ref['resource']])
                      for ref in session.ledger['quantity_comparisons'] if ref['resource'] in citations}
        _check_discrimination(params['summary'], rows, tested, target_indices, quantities, session.resources, session.kinds,
                              predictions=getattr(session, 'predictions', None))
    return {"registered_analyses": selected, 'target_comparison_indices': target_indices,
            "tested_alternatives": tested}


def _target_indices(rows, tested, kinds):
    alternative_indices = {i for item in tested for i in item['comparison_indices']}
    return [i for i, row in enumerate(rows) if i not in alternative_indices or
            any(kinds.get(key) in {'category', 'target', 'physical_interpretation', 'topological_qualification'}
                for key in row['target_resources'])]


def discrimination_citations(record):
    """Only cited comparisons can support a claim. None means no such claim was made."""
    if any(item.get('summary', {}).get('assessment', {}).get('discrimination') ==
           'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
           for item in (record, *record.get('tested_alternatives', []))):
        return {ref if isinstance(ref, str) else ref['resource']
                for row in record['comparisons'] for ref in row['evidence_resources']}
    return None


def check_retained_discrimination(record, quantities, kinds, resources):
    """Apply the same evidence requirements after checking the original citations."""
    rows = [{**row, **{field: [ref['resource'] for ref in row[field]] for field in CITATION_KINDS}}
            for row in record['comparisons']]
    tested = record.get('tested_alternatives', [])
    _check_discrimination(record['summary'], rows, tested, _target_indices(rows, tested, kinds),
                          quantities, resources, kinds)


def _spectrum_identity(value, plan):
    """Identify each point by the bound spectrum and model, independent of its container."""
    prefix = '' if plan is None else plan + ':'
    refs = value.get('data_dependencies')
    if refs is None:
        # An unwrapped finite spectrum has no cross-container association.
        source = value['observation']
        return source.get('sha256', source['resource']), plan
    model = refs.get(prefix + 'model', {})
    spectra = [refs[prefix + field] for field in ('prefixes', 'sector_analysis') if prefix + field in refs]
    if len(spectra) != 1 or not model.get('sha256') or not spectra[0].get('sha256'):
        return None
    return model['sha256'], spectra[0]['sha256']


def _measurement_coordinate(source, path, document, mapping, resources):
    """Recover the producer's measurement and vacuum branch behind a copied field."""
    from autotqft.realization.numerical_program import experiment_reference

    if path[:1] == ('modular_interpretations',):
        row = document['modular_interpretations'][int(path[1])]
        source = experiment_reference(source['resource'], row['measurement'])
        entry = mapping[source['resource']]
        raw = resources['inputs/' + entry['name']]
        if binding(raw) != {k: source[k] for k in ('sha256', 'byte_count')}:
            raise ValueError('A modular interpretation lost its bound measurement.')
        measurement = json.loads(raw)
        if measurement['request']['kind'] == 'mapping_class':
            return (source['resource'], source['sha256'], row['vacuum_column'], path[-1])
        path = ('result', path[-1])
    if path[:2] == ('result', 'candidates'):
        row = document['result']['candidates'][int(path[2])]
        return (source['resource'], source['sha256'], row['vacuum_column'], path[-1])
    return (source['resource'], source['sha256'], *path)


def _check_discrimination(summary, rows, tested, target_indices, quantities, resources, kinds, *, predictions=None):
    """Require a usable comparison on each side of an exclusion, including on replay."""
    from autotqft.realization.tqft_qualification import PredictionSources
    predictions = predictions or PredictionSources(kinds, resources)
    subjects = {}

    def targets_original(source):
        if source not in subjects:
            subjects[source] = predictions.origin(source) in {'target', 'topological_qualification'}
        return subjects[source]

    direction = summary['assessment']['direction']
    hypotheses = [{'summary': summary, 'comparison_indices': target_indices,
                   'result': 'disfavored' if direction == 'DISFAVORS_TARGET' else 'unresolved'}, *tested]

    def evidence_for(item, relation=None):
        # A raw citation can explain a comparison. Its filename, kind or
        # novelty cannot establish that an observation tested this hypothesis.
        alternative = item.get('hypothesis_resource', {}).get('resource')
        cited = set()
        for index in item['comparison_indices']:
            row = rows[int(index)]
            if relation and relation != row['relation']:
                continue
            for key in quantities.keys() & set(row['evidence_resources']):
                record = quantities[key]
                source = record.get('prediction', {}).get('resource')
                if source is None:
                    continue
                if alternative is not None:
                    if resources[source] != resources[alternative]:
                        continue
                elif not targets_original(source):
                    continue
                cited.add(key)
        return cited

    original_predictions = {}
    mapping = json.loads(resources.get('inputs/handoff.json', b'{}')).get('numerical_resources', {})

    def compared_predictions(value):
        # A read view of quantities actually compared, not a new certificate.
        # Directions and label orders have already been applied to predictions.
        # Unmeasured data, prose, receipt identities and unavailable branches
        # supply no discrimination. Paths distinguish observations in one file.
        request = value.get('request', {})
        path = tuple(request.get('observation_path', []))
        selected = value.get('data_dependencies', {}).get('selected_observation')
        paths = request.get('observation_paths', {})
        if selected:
            try:
                document = json.loads(resources[value['observation']['resource']])
                entry = mapping[selected['resource']]
                if 'inputs/' + entry['name'] != value['observation']['resource']:
                    return {}
                _selected_observation(document, request, selected['resource'],
                                      extracted_paths=entry.get('extracted_paths', ()))
                paths = {part: _measurement_coordinate(selected, tuple(steps), document, mapping, resources)
                         for part, steps in paths.items()}
                if not paths:
                    path = _measurement_coordinate(selected, path, document, mapping, resources)
            except (ValueError, KeyError, IndexError, TypeError):
                return {}
        if value['quantity'] == 'modular_data':
            return {(row['vacuum_column'], name): row[name]['predicted']
                    for row in value.get('branches', []) if row['status'] == 'compared_conditionally'
                    for name in ('S', 'relative_twist', 'quantum_dimensions', 'total_quantum_dimension')
                    if name in row and row[name]['predicted'] is not None}
        if value['quantity'] == 'fermion_orbit_data':
            return {(name, tuple(paths.get(name, [*path, name]))): row['predicted']
                    for name, row in value['quantities'].items() if row['status'] == 'compared_conditionally'}
        if value['status'] not in {'compared', 'compared_conditionally'}:
            return {}
        if value['quantity'] == 'closed_surface_dimension':
            return _dimension_evidence(value, resources)
        if value['quantity'] == 'tee_gamma':
            return _entropy_evidence(value)
        period, predicted = value['comparison_period'], value['predicted']
        if value['quantity'] == 'spin_mapping_class':
            predicted = _spin_map_identity(value)
        elif period is not None or value['quantity'] == 'chiral_central_charge':
            source = (value['prediction']['resource'], request.get('qualification_branch'))
            if source not in original_predictions:
                original_predictions[source] = _prediction_parts(
                    json.loads(resources[source[0]]), source[1])[0]
            data = original_predictions[source]
            if data is None or (value['quantity'] == 'chiral_central_charge' and
                    data.get(CHARGE_CONVENTIONS[value['correspondence']['meaning']][0]) is None):
                return {}
            exact, period = _selected_scalar_prediction(value['quantity'], data,
                                                        value['correspondence'])
            periods = (SPIN_PERIODS if value['quantity'] == 'topological_spins' else
                       [modulus for _, modulus in CHARGE_CONVENTIONS.values()])
            return _residue_coordinates(path, exact, period, periods)
        # Operation/sector/parity are hypotheses about these same measured
        # entries, not independent observations. Keep them in the original
        # result, without granting their names discrimination power here.
        return {(path, period): predicted}

    prediction_views = {}

    def cited_predictions(evidence, *, alternative=False):
        groups = {}
        for key in evidence & quantities.keys():
            value = quantities[key]
            if key not in prediction_views:
                prediction_views[key] = compared_predictions(value)
            if value['quantity'] == 'closed_surface_dimension':
                for plan, q in prediction_views[key].items():
                    spectrum = _spectrum_identity(value, plan)
                    if spectrum is not None:
                        group = (value['quantity'], spectrum)
                        groups.setdefault(group, []).append({(*group, 'dimension'): q})
                continue
            # For selected quantities the coordinate already identifies the
            # original measurement, even when cited through its analysis.
            observation = value['observation']
            source = (None if 'selected_observation' in value.get('data_dependencies', {}) else
                      observation.get('sha256', observation['resource']))
            group = (value['quantity'], source)
            groups.setdefault(group, []).append({(*group, field): predicted
                for field, predicted in prediction_views[key].items()})
        views = []
        for records in groups.values():
            if not alternative:
                views.extend(records)
                continue
            combined, conflicts = {}, set()
            for record in records:
                for coordinate, predicted in record.items():
                    if coordinate in combined and combined[coordinate] != predicted:
                        conflicts.add(coordinate)
                    combined[coordinate] = predicted
            # Join whole compatible views, not individually unambiguous values.
            # A joint view with a conflict cannot donate its other coordinates
            # to the competing view: that would invent a third correspondence.
            # Independent compatible observations can still join despite a
            # conflict elsewhere in the same resource.
            if not conflicts:
                views.append(combined)
            else:
                common = {key: value for record in records if not conflicts.intersection(record)
                          for key, value in record.items()}
                views.extend(record | common for record in records)
        return views

    for ordinal, hypothesis in enumerate(hypotheses):
        if hypothesis.get('summary', {}).get('assessment', {}).get('discrimination') != 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET':
            continue
        competitors = [item for i, item in enumerate(hypotheses) if i != ordinal]
        if (not competitors or any(item['result'] != 'disfavored' for item in competitors) or
                not any(rows[int(i)]['relation'] == 'compatible' for i in hypothesis['comparison_indices'])):
            raise ValueError('Distinguishing a target requires explicit tested alternatives and their scoped exclusions.')
        focal = cited_predictions(evidence_for(hypothesis))
        compatible = cited_predictions(evidence_for(hypothesis, 'compatible'))

        def measurement(key):
            # Modulus is the strength of a constraint on the same measured
            # scalar or vector. Other keys identify individual observables.
            quantity, source, coordinate = key
            if quantity in ('chiral_central_charge', 'topological_spins'):
                coordinate = coordinate[0]
            return quantity, source, coordinate

        measured = {measurement(key) for view in compatible for key in view}

        def covered_by_target(record):
            # Only common measurements test the contrast. A joint view
            # conflicting on a shared coordinate contributes none of that
            # view, so incompatible correspondences cannot be spliced.
            required = {key for key in record if measurement(key) in measured}
            covered = set()
            for target in focal:
                shared = required & target.keys()
                if all(record[key] == target[key] for key in shared):
                    covered.update(shared)
            return covered == required

        for item in competitors:
            alternative = cited_predictions(evidence_for(item, 'tension'), alternative=True)
            if all(covered_by_target(record) for record in alternative):
                raise ValueError('Equal measured coarse predictions or unavailable comparisons do not distinguish the supplied alternatives. '
                                 'Cite a usable quantity comparison for each hypothesis on a common measurement.')


@verb({"summary": SUMMARY, "comparisons": {"type": "array", "items": CLAIM, "minItems": 1},
       "alternatives": TEXT, "missing_evidence": TEXT, "feedback": TEXT,
       "registered_analyses": REGISTERED_ANALYSES, "tested_alternatives": {"type": "array", "items": ALTERNATIVE}},
      ("summary", "comparisons", "alternatives", "missing_evidence", "feedback"))
def assess(params, session):
    """Freeze a scoped candidate summary, comparisons and alternatives; no phase or admission verdict.

    The summary must account for every comparison and remaining limitation.
    Compatible observations need not identify a TQFT. Evidence strength describes
    this hypothesis at this scope, never a count of passed checks or model confidence.
    """
    if session.ledger["assessment"] is not None:
        raise ValueError("Comparison is frozen; a later assessment needs a fresh session.")
    facts = assessment_facts(params, session)
    comparisons = deepcopy(params["comparisons"])
    for ordinal, row in enumerate(comparisons):
        for field, kinds in CITATION_KINDS.items():
            refs = []
            for key in row[field]:
                if key not in session.resources or session.kinds.get(key) not in kinds:
                    raise ValueError("Comparison must cite available resources of the declared kind. "
                                     f"Row {ordinal}, {field}: {key!r} has kind {session.kinds.get(key)!r}; "
                                     f"allowed kinds are {sorted(kinds)}.")
                refs.append({"resource": key, **binding(session.resources[key])})
            row[field] = refs
    record = {"role": "target_aware_comparison", "input_binding": session.ledger["input_binding"],
              "proposal": session.index["proposal"],
              "original_analysis": session.index["numerical"]["analysis"],
              "all_numerical_runs": session.index["numerical"]["runs"],
              "exposure": "Target, proposal and frozen numerical data; no new numerical execution.",
              **params, **facts, "comparisons": comparisons,
              "quantity_comparisons": deepcopy(session.ledger["quantity_comparisons"]),
              "assessment_checks": "Structure, bindings and factual presence only. Registered analyses are frozen numerical operations, not proof of prospective registration, independence, physical adequacy or TQFT identification.",
              "authority": "target_informed_interpretation_not_phase_or_admission_verdict"}
    ref = session.store("assessment.json", json_text(record).encode())
    session.ledger["assessment"] = ref
    return {**ref, "status": "frozen", "comparison_count": len(comparisons)}
