#!/usr/bin/env python3
"""Run the first matched 4+4 braided-TY V4 calibration.

The deterministic arm takes the first four canonical parameter points.  The
main-agent structural arm takes four points that cover all bicharacter matrices
and balance each sign axis two-to-two.  Point 16, whose representative
ordinary/Atlas/SP2 outcome was already available, is excluded from both arms.

All sixteen candidate/payload files are frozen before the first verifier call.
The thin executor then reuses the ordinary verifier, logical N/F/R replay, and
SP2 identity owners.  It embeds complete N/F/R bytes only for terminal slots;
an observation grants no method, equivalence, novelty, or lifecycle verdict.
Execution is sequential, ephemeral, and deliberately non-resumable.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
import tempfile
from types import MappingProxyType

import canonical_identity as CI
import db_schema as DBS
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_braided_tambara_yamagami_v4 as CONSTRUCTOR
import theory_candidate as CANDIDATE
import theory_symmetry_pointed_bicharacter_method_experiment as METHOD


SELECTION_SCHEMA = (
    "symmetry-braided-ty-v4-first-calibration-selection@v1-candidate")
OBSERVATION_SCHEMA = (
    "symmetry-braided-ty-v4-first-calibration-observation@v1-candidate")
EXPERIMENT_KEY = "braided-ty-v4-first-matched-calibration"
CONTROL_RULESET = "braided-ty-v4-canonical-first-four@v1"
GUIDED_RULESET = "braided-ty-v4-balanced-structural-selection@v1"
CONTROL_ORDINALS = (1, 2, 3, 4)
GUIDED_ORDINALS = (8, 29, 35, 58)
KNOWN_PROBE_ORDINAL = 16
FROZEN_SELECTION_ID = (
    "braided-ty-v4-calibration-selection-sha256-"
    "3fc0ca4fbd8c71bf2f89d0dcb0e6da23910ee69acd2a3e5c9374763a235f04a4")
FROZEN_CANDIDATE_IDS = MappingProxyType({
    "deterministic_control": (
        "theory-candidate-sha256:446d103d07bd41206c9160ef8a8e11b7bb43d8a09a347c9e90a2bbbeed23bfd4",
        "theory-candidate-sha256:efa2f667f05861e6e3d9571594e263086b841f0eed89fa81e4f0dc2cd5d0efeb",
        "theory-candidate-sha256:6e4151dc27c708961e4a476ed607ee6cdec617bf333b7bd939b30b00a8b7467c",
        "theory-candidate-sha256:4a98b0342eb564084852d5a8e374558986250b8c24daa7e2796476ed9df1dfec",
    ),
    "main_agent_structural": (
        "theory-candidate-sha256:3fcaad03b411525eb0ee33f300bead135f1fdec3f960864052e05543cfd612a7",
        "theory-candidate-sha256:10db9607d1877090afb4c4427a19469fc310073a896dd3382db2f0043d407c58",
        "theory-candidate-sha256:5d990ce15d2a537b9e0546993c711c127ee68b7a7ef8eaa83d0b856e60b74d60",
        "theory-candidate-sha256:86fa979f4e60de97688d6776130941ce69582a5d2b327022497b1408fb669f34",
    ),
})
_DOMAIN = b"autoTQFT\0braided-ty-v4-first-calibration@v1\0"
_SELECTION_PREFIX = "braided-ty-v4-calibration-selection-sha256-"
_OBSERVATION_PREFIX = "braided-ty-v4-calibration-observation-sha256-"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_ARMS = ("deterministic_control", "main_agent_structural")
_EXACT_REJECTION_DISPOSITIONS = frozenset({
    "PARAMETER_REJECTED", "EXACT_VERIFIER_REJECTED"})
_UNRESOLVED_DISPOSITIONS = frozenset({
    "VERIFIER_NORMAL_RETURN_UNRESOLVED", "OPERATIONAL_UNRESOLVED",
    "IDENTITY_DISAGREEMENT_UNRESOLVED"})
_RESOURCE_SUM_FIELDS = (
    "elapsed_ns", "process_tree_cpu_ns", "proposal_constructor_invocations",
    "ordinary_verifier_invocations", "logical_validity_replay_invocations",
    "identity_kernel_invocations", "solver_invocations",
)
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_llm_share_authority": False,
    "permanent_proposer_role_authority": False,
})


class FirstBraidedTYV4CalibrationRejected(ValueError):
    """The pre-verification TY V4 selection or frozen inputs changed."""


def _reject(message):
    raise FirstBraidedTYV4CalibrationRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FirstBraidedTYV4CalibrationRejected(
            "first TY V4 calibration value is not exact JSON") from exc


def _content_id(prefix, kind, body):
    digest = hashlib.sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" +
        CI.canonical_bytes(body)).hexdigest()
    return prefix + digest


def _selected_rows(ordinals):
    parameters = CONSTRUCTOR.all_parameters()
    rows = []
    for slot, ordinal in enumerate(ordinals, 1):
        parameter = parameters[ordinal - 1]
        body = parameter["body"]
        checks = CONSTRUCTOR.construct(parameter)["body"]["structural_checks"]
        rows.append({
            "slot": slot,
            "point_ordinal": ordinal,
            "parameter_id": parameter["parameter_id"],
            "matrix_code": body["matrix_code"],
            "tau_sign": body["tau_sign"],
            "generator_delta_signs": body["generator_delta_signs"],
            "epsilon_sign": body["epsilon_sign"],
            "pre_verification_structural_profile": {
                "sigma1_zeta8_exponents": checks[
                    "sigma1_zeta8_exponents"],
                "sigma3_zeta8_exponents": checks[
                    "sigma3_zeta8_exponents"],
                "nonrational_coordinate_count": checks[
                    "nonrational_coordinate_count"],
            },
        })
    return rows


def _selection_body():
    stratum_reference, _stratum_raw = CONSTRUCTOR.stratum_reference()
    return {
        "authority": "committed_pre_verification_selection_no_scientific_verdict",
        "experiment_key": EXPERIMENT_KEY,
        "stratum": stratum_reference,
        "proposal_slots_per_arm": 4,
        "deterministic_control": {
            "producer_kind": "deterministic_enumerator",
            "producer_ruleset": CONTROL_RULESET,
            "selection_rule": "first-four-canonical-stratum-points",
            "point_ordinals": list(CONTROL_ORDINALS),
            "selected_points": _selected_rows(CONTROL_ORDINALS),
        },
        "main_agent_structural": {
            "producer_kind": "main_agent",
            "producer_ruleset": GUIDED_RULESET,
            "selection_rule": (
                "cover-four-bicharacter-matrices-and-balance-each-sign-axis"),
            "point_ordinals": list(GUIDED_ORDINALS),
            "selected_points": _selected_rows(GUIDED_ORDINALS),
            "proposal_only_hypothesis": (
                "balanced matrix-and-sign coverage may increase distinct "
                "terminal SP2 identity yield per proposal slot"),
        },
        "pre_verification_information_boundary": {
            "all_selected_parameter_and_complete_nfr_bytes_available": True,
            "selected_point_local_formula_checks_available": True,
            "selected_point_ordinary_verifier_outcomes_available": False,
            "selected_point_atlas_replay_outcomes_available": False,
            "selected_point_sp2_identities_available": False,
            "known_representative_point_ordinal": KNOWN_PROBE_ORDINAL,
            "known_representative_point_excluded_from_both_arms": True,
            "known_representative_ordinary_atlas_sp2_available": True,
            "external_database_rows_available": False,
            "prior_product_catalogue_available": False,
            "equal_hidden_inference_compute_attested": False,
        },
        "known_literature_family_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def selection_document():
    body = _selection_body()
    return validate_selection({
        "schema": SELECTION_SCHEMA,
        "selection_id": _content_id(
            _SELECTION_PREFIX, "SELECTION", body),
        "body": body,
    })


def validate_selection(document):
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "selection_id", "body"} or
            exact.get("schema") != SELECTION_SCHEMA or
            exact.get("body") != _selection_body() or
            exact.get("selection_id") != FROZEN_SELECTION_ID or
            exact.get("selection_id") != _content_id(
                _SELECTION_PREFIX, "SELECTION", exact.get("body"))):
        _reject("first TY V4 calibration selection changed")
    return exact


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("first TY V4 input write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except OSError as exc:
        raise FirstBraidedTYV4CalibrationRejected(
            "first TY V4 input could not be frozen") from exc
    return raw


def _candidate(root, arm, slot, parameter, producer_kind, ruleset):
    stem = "%s-%02d" % (arm, slot)
    payload_file = stem + "-parameter.json"
    parameter_raw = _write_new(root / payload_file, parameter)
    envelope = CANDIDATE.build_envelope(
        os.fspath(root), payload_file, "structured_ansatz",
        "application/json", CONSTRUCTOR.PARAMETER_SCHEMA,
        "symmetry_coordinate", producer_kind, ruleset, "scalar@v1",
        "braided_fusion_category", ["object_existence"])
    envelope_raw = _write_new(root / (stem + "-candidate.json"), envelope)
    return {
        "slot": slot,
        "point_ordinal": parameter["body"]["point_ordinal"],
        "parameter_id": parameter["parameter_id"],
        "parameter_byte_count": len(parameter_raw),
        "parameter_sha256": hashlib.sha256(parameter_raw).hexdigest(),
        "candidate_record_id": envelope["candidate_record_id"],
        "candidate_byte_count": len(envelope_raw),
        "candidate_sha256": hashlib.sha256(envelope_raw).hexdigest(),
        "candidate_raw": envelope_raw,
    }


def materialize_inputs(root_directory):
    root = Path(root_directory)
    if not root.is_dir() or any(root.iterdir()):
        _reject("first TY V4 input root must be one empty directory")
    parameters = CONSTRUCTOR.all_parameters()
    if len(parameters) != 64 or [
            parameter["body"]["point_ordinal"]
            for parameter in parameters] != list(range(1, 65)):
        _reject("braided TY V4 parameter denominator changed")
    control = tuple(
        _candidate(
            root, "deterministic", slot, parameters[ordinal - 1],
            "deterministic_enumerator", CONTROL_RULESET)
        for slot, ordinal in enumerate(CONTROL_ORDINALS, 1))
    guided = tuple(
        _candidate(
            root, "main-agent", slot, parameters[ordinal - 1],
            "main_agent", GUIDED_RULESET)
        for slot, ordinal in enumerate(GUIDED_ORDINALS, 1))
    if len(tuple(root.iterdir())) != 16:
        _reject("first TY V4 calibration did not freeze all sixteen files")
    selection = selection_document()
    for arm, rows, selected in (
            ("deterministic_control", control,
             selection["body"]["deterministic_control"]),
            ("main_agent_structural", guided,
             selection["body"]["main_agent_structural"])):
        if (
                [row["point_ordinal"] for row in rows] !=
                    selected["point_ordinals"] or
                [row["parameter_id"] for row in rows] != [
                    row["parameter_id"]
                    for row in selected["selected_points"]] or
                tuple(row["candidate_record_id"] for row in rows) !=
                    FROZEN_CANDIDATE_IDS[arm]):
            _reject("first TY V4 frozen input crossed " + arm)
    return {
        "selection": selection,
        "deterministic_control": control,
        "main_agent_structural": guided,
    }


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _is_digest(value):
    return (
        type(value) is str and len(value) == 64 and
        all(character in "0123456789abcdef" for character in value))


def _input_bindings(inputs):
    fields = (
        "slot", "point_ordinal", "parameter_id", "parameter_byte_count",
        "parameter_sha256", "candidate_record_id", "candidate_byte_count",
        "candidate_sha256",
    )
    return {
        arm: [
            {field: row[field] for field in fields}
            for row in inputs[arm]
        ]
        for arm in _ARMS
    }


def _validate_bindings(bindings, selection):
    exact = _copy_exact(bindings)
    binding_fields = {
        "slot", "point_ordinal", "parameter_id", "parameter_byte_count",
        "parameter_sha256", "candidate_record_id", "candidate_byte_count",
        "candidate_sha256",
    }
    if type(exact) is not dict or set(exact) != set(_ARMS):
        _reject("first TY V4 frozen binding arms changed")
    selected = validate_selection(selection)["body"]
    for arm in _ARMS:
        rows = exact[arm]
        selected_rows = selected[arm]["selected_points"]
        if (
                type(rows) is not list or len(rows) != 4 or
                any(type(row) is not dict or set(row) != binding_fields
                    for row in rows) or
                [row["slot"] for row in rows] != [1, 2, 3, 4] or
                [row["point_ordinal"] for row in rows] !=
                    selected[arm]["point_ordinals"] or
                [row["parameter_id"] for row in rows] != [
                    row["parameter_id"] for row in selected_rows] or
                tuple(row["candidate_record_id"] for row in rows) !=
                    FROZEN_CANDIDATE_IDS[arm]):
            _reject("first TY V4 frozen binding crossed " + arm)
        for row in rows:
            for field in ("parameter_byte_count", "candidate_byte_count"):
                if type(row[field]) is not int or row[field] <= 0:
                    _reject("first TY V4 frozen byte count changed")
            for field in ("parameter_sha256", "candidate_sha256"):
                if not _is_digest(row[field]):
                    _reject("first TY V4 frozen byte digest changed")
    return exact


def _progress(event):
    try:
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observe_slot(progress, arm, row, state):
    if progress is None:
        return
    if state == "STARTED":
        message = "submitted_bytes_sha256=" + str(
            row["submitted_bytes_sha256"])
    else:
        message = "disposition=%s terminal_success=%s" % (
            row["disposition"],
            "true" if row["terminal_success"] else "false")
    slot = row.get("slot", row.get("ordinal"))
    event = {
        "schema": METHOD.PROGRESS_SCHEMA,
        "lane": "symmetry_braided_ty_v4_first_calibration",
        "context": "MATCHED_" + arm.upper(),
        "phase": "COMPLETE_CATEGORY_PROPOSAL_SLOT",
        "unit_kind": "COMPLETE_CATEGORY_PROPOSAL",
        "unit_id": "%s-slot-%08d" % (arm, slot),
        "unit_ordinal": slot,
        "unit_count": 4,
        "state": state,
        "message": message,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    try:
        progress(_copy_exact(event))
    except Exception:
        return


def _slot_row(arm, frozen, root, environment):
    candidate_raw = frozen["candidate_raw"]
    if (
            not isinstance(candidate_raw, bytes) or
            len(candidate_raw) != frozen["candidate_byte_count"] or
            _sha256(candidate_raw) != frozen["candidate_sha256"]):
        _reject("first TY V4 frozen candidate bytes changed before execution")
    expected_origin = {
        "coordinate_lane": "symmetry_coordinate",
        "producer_kind": (
            "deterministic_enumerator"
            if arm == "deterministic_control" else "main_agent"),
        "producer_ruleset": (
            CONTROL_RULESET
            if arm == "deterministic_control" else GUIDED_RULESET),
    }

    def load_frozen(raw, candidate_root):
        (
            candidate, _candidate_reference, exact_candidate_raw,
            parameter, _parameter_reference, parameter_raw,
        ) = PROPOSAL._symmetry_parameter_candidate(
            raw, candidate_root, constructor=CONSTRUCTOR,
            label="braided TY V4")
        if (
                exact_candidate_raw != raw or
                candidate["candidate_record_id"] !=
                    frozen["candidate_record_id"] or
                candidate["body"]["origin"] != expected_origin or
                parameter["parameter_id"] != frozen["parameter_id"] or
                parameter["body"]["point_ordinal"] !=
                    frozen["point_ordinal"] or
                len(parameter_raw) != frozen["parameter_byte_count"] or
                _sha256(parameter_raw) != frozen["parameter_sha256"]):
            _reject("first TY V4 frozen candidate crossed its selected slot")
        return candidate, parameter

    row, retained = METHOD._finite_symmetry_slot_row(
        frozen["slot"], candidate_raw, root, environment,
        candidate_loader=load_frozen,
        candidate_validator=lambda _candidate, _parameter: None,
        proposer=PROPOSAL.propose_braided_ty_v4_symmetry_category,
        parameter_rejections=(
            PROPOSAL.ProposalAdapterRejected,
            CONSTRUCTOR.BraidedTYV4Rejected,
        ),
        integrity_reject=_reject)
    terminal_category = None
    if retained is not None:
        spec = CI.loads_exact_json(retained["spec_raw"].decode("utf-8"))
        terminal_category = {
            "arm": arm,
            "slot": row["ordinal"],
            "point_ordinal": frozen["point_ordinal"],
            "parameter_id": row["parameter_id"],
            "proposal_artifact": retained["proposal_artifact"],
            "ordinary_verifier_receipt_id":
                row["ordinary_verifier_receipt_id"],
            "braided_category_identity_id":
                row["braided_category_identity_id"],
            "status": "COMPLETE_EXACT_NFR_ORDINARY_LOGICAL_SP2_VERIFIED",
            "coordinate_counts": {
                "N": len(spec["N"]), "F": len(spec["F"]),
                "R": len(spec["R"]),
            },
            "complete_exact_nfr_presentation": spec,
        }
    return row, terminal_category


def _validate_rows(rows, bindings):
    allowed_codes = {
        point["matrix_code"] for point in
        CONSTRUCTOR.stratum_document()["body"]["parameter_points"]}
    try:
        exact_rows = METHOD._validate_rows(
            rows, expected_slots=4, allowed_matrix_codes=allowed_codes)
    except METHOD.PointedBicharacterMethodExperimentRejected as exc:
        raise FirstBraidedTYV4CalibrationRejected(
            "first TY V4 shared slot contract rejected an observation") from exc
    exact_bindings = _copy_exact(bindings)
    if type(exact_bindings) is not list or len(exact_bindings) != 4:
        _reject("first TY V4 evaluation lost a frozen proposal slot")
    for row, binding in zip(exact_rows, exact_bindings):
        point = CONSTRUCTOR.all_parameters()[binding["point_ordinal"] - 1]
        if (
                row["ordinal"] != binding["slot"] or
                row["submitted_bytes_sha256"] !=
                    binding["candidate_sha256"] or
                row["candidate_record_id"] !=
                    binding["candidate_record_id"] or
                row["parameter_id"] != binding["parameter_id"] or
                row["matrix_code"] != point["body"]["matrix_code"]):
            _reject("first TY V4 slot crossed its frozen input")
    return exact_rows


def _evaluation(arm, rows, bindings):
    exact_rows = _validate_rows(rows, bindings)
    terminal = [row for row in exact_rows if row["terminal_success"]]
    identities = {
        row["braided_category_identity_id"] for row in terminal}
    return {
        "arm": arm,
        "rows": exact_rows,
        "proposal_accounting": {
            "proposal_slot_count": len(exact_rows),
            "complete_exact_nfr_materialization_count": sum(
                row["complete_exact_nfr_materialized"] for row in exact_rows),
            "terminal_complete_verified_slot_count": len(terminal),
            "distinct_terminal_braided_category_identity_count":
                len(identities),
            "terminal_identity_duplicate_slot_count":
                len(terminal) - len(identities),
            "exact_rejection_count": sum(
                row["disposition"] in _EXACT_REJECTION_DISPOSITIONS
                for row in exact_rows),
            "unresolved_count": sum(
                row["disposition"] in _UNRESOLVED_DISPOSITIONS
                for row in exact_rows),
            "terminal_distinct_verified_yield": {
                "numerator": len(identities), "denominator": len(exact_rows)},
        },
        "verification_resource_accounting": {
            field: sum(row["resources"][field] for row in exact_rows)
            for field in _RESOURCE_SUM_FIELDS
        },
        "all_submitted_slots_retained_in_denominator": True,
        "global_solution_family_quotient_computed": False,
        "c6_or_c7_assurance_computed": False,
        "novelty_computed": False,
    }


def _validate_evaluation(evaluation, arm, bindings):
    exact = _copy_exact(evaluation)
    fields = {
        "arm", "rows", "proposal_accounting",
        "verification_resource_accounting",
        "all_submitted_slots_retained_in_denominator",
        "global_solution_family_quotient_computed",
        "c6_or_c7_assurance_computed", "novelty_computed",
    }
    if (
            type(exact) is not dict or set(exact) != fields or
            exact["arm"] != arm or
            exact["all_submitted_slots_retained_in_denominator"] is not True or
            exact["global_solution_family_quotient_computed"] is not False or
            exact["c6_or_c7_assurance_computed"] is not False or
            exact["novelty_computed"] is not False):
        _reject("first TY V4 evaluation scope changed")
    expected = _evaluation(arm, exact["rows"], bindings)
    if exact != expected:
        _reject("first TY V4 evaluation accounting changed")
    return exact


def _comparison(evaluations):
    control = evaluations["deterministic_control"]
    guided = evaluations["main_agent_structural"]
    control_ids = {
        row["braided_category_identity_id"] for row in control["rows"]
        if row["terminal_success"]}
    guided_ids = {
        row["braided_category_identity_id"] for row in guided["rows"]
        if row["terminal_success"]}
    return {
        "proposal_slot_count_per_arm": 4,
        "deterministic_terminal_slot_count": control[
            "proposal_accounting"]["terminal_complete_verified_slot_count"],
        "main_agent_structural_terminal_slot_count": guided[
            "proposal_accounting"]["terminal_complete_verified_slot_count"],
        "deterministic_distinct_identity_count": len(control_ids),
        "main_agent_structural_distinct_identity_count": len(guided_ids),
        "terminal_identity_overlap_count": len(control_ids & guided_ids),
        "deterministic_only_terminal_identity_count":
            len(control_ids - guided_ids),
        "main_agent_structural_only_terminal_identity_count":
            len(guided_ids - control_ids),
        "equal_hidden_inference_compute_attested": False,
        "global_solution_family_quotient_computed": False,
        "novelty_computed": False,
        "permanent_llm_share_selected": False,
        "permanent_proposer_role_selected": False,
    }


def _terminal_category(arm, row, binding, category):
    exact = _copy_exact(category)
    fields = {
        "arm", "slot", "point_ordinal", "parameter_id",
        "proposal_artifact", "ordinary_verifier_receipt_id",
        "braided_category_identity_id", "status", "coordinate_counts",
        "complete_exact_nfr_presentation",
    }
    if (
            type(exact) is not dict or set(exact) != fields or
            exact["arm"] != arm or
            exact["slot"] != row["ordinal"] or
            exact["point_ordinal"] != binding["point_ordinal"] or
            exact["parameter_id"] != row["parameter_id"] or
            exact["ordinary_verifier_receipt_id"] !=
                row["ordinary_verifier_receipt_id"] or
            exact["braided_category_identity_id"] !=
                row["braided_category_identity_id"] or
            exact["status"] !=
                "COMPLETE_EXACT_NFR_ORDINARY_LOGICAL_SP2_VERIFIED" or
            row["terminal_success"] is not True):
        _reject("first TY V4 terminal category crossed its verified slot")
    spec = exact["complete_exact_nfr_presentation"]
    try:
        DBS.validate_spec_v3(spec)
        parameter = CONSTRUCTOR.all_parameters()[
            binding["point_ordinal"] - 1]
        expected_spec = CONSTRUCTOR.construct(parameter)["body"]["spec"]
        spec_raw = CI.canonical_bytes(spec)
        expected_reference = PROPOSAL.CONTRACT.artifact_reference(
            row["proposal_artifact_id"],
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE, spec_raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise FirstBraidedTYV4CalibrationRejected(
            "first TY V4 terminal category is not complete exact N/F/R") from exc
    if (
            spec != expected_spec or
            exact["proposal_artifact"] != expected_reference or
            exact["coordinate_counts"] != {
                "N": len(spec["N"]), "F": len(spec["F"]),
                "R": len(spec["R"])} or
            exact["coordinate_counts"] != {"N": 28, "F": 106, "R": 19}):
        _reject("first TY V4 terminal category bytes changed")
    return exact


def _validate_terminal_categories(categories, evaluations, bindings):
    exact = _copy_exact(categories)
    expected_rows = [
        (arm, row, binding)
        for arm in _ARMS
        for row, binding in zip(
            evaluations[arm]["rows"], bindings[arm])
        if row["terminal_success"]
    ]
    if type(exact) is not list or len(exact) != len(expected_rows):
        _reject("first TY V4 terminal category denominator changed")
    validated = []
    for (arm, row, binding), category in zip(expected_rows, exact):
        validated.append(_terminal_category(arm, row, binding, category))
    return validated


def _observation(inputs, evaluations, terminal_categories):
    bindings = _input_bindings(inputs)
    body = {
        "authority": "ephemeral_exact_paired_calibration_no_verdict",
        "selection": inputs["selection"],
        "frozen_candidate_input_bindings": bindings,
        "evaluations": evaluations,
        "comparison": _comparison(evaluations),
        "terminal_categories": terminal_categories,
        "execution_scope": {
            "all_sixteen_input_files_materialized_before_verification": True,
            "sequential_slot_execution": True,
            "ephemeral_non_resumable_execution": True,
            "complete_nfr_embedded_only_for_terminal_verified_slots": True,
            "unverified_materializations_emitted_as_categories": False,
        },
        "known_literature_family_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_observation({
        "schema": OBSERVATION_SCHEMA,
        "observation_id": _content_id(
            _OBSERVATION_PREFIX, "OBSERVATION", body),
        "body": body,
    })


def validate_observation(document):
    exact = _copy_exact(document)
    body = exact.get("body") if type(exact) is dict else None
    fields = {
        "authority", "selection", "frozen_candidate_input_bindings",
        "evaluations", "comparison", "terminal_categories",
        "execution_scope", "known_literature_family_calibration_not_discovery",
        "scientific_verdict", "authorities",
    }
    expected_scope = {
        "all_sixteen_input_files_materialized_before_verification": True,
        "sequential_slot_execution": True,
        "ephemeral_non_resumable_execution": True,
        "complete_nfr_embedded_only_for_terminal_verified_slots": True,
        "unverified_materializations_emitted_as_categories": False,
    }
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "observation_id", "body"} or
            exact.get("schema") != OBSERVATION_SCHEMA or
            type(body) is not dict or set(body) != fields or
            exact.get("observation_id") != _content_id(
                _OBSERVATION_PREFIX, "OBSERVATION", body) or
            body["authority"] !=
                "ephemeral_exact_paired_calibration_no_verdict" or
            body["execution_scope"] != expected_scope or
            body["known_literature_family_calibration_not_discovery"] is not
                True or
            body["scientific_verdict"] != "NONE" or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("first TY V4 calibration observation boundary changed")
    selection = validate_selection(body["selection"])
    bindings = _validate_bindings(
        body["frozen_candidate_input_bindings"], selection)
    evaluations = body["evaluations"]
    if type(evaluations) is not dict or set(evaluations) != set(_ARMS):
        _reject("first TY V4 evaluation arms changed")
    validated_evaluations = {
        arm: _validate_evaluation(evaluations[arm], arm, bindings[arm])
        for arm in _ARMS
    }
    if body["comparison"] != _comparison(validated_evaluations):
        _reject("first TY V4 comparison accounting changed")
    _validate_terminal_categories(
        body["terminal_categories"], validated_evaluations, bindings)
    return exact


def _run_arm(arm, inputs, root, environment, progress):
    rows = []
    terminal_categories = []
    for frozen in inputs[arm]:
        started = {
            "slot": frozen["slot"],
            "submitted_bytes_sha256": frozen["candidate_sha256"],
        }
        _observe_slot(progress, arm, started, "STARTED")
        try:
            row, terminal = _slot_row(
                arm, frozen, root,
                None if environment is None else dict(environment))
        except Exception:
            failed = {
                **started,
                "disposition": "UNCAUGHT_IMPLEMENTATION_FAILURE",
                "terminal_success": False,
            }
            _observe_slot(progress, arm, failed, "FAILED")
            raise
        rows.append(row)
        if terminal is not None:
            terminal_categories.append(terminal)
        _observe_slot(progress, arm, row, "RETURNED")
    bindings = _input_bindings(inputs)[arm]
    return _evaluation(arm, rows, bindings), terminal_categories


def run(environment=None, progress=_progress):
    """Evaluate the exact frozen inputs without persistence or resume state."""
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-first-calibration-") as temporary:
        inputs = materialize_inputs(temporary)
        evaluations = {}
        terminal_categories = []
        for arm in _ARMS:
            evaluation, categories = _run_arm(
                arm, inputs, temporary, environment, progress)
            evaluations[arm] = evaluation
            terminal_categories.extend(categories)
        return _observation(inputs, evaluations, terminal_categories)


def main():
    sys.stdout.write(CI.canonical_json(run(dict(os.environ))) + "\n")


if __name__ == "__main__":
    main()
