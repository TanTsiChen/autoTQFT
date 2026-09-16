"""Archive-qualified occurrence joins and the original complete SP2 record reader.

The shared identity owner computes and checks all kernels. This owner freshly
reopens every positive F/dependent-R pair, binds every complete occurrence and
returns ordinary ordered values. Completed records retain their original wire
and full mathematical reader; they do not require current producing source.
Identity is not family exhaustion, novelty, admission or a product record.
"""

import hashlib
import os
import sys

from autotqft.evidence.matrix_artifact import F as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
from autotqft.evidence.matrix_artifact import R as R_ARTIFACT
from autotqft.identity import complete_scalar as SCALAR_IDENTITY
from autotqft.evidence import exact_json as CI
import db_schema as DBS
import solver_verifier_causal_category_attempt as ATTEMPT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE


RESULT_SCHEMA = "causal-survivor-scalar-identity@v1-candidate"
KERNEL_SCHEMA = "causal-survivor-scalar-identity-kernel@v1-candidate"
AUTHORITY = (
    "one_archive_qualified_scalar_braided_presentation_orbit_identity_"
    "no_family_quotient_no_novelty_no_admission_no_release_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/autotqft/evidence/matrix_artifact.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/autotqft/identity/complete_scalar.py",
    "prototype/autotqft/identity/lattice.py",
    "prototype/autotqft/identity/spine.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/jl/scalar_identity_driver.jl",
    "prototype/jl/src/ScalarIdentity.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
)
_FUSION_ROUTES = {
    "scalar-pentagon-normal-return-batch@v1",
    "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
}
_BRAIDING_ROUTES = {
    "scalar-hexagon-normal-return-batch@v1",
    "scalar-hexagon-enumeration-normal-return-batch@v1",
}
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "

# The scalar orbit classifier and simultaneous F/R gauge action are the
# theorem inputs for the SP2 key below.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1


class CausalSurvivorIdentityRejected(ValueError):
    """The archive, receipt, presentation, or result binding is malformed."""


class CausalSurvivorIdentityUnavailable(RuntimeError):
    """The configured exact identity kernel could not be started."""


class CausalSurvivorIdentityDisagreement(RuntimeError):
    """Completed exact identity components disagree."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _same_identity(
        left, right, label, *, error_type=CausalSurvivorIdentityRejected):
    try:
        equal = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise error_type(
            label + " is not a complete exact identity") from exc
    if not equal:
        raise error_type(label + " changed")


def _implementation_binding():
    files = []
    for relative in _IMPLEMENTATION_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalSurvivorIdentityUnavailable(
                "the survivor identity implementation is unavailable") \
                from exc
        files.append({
            "file": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "causal-survivor-scalar-orbit-identity@candidate-v1",
        "files": files,
        "complete_transitive_component_closure_claimed": False,
    }


def _validate_recorded_implementation(binding):
    """Recorded provenance is not a requirement to retain today's source."""
    if (type(binding) is not dict or set(binding) != {
            "profile", "files", "complete_transitive_component_closure_claimed"} or
            binding["profile"] != "causal-survivor-scalar-orbit-identity@candidate-v1" or
            binding["complete_transitive_component_closure_claimed"] is not False or
            type(binding["files"]) is not list or not binding["files"]):
        raise CausalSurvivorIdentityRejected("recorded identity implementation changed")
    seen = set()
    for row in binding["files"]:
        if (type(row) is not dict or set(row) != {"file", "byte_length", "sha256"} or
                type(row["file"]) is not str or row["file"] in seen or
                "\\" in row["file"] or
                any(part in ("", ".", "..") for part in row["file"].split("/")) or
                type(row["byte_length"]) is not int or row["byte_length"] < 0 or
                type(row["sha256"]) is not str or len(row["sha256"]) != 64 or
                any(char not in "0123456789abcdef" for char in row["sha256"])):
            raise CausalSurvivorIdentityRejected("recorded identity component is malformed")
        seen.add(row["file"])


def _artifact_binding(reopened):
    state = reopened["state"]
    qualification = reopened["qualification"]
    qualification_raw = _canonical_bytes(qualification)
    return {
        "attempt_id": state["attempt_id"],
        "terminal": _copy_exact(ATTEMPT.terminal_reference(state["terminal"])),
        "selection_qualification": REFERENCE.build(
            qualification["qualification_id"],
            ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,
            qualification_raw),
        "presentation": _copy_exact(reopened["proposal_reference"]),
        "receipt": _copy_exact(reopened["receipt_reference"]),
    }


def _load_spec(raw, label):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if _canonical_bytes(document) != raw:
            raise ValueError("not canonical")
        DBS.validate_spec_v3(document)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            label + " is not canonical exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != []):
        raise CausalSurvivorIdentityRejected(
            label + " is outside scalar multiplicity-free identity@v1")
    return document


def _dual_labels(spec):
    coefficients = {}
    for row in spec["N"]:
        key = tuple(row[:3])
        if key in coefficients:
            raise CausalSurvivorIdentityRejected(
                "survivor fusion tensor repeats one coordinate")
        coefficients[key] = row[3]
    duals = []
    for left in spec["labels"]:
        candidates = [
            right for right in spec["labels"]
            if coefficients.get((left, right, spec["unit"]), 0) == 1]
        if len(candidates) != 1:
            raise CausalSurvivorIdentityRejected(
                "survivor fusion tensor lacks a unique exact unit pairing")
        duals.append(candidates[0])
    return duals


def _logical_coordinates(spec, *, include_r):
    """Losslessly transport one complete scalar spec to logical N/F/R."""
    try:
        DBS.validate_spec_v3(spec)
        if (
                spec["indexing"] != "scalar@v1" or
                spec["multiplicity_free"] is not True or
                spec["unrecognised"] != []):
            raise ValueError("unsupported or incomplete scalar subject")
        positions = {
            label: index for index, label in enumerate(spec["labels"])}
        rows = [
            {"a": a, "b": b, "c": c, "n": value}
            for a, b, c, value in spec["N"] if value > 0]
        rows.sort(key=lambda row: (
            positions[row["a"]], positions[row["b"]],
            positions[row["c"]]))
        n_blob = {
            "schema": N_ARTIFACT.BLOB_SCHEMA,
            "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
            "basis_labels": list(spec["labels"]),
            "unit_label": spec["unit"],
            "dual_labels": _dual_labels(spec),
            "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
            "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
            "value_language": N_ARTIFACT.VALUE_LANGUAGE,
            "omitted_coordinate_semantics": (
                N_ARTIFACT.SPARSE_OMISSION_SEMANTICS),
            "fusion_coefficients": rows,
        }
        logical_n = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(n_blob))["logical_presentation"]
        f_blob = F_ARTIFACT.blob_document_from_spec_v3(spec, logical_n)
        logical_f = F_ARTIFACT.decode_blob(
            CI.canonical_bytes(f_blob))["logical_presentation"]
        logical_r = None
        if include_r:
            r_blob = R_ARTIFACT.blob_document_from_spec_v3(spec, logical_f)
            logical_r = R_ARTIFACT.decode_blob(
                CI.canonical_bytes(r_blob))["logical_presentation"]
    except (CausalSurvivorIdentityRejected, MemoryError):
        raise
    except Exception as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor spec does not transport to complete logical N/F/R") \
            from exc
    return {"N": logical_n, "F": logical_f, "R": logical_r}


def _validate_receipt(receipt, level):
    try:
        RECEIPT.validate_scoped(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor identity received an invalid verifier receipt") from exc
    body = receipt["body"]
    expected = {
        "F": {
            "role": "primary_exact",
            "proposition": "fusion-category-validity@v1",
            "routes": {
                "shared-process-local-batch-exact-scalar-closed-object@v1",
                "exact-scalar-closed-object@v1"},
            "subject_schema": "complete-exact-nf-presentation@v1",
            "parents": 0,
            "plan": [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
            ],
        },
        "R": {
            "role": "dependent_exact",
            "proposition": "braided-fusion-category-validity@v1",
            "routes": {
                "shared-process-local-batch-parent-dependent-scalar-or-"
                "matrix-hexagon@v1",
                "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1"},
            "subject_schema": "complete-exact-nfr-presentation@v1",
            "parents": 1,
            "plan": [
                ("parent_receipt_contract", "C0_contract_bytes"),
                ("parent_nf_binding", "C0_contract_bytes"),
                ("braided_coherence", "C5_child_profile"),
            ],
        },
    }[level]
    actual_plan = [
        (row["predicate_id"], row["cost_class"])
        for row in body["predicate_plan"]]
    if (
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            body["verifier_role"] != expected["role"] or
            body["proposition_profile"] != expected["proposition"] or
            body["verification_route_profile"] not in expected["routes"] or
            body["subject"]["artifact_schema"] != expected["subject_schema"] or
            len(body["parent_receipt_ids"]) != expected["parents"] or
            actual_plan != expected["plan"] or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CausalSurvivorIdentityRejected(
            "survivor identity receipt crossed its proved local-validity scope")
    return receipt


def _reopen_pair(fusion_verification, braided_verification):
    try:
        fusion = ATTEMPT._reopen_archive_qualified_verification(
            fusion_verification)
        braided = ATTEMPT._reopen_archive_qualified_verification(
            braided_verification)
    except OSError as exc:
        raise CausalSurvivorIdentityUnavailable(
            "the archive-qualified survivor bytes are unavailable") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor identity requires two fresh archive-qualified results") \
            from exc
    if (
            fusion_verification._route not in _FUSION_ROUTES or
            braided_verification._route not in _BRAIDING_ROUTES):
        raise CausalSurvivorIdentityRejected(
            "survivor identity received an unsupported attempt route")
    try:
        _validate_receipt(fusion["receipt"], "F")
        _validate_receipt(braided["receipt"], "R")
        ATTEMPT._validate_parent_matches_request(
            fusion["execution"], braided["state"]["request"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor identity lost its exact F-to-R receipt parent") from exc
    if braided["receipt"]["body"]["parent_receipt_ids"] != [
            fusion["receipt"]["receipt_id"]]:
        raise CausalSurvivorIdentityRejected(
            "braided survivor names a different positive F receipt")

    fusion_spec = _load_spec(fusion["proposal_raw"], "fusion survivor")
    braided_spec = _load_spec(braided["proposal_raw"], "braided survivor")
    if fusion_spec["R"]:
        raise CausalSurvivorIdentityRejected(
            "fusion survivor unexpectedly contains R coordinates")
    try:
        fusion_coordinates = _logical_coordinates(
            fusion_spec, include_r=False)
        braided_coordinates = _logical_coordinates(
            braided_spec, include_r=True)
    except (TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor specs do not transport to complete logical N/F/R") \
            from exc
    _same_identity(
        fusion_coordinates["N"], braided_coordinates["N"],
        "survivor N parent")
    _same_identity(
        fusion_coordinates["F"], braided_coordinates["F"],
        "survivor F parent")
    return fusion, braided, fusion_coordinates, braided_coordinates


def _validate_batch_occurrences(occurrences):
    if type(occurrences) is not list:
        raise CausalSurvivorIdentityRejected(
            "survivor identity batch requires an ordered occurrence list")
    normalized = []
    seen = set()
    for occurrence in occurrences:
        if (
                type(occurrence) is not dict or
                set(occurrence) != {
                    "occurrence_id", "fusion_verification",
                    "braided_verification"}):
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence fields changed")
        occurrence_id = occurrence["occurrence_id"]
        if (
                type(occurrence_id) is not str or not occurrence_id or
                occurrence_id in seen):
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence identity is absent or "
                "repeated")
        seen.add(occurrence_id)
        normalized.append({
            "occurrence_id": occurrence_id,
            "fusion_verification": occurrence["fusion_verification"],
            "braided_verification": occurrence["braided_verification"],
        })
    return normalized


def _reopen_batch_occurrences(occurrences):
    normalized = _validate_batch_occurrences(occurrences)
    reopened = []
    for occurrence in normalized:
        fusion, braided, _fusion_coordinates, coordinates = _reopen_pair(
            occurrence["fusion_verification"],
            occurrence["braided_verification"])
        reopened.append({
            "occurrence_id": occurrence["occurrence_id"],
            "fusion": fusion,
            "braided": braided,
            "braided_raw": braided["proposal_raw"],
            "coordinates": coordinates,
        })
    return reopened


def _batch_n_groups(prepared):
    groups = []
    by_exact_n = {}
    exact_n_by_identity_id = {}
    for occurrence in prepared:
        try:
            logical_n = occurrence["coordinates"]["N"]
            exact_key = _canonical_bytes(logical_n)
            n_identity_id = logical_n["id"]
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence lacks complete exact N") \
                from exc
        if (
                n_identity_id in exact_n_by_identity_id and
                exact_n_by_identity_id[n_identity_id] != exact_key):
            raise CI.IdentityCollisionError(
                "one survivor batch N identity names unequal canonical "
                "envelopes")
        exact_n_by_identity_id[n_identity_id] = exact_key
        group = by_exact_n.get(exact_key)
        if group is None:
            group = {
                "n_identity_id": n_identity_id,
                "exact_n_bytes": exact_key,
                "items": [],
            }
            by_exact_n[exact_key] = group
            groups.append(group)
        group["items"].append(occurrence)
    return groups


_KERNEL_FIELDS = SCALAR_IDENTITY.KERNEL_FIELDS | {"upstream_validity_receipts_consumed_by_python"}


def _sparse_n(n_payload):
    labels = n_payload["basis_labels"]
    rank = len(labels)
    return [
        [labels[a], labels[b], labels[c], value]
        for a in range(rank) for b in range(rank) for c in range(rank)
        if (value := n_payload["coefficients"][
            (a * rank + b) * rank + c]) > 0
    ]


def _validate_kernel(kernel, logical_r, *, progress=None):
    # The archived wire carries an extra upstream-receipt assertion. Check it
    # before projecting to the shared mathematical checker; keep every original
    # byte and the historical result/schema unchanged.
    if (not isinstance(kernel, dict) or set(kernel) != _KERNEL_FIELDS or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["upstream_validity_receipts_consumed_by_python"] is not True):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel crossed its exact scope")
    payload = logical_r["payload"]
    f_payload = payload["f_logical_presentation"]["payload"]
    n_payload = f_payload["n_logical_presentation"]["payload"]
    if (kernel["scalar_f_coordinate_count"] != f_payload["independent_nonunit_coordinate_count"] or
            kernel["scalar_r_coordinate_count"] != payload["independent_nonunit_coordinate_count"]):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel changed its logical coordinate universe")
    projected = {key: value for key, value in kernel.items()
                 if key != "upstream_validity_receipts_consumed_by_python"}
    projected["schema"] = SCALAR_IDENTITY.KERNEL_SCHEMA
    try:
        SCALAR_IDENTITY.validate_braided_kernel(
            projected, n_payload["basis_labels"], n_payload["unit_label"],
            _sparse_n(n_payload), progress=progress)
    except SCALAR_IDENTITY.CompleteScalarIdentityDisagreement as exc:
        raise CausalSurvivorIdentityDisagreement(str(exc)) from exc
    return kernel


def _result_id(body):
    return "causal-survivor-identity-sha256:" + _sha256(
        b"autoTQFT\0causal-survivor-scalar-identity@v1\0" +
        _canonical_bytes(body))


_FALSE_FIELDS = (
    "independent_identity_replay_consumed",
    "solution_family_exhaustion_authority",
    "global_equivalence_quotient_authority",
    "reference_catalogue_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority",
)


def _build_document(fusion, braided, coordinates, kernel, implementation):
    if not isinstance(kernel, dict) or set(kernel) != _KERNEL_FIELDS:
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel fields changed")
    body = {
        "authority": AUTHORITY,
        "scope": (
            "one_archive_qualified_complete_multiplicity_free_scalar_"
            "braided_presentation"),
        "fusion_archive_binding": _artifact_binding(fusion),
        "braided_archive_binding": _artifact_binding(braided),
        "logical_n": _copy_exact(coordinates["N"]),
        "logical_f": _copy_exact(coordinates["F"]),
        "logical_r": _copy_exact(coordinates["R"]),
        "implementation": implementation,
        "kernel": _copy_exact(kernel),
        "fusion_semantic_parent": _copy_exact(
            kernel["fusion_semantic_parent"]),
        "semantic_subject": _copy_exact(kernel["semantic_subject"]),
        "one_presentation_orbit_identity_established": True,
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "persistent_artifact_emitted": False,
        **{field: False for field in _FALSE_FIELDS},
    }
    return {
        "schema": RESULT_SCHEMA,
        "result_id": _result_id(body),
        "body": body,
    }


def validate_recorded_identity(document, *, progress=None):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "result_id", "body"} or
            document.get("schema") != RESULT_SCHEMA or
            document["result_id"] != _result_id(document["body"])):
        raise CausalSurvivorIdentityRejected(
            "survivor identity result envelope changed")
    body = document["body"]
    expected_fields = {
        "authority", "scope", "fusion_archive_binding",
        "braided_archive_binding", "logical_n", "logical_f", "logical_r",
        "implementation", "kernel", "fusion_semantic_parent",
        "semantic_subject", "one_presentation_orbit_identity_established",
        "equivalence_ruleset", "persistent_artifact_emitted",
        *_FALSE_FIELDS,
    }
    if (
            not isinstance(body, dict) or set(body) != expected_fields or
            body["authority"] != AUTHORITY or
            body["scope"] !=
                "one_archive_qualified_complete_multiplicity_free_scalar_"
                "braided_presentation" or
            body["one_presentation_orbit_identity_established"] is not True or
            body["equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            body["persistent_artifact_emitted"] is not False or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalSurvivorIdentityRejected(
            "survivor identity result crossed its authority boundary")
    _validate_recorded_implementation(body["implementation"])
    _validate_kernel(body["kernel"], body["logical_r"], progress=progress)
    try:
        _same_identity(
            body["logical_f"]["payload"]["n_logical_presentation"],
            body["logical_n"], "stored survivor N parent")
        _same_identity(
            body["logical_r"]["payload"]["f_logical_presentation"],
            body["logical_f"], "stored survivor F parent")
    except (KeyError, TypeError) as exc:
        raise CausalSurvivorIdentityRejected(
            "stored survivor logical lineage is incomplete") from exc
    _same_identity(
        body["kernel"]["fusion_semantic_parent"],
        body["fusion_semantic_parent"], "stored fusion SP2")
    _same_identity(
        body["kernel"]["semantic_subject"],
        body["semantic_subject"], "stored braided SP2")
    return document


def _emit_progress(occurrence_id, ordinal, total, phase, state):
    """Best-effort actual kernel/validation stages, never scientific authority."""
    try:
        event = dict(schema="scientific-operational-progress-event@v1-candidate",
            lane="sp2_identity_batch", context="COMPLETE_KERNEL",
            phase=phase, state=state, unit_kind="SP2_OCCURRENCE",
            unit_id=occurrence_id, unit_ordinal=ordinal, unit_count=total,
            scientific_authority=False, execution_authority=False,
            resume_authority=False, standalone_authority=False)
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        pass


def resolve_braided_survivor_identity_batch(occurrences, *, environment=None):
    """Return all complete occurrence records after one owning kernel check.

    No transient batch artifact, private token or immediate reader replay is
    needed. The enclosing cohort checks exact occurrence order and archive joins;
    a later completed-result reader performs its own full validation.
    """
    prepared = _reopen_batch_occurrences(occurrences)
    if not prepared:
        return []
    _batch_n_groups(prepared)  # Preserve complete logical-N collision checking.
    def progress(index, phase, state):
        _emit_progress(prepared[index]["occurrence_id"], index+1, len(prepared), phase, state)
    try:
        kernels = SCALAR_IDENTITY.compute_complete_scalar_braided_identity_batch(
            [row["braided_raw"] for row in prepared], environment, progress=progress)
    except SCALAR_IDENTITY.CompleteScalarIdentityUnavailable as exc:
        raise CausalSurvivorIdentityUnavailable(str(exc)) from exc
    except SCALAR_IDENTITY.CompleteScalarIdentityDisagreement as exc:
        raise CausalSurvivorIdentityDisagreement(str(exc)) from exc
    if type(kernels) is not list or len(kernels) != len(prepared):
        raise CausalSurvivorIdentityDisagreement("survivor batch lost an evaluated occurrence")
    implementation = _implementation_binding()
    results = []
    for occurrence, kernel in zip(prepared, kernels):
        recorded = dict(kernel, schema=KERNEL_SCHEMA,
                        upstream_validity_receipts_consumed_by_python=True)
        document = _build_document(occurrence["fusion"], occurrence["braided"],
            occurrence["coordinates"], recorded, implementation)
        results.append({"occurrence_id": occurrence["occurrence_id"], "result": document})
    return results
