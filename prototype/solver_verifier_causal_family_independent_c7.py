"""Family-batched independent scalar C7 replay.

The primary family identity path and the global quotient both use the
Spine/GaugeClasses implementation family.  This layer therefore retains the
accepted genuinely separate C7 construction: Python independently enumerates
the complete canonical-label minimizer fibre, constructs saturated character
lattices, and an isolated Julia evaluator computes exact monomial values
without importing the primary orbit code.

The family implementation performs the factorial canonical-ring work once,
evaluates all monomials in one Julia process, computes each independent F
identity once, and reuses that exact F result for its R children.  It does not
recompute category algebra and does not by itself establish independent C6,
release, current-view, writer, product, or census authority.
"""

import hashlib
import os
import sys

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as INDEPENDENT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_causal_family_identity as PRIMARY
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-family-independent-c7@v1-candidate"
AUTHORITY = (
    "candidate_family_batched_independent_c7_agreement_"
    "no_c6_no_release_no_writer")
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-family-independent-c7-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "complete_independent_scalar_c7_family_batch_no_primary_orbit")

RESULT_PREFIX = "causal-family-independent-c7-sha256-"
RESULT_TAG = "autotqft-causal-family-independent-c7@v1"
IMPLEMENTATION_PREFIX = (
    "causal-family-independent-c7-implementation-sha256-")
IMPLEMENTATION_TAG = (
    "autotqft-causal-family-independent-c7-implementation@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)

_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_LANE = "category_independent_c7"
_PROGRESS_CONTEXT = "FAMILY_REPLAY"
_PROGRESS_PHASES = frozenset({"OUTER_UNIT", "CANONICAL_MINIMIZER_ATLAS"})
_PROGRESS_STATES = frozenset({"STARTED", "RETURNED"})

_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_family_independent_c7.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/canonical_gauge_lattice.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/kb_identity_v2.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/theory_boundary_registry.json",
    "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/exact_runtime_attestation_v3.schema.json",
)

_TRUE_FIELDS = (
    "independent_c7_assurance_established",
    "complete_minimizer_fibre_enumerated",
    "canonical_ring_work_shared_across_family",
    "one_exact_evaluator_process_used",
    "each_independent_f_identity_computed_once",
    "independent_f_parent_reused_for_braided_children",
    "every_independent_sp2_matches_primary",
)

_FALSE_FIELDS = (
    "primary_c7_orbit_implementation_imported_into_independent_evaluator",
    "category_algebra_recomputed",
    "independent_c6_assurance_established",
    "solution_family_exhaustion_recomputed",
    "global_quotient_recomputed",
    "solver_invoked",
    "heuristic_pruning_used",
    "matrix_equivalence_claimed",
    "released_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "scientific_census_authority",
)


class CausalFamilyIndependentC7Rejected(ValueError):
    """The family-independent C7 input or exact agreement failed."""


class CausalFamilyIndependentC7Unavailable(RuntimeError):
    """The isolated exact evaluator or its runtime was unavailable."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _emit_operational_progress(
        *, phase, unit_kind, unit_id, unit_ordinal, unit_count, state):
    """Best-effort stderr observation with no scientific control role."""
    try:
        if (
                phase not in _PROGRESS_PHASES or
                state not in _PROGRESS_STATES or
                not isinstance(unit_kind, str) or not unit_kind or
                not isinstance(unit_id, str) or not unit_id or
                not isinstance(unit_ordinal, int) or
                isinstance(unit_ordinal, bool) or
                not isinstance(unit_count, int) or
                isinstance(unit_count, bool) or
                not 1 <= unit_ordinal <= unit_count):
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": _PROGRESS_LANE,
            "context": _PROGRESS_CONTEXT,
            "phase": phase,
            "unit_kind": unit_kind,
            "unit_id": unit_id,
            "unit_ordinal": unit_ordinal,
            "unit_count": unit_count,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            label + " is not a complete exact identity") from exc
    if not same:
        raise CausalFamilyIndependentC7Rejected(
            label + " changed complete identity")
    return left


def _signature_candidate_id(level, scientific_ordinal, minimizer_index):
    return "%s-%06d-%08d" % (
        level, scientific_ordinal, minimizer_index)


def _registered_based_ring_from_canonical_payload(payload):
    """Address one independently canonicalized based ring without rerunning it."""
    return K2.IDR.mint_registered_identity(
        K2._IDENTITY_DOMAIN_REGISTRY,
        K2._BASED_RING_PROFILE,
        _copy_exact(payload),
        expected_registry_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)


def _mint_spine_with_validated_based_ring(
        level, based_ring_identity, f_signature, joint_signature=None):
    """Combine one already validated common based ring with exact signatures."""
    if level not in {"F", "R"}:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 cannot mint an unsupported SP2 level")
    payload = {
        "schema": K2.SPINE_KEY_SCHEMA,
        "level": level,
        "based_ring_identity": _copy_exact(based_ring_identity),
        "canonical_f_orbit_signature": K2._canonical_signature(
            f_signature, "canonical_f_orbit_signature"),
    }
    if level == "R":
        payload["canonical_joint_fr_orbit_signature"] = (
            K2._canonical_signature(
                joint_signature, "canonical_joint_fr_orbit_signature"))
    elif joint_signature is not None:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 F identity carried a joint signature")
    return K2.IDR.mint_registered_identity(
        K2._IDENTITY_DOMAIN_REGISTRY,
        K2._SPINE_PROFILES[level],
        payload,
        expected_registry_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)


def _validate_spine_with_common_based_ring(
        identity, level, common_based_ring):
    """Validate one SP2 envelope after its common based ring was proved once."""
    try:
        CI.validate_identity(identity, expected_namespace="SP")
        if not K2._SPINE_ID.fullmatch(identity["id"]):
            raise ValueError("SP2 address profile changed")
        payload = identity["payload"]
        required = {
            "schema", "level", "based_ring_identity",
            "canonical_f_orbit_signature"}
        if level == "R":
            required.add("canonical_joint_fr_orbit_signature")
        if (
                not isinstance(payload, dict) or set(payload) != required or
                payload["schema"] != K2.SPINE_KEY_SCHEMA or
                payload["level"] != level or
                payload["based_ring_identity"] != common_based_ring):
            raise ValueError("SP2 common based-ring projection changed")
        K2.IDR.validate_registered_identity(
            K2._IDENTITY_DOMAIN_REGISTRY,
            K2._SPINE_PROFILES[level],
            identity,
            expected_registry_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)
        K2._canonical_signature(
            payload["canonical_f_orbit_signature"],
            "canonical_f_orbit_signature")
        if level == "R":
            K2._canonical_signature(
                payload["canonical_joint_fr_orbit_signature"],
                "canonical_joint_fr_orbit_signature")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 row lacks a complete exact SP2") from exc
    return identity


def _require_exact_f_projection(r_identity, f_identity, label):
    r_payload = r_identity["payload"]
    f_payload = f_identity["payload"]
    if (
            r_payload["based_ring_identity"] !=
                f_payload["based_ring_identity"] or
            r_payload["canonical_f_orbit_signature"] !=
                f_payload["canonical_f_orbit_signature"]):
        raise CausalFamilyIndependentC7Rejected(label + " changed")
    return f_identity


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalFamilyIndependentC7Rejected(label + " changed profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        schema = reference["artifact_schema"]
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            label + " is not an exact artifact reference") from exc
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], schema, raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalFamilyIndependentC7Rejected(
            label + " bytes differ from their reference")
    return raw


def _component_reference(relative, raw):
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and "/schemas/" in relative) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    artifact_id = (
        "causal-family-independent-c7-component-sha256-" +
        _sha256([
            "autotqft-causal-family-independent-c7-component@v1",
            relative, _sha256(raw),
        ]))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot():
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        with open(os.path.join(_REPO, relative), "rb") as handle:
            raw = handle.read()
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    if any(
            relative.endswith((
                "/Spine.jl", "/GaugeClasses.jl",
                "/CanonicalGaugeLattice.jl"))
            for relative in _COMPONENT_FILES):
        raise CausalFamilyIndependentC7Rejected(
            "independent family C7 imported primary orbit code")
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "complete-family-batched-independent-scalar-c7@v1",
        "components": rows,
        "primary_c7_orbit_implementation_imported_into_independent_evaluator":
            False,
        "complete_canonical_label_minimizer_fibre": True,
        "canonical_saturated_character_lattice": True,
        "isolated_exact_monomial_evaluator": True,
        "canonical_ring_work_shared_across_family": True,
        "each_fusion_identity_once": True,
        "category_algebra_recomputed": False,
        "independent_c6_assurance_established": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA, raw)
    return document, raw, reference, sources


def _dual_labels(spec):
    coefficients = {
        tuple(row[:3]): row[3] for row in spec["N"]}
    duals = []
    for left in spec["labels"]:
        candidates = [
            right for right in spec["labels"]
            if coefficients.get((left, right, spec["unit"]), 0) == 1]
        if len(candidates) != 1:
            raise CausalFamilyIndependentC7Rejected(
                "independent C7 transport lacks a unique simple dual")
        duals.append(candidates[0])
    return duals


def _logical_coordinates(spec, *, include_r):
    """Losslessly transport one exact scalar spec into logical identities."""
    try:
        DBS.validate_spec_v3(spec)
    except Exception as exc:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 source is not exact spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise CausalFamilyIndependentC7Rejected(
            "independent family C7 supports only complete scalar inputs")
    positions = {
        label: index for index, label in enumerate(spec["labels"])}
    rows = [
        {"a": a, "b": b, "c": c, "n": value}
        for a, b, c, value in spec["N"] if value > 0]
    rows.sort(key=lambda row: (
        positions[row["a"]], positions[row["b"]], positions[row["c"]]))
    n_blob = {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
        "basis_labels": list(spec["labels"]),
        "unit_label": spec["unit"],
        "dual_labels": _dual_labels(spec),
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "omitted_coordinate_semantics":
            N_ARTIFACT.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": rows,
    }
    try:
        logical_n = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(n_blob))["logical_presentation"]
        f_blob = F_ARTIFACT.blob_document_from_spec_v3(spec, logical_n)
        logical_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(f_blob))["logical_presentation"]
        logical_r = None
        if include_r:
            r_blob = R_ARTIFACT.blob_document_from_spec_v3(spec, logical_f)
            logical_r = R_ARTIFACT.decode_r_blob(
                CI.canonical_bytes(r_blob))["logical_presentation"]
    except Exception as exc:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 logical transport failed") from exc
    return {"N": logical_n, "F": logical_f, "R": logical_r}


def _logical_reference(identity, schema):
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw), raw


def _retain_logical_artifact(store, reference, raw):
    """Retain a shared logical object without hiding an address collision."""
    _reference_matches_raw(
        reference, raw, "independent C7 logical presentation")
    candidate = (_copy_exact(reference), raw)
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != candidate:
        raise CI.IdentityCollisionError(
            "independent C7 logical address has unequal exact bytes")
    store[reference["artifact_id"]] = candidate


def _primary_rows(identity_result):
    fusion = {
        row["presentation"]["artifact_id"]: row
        for row in identity_result["body"]["fusion_presentations"]}
    braided = {
        row["presentation"]["artifact_id"]: row
        for row in identity_result["body"]["braided_presentations"]}
    return fusion, braided


def _batch_replay(fusion, braided, primary_result):
    primary_f, primary_r = _primary_rows(primary_result)
    logical_f = {}
    logical_r = {}
    unit_count = len(fusion) + len(braided)
    for row in fusion:
        presentation_id = row["presentation"]["artifact_id"]
        logical_f[presentation_id] = _logical_coordinates(
            row["spec"], include_r=False)
    for row in braided:
        presentation_id = row["presentation"]["artifact_id"]
        logical_r[presentation_id] = _logical_coordinates(
            row["spec"], include_r=True)
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        _same_identity(
            logical_r[presentation_id]["F"], logical_f[parent_id]["F"],
            "independent C7 R logical F parent")

    first = fusion[0]["presentation"]["artifact_id"]
    common_n = logical_f[first]["N"]
    labels, unit, tensor = INDEPENDENT._n_data(common_n)
    if any(value > 1 for value in tensor.values()):
        raise CausalFamilyIndependentC7Rejected(
            "independent family C7 refuses genuine multiplicity")
    for state in list(logical_f.values()) + list(logical_r.values()):
        _same_identity(
            state["N"], common_n,
            "independent C7 family based-ring logical parent")
    _emit_operational_progress(
        phase="CANONICAL_MINIMIZER_ATLAS", unit_kind="ATLAS_STAGE",
        unit_id="family-canonical-minimizer-atlas", unit_ordinal=1,
        unit_count=1, state="STARTED")
    canonical_payload, minimizers = (
        INDEPENDENT._canonical_ring_and_minimizers(labels, unit, tensor))
    _emit_operational_progress(
        phase="CANONICAL_MINIMIZER_ATLAS", unit_kind="ATLAS_STAGE",
        unit_id="family-canonical-minimizer-atlas", unit_ordinal=1,
        unit_count=1, state="RETURNED")
    common_based_ring = _registered_based_ring_from_canonical_payload(
        canonical_payload)
    canonical_labels = canonical_payload["labels"]
    canonical_unit = canonical_payload["unit"]
    canonical_tensor = {
        (row[0], row[1], row[2]): row[3]
        for row in canonical_payload["N"]}
    fkeys, rkeys, _vertices, f_matrix, joint_matrix = (
        INDEPENDENT._coordinate_data(
            canonical_labels, canonical_unit, canonical_tensor))

    evaluator_candidates = []
    metadata = []
    candidate_ids = {"F": {}, "R": {}}
    f_values = {}
    f_kernel_cache = {}
    joint_kernel_cache = {}
    for ordinal, row in enumerate(fusion, 1):
        presentation_id = row["presentation"]["artifact_id"]
        _emit_operational_progress(
            phase="OUTER_UNIT", unit_kind="F_PRESENTATION",
            unit_id=presentation_id, unit_ordinal=ordinal,
            unit_count=unit_count, state="STARTED")
        primary_identity = primary_f[presentation_id]["category_identity"]
        if common_based_ring != primary_identity[
                "payload"]["based_ring_identity"]:
            raise CausalFamilyIndependentC7Rejected(
                "independent C7 canonical N differs from primary SP2")
        source_f = INDEPENDENT._source_f_table(
            logical_f[presentation_id]["F"], labels, unit, tensor)
        candidate_ids["F"][presentation_id] = []
        f_values[presentation_id] = []
        for minimizer_index, minimizer in enumerate(minimizers):
            values = INDEPENDENT._pull_values(fkeys, source_f, minimizer)
            f_values[presentation_id].append(values)
            candidate_id = _signature_candidate_id(
                "F", ordinal, minimizer_index)
            descriptor, row_metadata = INDEPENDENT._signature_candidate(
                candidate_id, values, f_matrix, f_kernel_cache)
            evaluator_candidates.append(descriptor)
            metadata.append(row_metadata)
            candidate_ids["F"][presentation_id].append(candidate_id)
        _emit_operational_progress(
            phase="OUTER_UNIT", unit_kind="F_PRESENTATION",
            unit_id=presentation_id, unit_ordinal=ordinal,
            unit_count=unit_count, state="RETURNED")

    for scientific_ordinal, row in enumerate(braided, 1):
        progress_ordinal = len(fusion) + scientific_ordinal
        presentation_id = row["presentation"]["artifact_id"]
        _emit_operational_progress(
            phase="OUTER_UNIT", unit_kind="R_PRESENTATION",
            unit_id=presentation_id, unit_ordinal=progress_ordinal,
            unit_count=unit_count, state="STARTED")
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        primary_identity = primary_r[presentation_id]["category_identity"]
        if common_based_ring != primary_identity[
                "payload"]["based_ring_identity"]:
            raise CausalFamilyIndependentC7Rejected(
                "independent joint C7 canonical N differs from primary SP2")
        source_r = INDEPENDENT._source_r_table(
            logical_r[presentation_id]["R"], labels, unit, tensor)
        candidate_ids["R"][presentation_id] = []
        for minimizer_index, minimizer in enumerate(minimizers):
            r_values = INDEPENDENT._pull_values(rkeys, source_r, minimizer)
            candidate_id = _signature_candidate_id(
                "R", scientific_ordinal, minimizer_index)
            descriptor, row_metadata = INDEPENDENT._signature_candidate(
                candidate_id,
                f_values[parent_id][minimizer_index] + r_values,
                joint_matrix, joint_kernel_cache)
            evaluator_candidates.append(descriptor)
            metadata.append(row_metadata)
            candidate_ids["R"][presentation_id].append(candidate_id)
        _emit_operational_progress(
            phase="OUTER_UNIT", unit_kind="R_PRESENTATION",
            unit_id=presentation_id, unit_ordinal=progress_ordinal,
            unit_count=unit_count, state="RETURNED")

    evaluator_candidates.sort(key=lambda row: row["candidate_id"])
    metadata.sort(key=lambda row: row["candidate_id"])
    evaluator_input = {
        "schema": INDEPENDENT.EVALUATOR_INPUT_SCHEMA,
        "candidates": evaluator_candidates,
    }
    try:
        evaluator_output, runtime = INDEPENDENT._run_evaluator(evaluator_input)
    except INDEPENDENT.IndependentC7Unavailable as exc:
        raise CausalFamilyIndependentC7Unavailable(str(exc)) from exc
    except (INDEPENDENT.IndependentC7Rejected,
            INDEPENDENT.IndependentC7Disagreement) as exc:
        raise CausalFamilyIndependentC7Rejected(str(exc)) from exc
    signature_rows, _global_minimum = INDEPENDENT._complete_signatures(
        metadata, evaluator_output)
    signature_by_id = {
        row["candidate_id"]: row for row in signature_rows}

    fusion_replays = []
    independent_f = {}
    logical_artifacts = {}
    for row in fusion:
        presentation_id = row["presentation"]["artifact_id"]
        candidates = [
            signature_by_id[candidate_id]
            for candidate_id in candidate_ids["F"][presentation_id]]
        signature = min(candidate["signature"] for candidate in candidates)
        identity = _mint_spine_with_validated_based_ring(
            "F", common_based_ring, signature)
        primary_identity = primary_f[presentation_id]["category_identity"]
        _same_identity(
            identity, primary_identity,
            "independent family F SP2 agreement")
        independent_f[presentation_id] = identity
        logical_reference, logical_raw = _logical_reference(
            logical_f[presentation_id]["F"], F_ARTIFACT.LOGICAL_SCHEMA)
        _retain_logical_artifact(
            logical_artifacts, logical_reference, logical_raw)
        fusion_replays.append({
            "presentation": _copy_exact(row["presentation"]),
            "logical_presentation": logical_reference,
            "primary_category_identity": _copy_exact(primary_identity),
            "independent_category_identity": _copy_exact(identity),
            "canonical_f_orbit_signature": signature,
            "signature_candidates": candidates,
            "signature_candidate_count": len(candidates),
        })

    braided_replays = []
    for row in braided:
        presentation_id = row["presentation"]["artifact_id"]
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        candidates = [
            signature_by_id[candidate_id]
            for candidate_id in candidate_ids["R"][presentation_id]]
        joint_signature = min(
            candidate["signature"] for candidate in candidates)
        f_signature = independent_f[parent_id]["payload"][
            "canonical_f_orbit_signature"]
        identity = _mint_spine_with_validated_based_ring(
            "R", common_based_ring, f_signature, joint_signature)
        primary_identity = primary_r[presentation_id]["category_identity"]
        _same_identity(
            identity, primary_identity,
            "independent family joint F/R SP2 agreement")
        _require_exact_f_projection(
            identity, independent_f[parent_id],
            "independent family R-to-F projection")
        logical_reference, logical_raw = _logical_reference(
            logical_r[presentation_id]["R"], R_ARTIFACT.LOGICAL_SCHEMA)
        _retain_logical_artifact(
            logical_artifacts, logical_reference, logical_raw)
        braided_replays.append({
            "presentation": _copy_exact(row["presentation"]),
            "parent_fusion_presentation": _copy_exact(
                row["parent_fusion_presentation"]),
            "logical_presentation": logical_reference,
            "primary_category_identity": _copy_exact(primary_identity),
            "independent_fusion_parent": _copy_exact(
                independent_f[parent_id]),
            "independent_category_identity": _copy_exact(identity),
            "canonical_joint_fr_orbit_signature": joint_signature,
            "signature_candidates": candidates,
            "signature_candidate_count": len(candidates),
        })
    fusion_replays.sort(key=lambda row: row["presentation"]["artifact_id"])
    braided_replays.sort(key=lambda row: row["presentation"]["artifact_id"])
    return {
        "canonical_based_ring_payload": canonical_payload,
        "canonical_to_source_minimizers": [list(row) for row in minimizers],
        "fusion_replays": fusion_replays,
        "braided_replays": braided_replays,
        "evaluator_input": evaluator_input,
        "evaluator_output": evaluator_output,
        "runtime": runtime,
        "logical_artifacts": logical_artifacts,
    }


def _validate_gauge_signature(signature):
    try:
        document = CI.loads_exact_json(signature)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 signature is not exact JSON") from exc
    required = {
        "schema", "lattice_canonicalization", "support_pattern",
        "saturated_kernel_basis", "invariant_vector"}
    if (
            CI.canonical_json(document) != signature or
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != INDEPENDENT.GAUGE_SIGNATURE_SCHEMA or
            document["lattice_canonicalization"] !=
                INDEPENDENT.LATTICE_CANONICALIZATION):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 signature profile changed")
    support_pattern = document["support_pattern"]
    basis = document["saturated_kernel_basis"]
    invariants = document["invariant_vector"]
    support_size = sum(support_pattern) if isinstance(
        support_pattern, list) and all(
            isinstance(value, int) and not isinstance(value, bool) and
            value in (0, 1)
            for value in support_pattern) else -1
    if (
            support_size < 0 or not isinstance(basis, list) or
            any(not isinstance(row, list) or len(row) != support_size or
                any(not isinstance(value, int) or isinstance(value, bool)
                    for value in row)
                for row in basis) or
            not isinstance(invariants, list) or len(invariants) != len(basis)):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 signature lattice shape changed")
    try:
        for value in invariants:
            F_ARTIFACT._validate_algnum(value)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 signature has a non-exact invariant") from exc
    return signature


def _validate_signature_candidates(rows, count, prefix):
    if (
            not isinstance(rows, list) or len(rows) != count or count < 1 or
            any(not isinstance(row, dict) or
                set(row) != {"candidate_id", "signature"}
                for row in rows)):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 signature candidate accounting changed")
    if (
            rows != sorted(rows, key=lambda row: row["candidate_id"]) or
            any(not isinstance(row["candidate_id"], str) or
                not row["candidate_id"].startswith(prefix) or
                not isinstance(row["signature"], str)
                for row in rows)):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 signature candidate accounting changed")
    for row in rows:
        _validate_gauge_signature(row["signature"])
    return rows


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            "family independent C7 result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "replay_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyIndependentC7Rejected(
            "family independent C7 envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "source_lane", "source_package",
        "primary_identity_result", "implementation", "runtime_contract",
        "evaluator_input", "evaluator_output",
        "canonical_based_ring_payload", "canonical_to_source_minimizers",
        "fusion_replays", "braided_replays", "fusion_replay_count",
        "braided_replay_count", "minimizer_count", *_TRUE_FIELDS,
        *_FALSE_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "category_coordinates" or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalFamilyIndependentC7Rejected(
            "family independent C7 crossed its claim boundary")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("primary_identity_result", PRIMARY.SCHEMA),
            ("implementation", IMPLEMENTATION_SCHEMA),
            ("runtime_contract", INDEPENDENT.EXECUTION_RUNTIME.SCHEMA),
            ("evaluator_input", INDEPENDENT.EVALUATOR_INPUT_SCHEMA),
            ("evaluator_output", INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA)):
        _validate_reference(body[field], schema, "independent C7 " + field)
    minimizers = body["canonical_to_source_minimizers"]
    payload = body["canonical_based_ring_payload"]
    try:
        invalid_minimizers = (
            not isinstance(payload, dict) or
            not isinstance(payload.get("labels"), list) or
            not payload["labels"] or
            not isinstance(minimizers, list) or not minimizers or
            minimizers != sorted(minimizers) or
            len(minimizers) != len({tuple(row) for row in minimizers}) or
            any(not isinstance(row, list) or
                len(row) != len(payload["labels"]) or
                any(not isinstance(value, str) for value in row) or
                len(set(row)) != len(row)
                for row in minimizers) or
            any(set(row) != set(minimizers[0]) or
                row[0] != minimizers[0][0]
                for row in minimizers) or
            payload.get("schema") != K2.BASED_RING_KEY_SCHEMA or
            payload.get("automorphism_order") != len(minimizers) or
            body["minimizer_count"] != len(minimizers))
    except (IndexError, KeyError, TypeError, ValueError):
        invalid_minimizers = True
    if invalid_minimizers:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 canonical-ring minimizer accounting changed")

    f_fields = {
        "presentation", "logical_presentation", "primary_category_identity",
        "independent_category_identity", "canonical_f_orbit_signature",
        "signature_candidates", "signature_candidate_count",
    }
    r_fields = {
        "presentation", "parent_fusion_presentation", "logical_presentation",
        "primary_category_identity", "independent_fusion_parent",
        "independent_category_identity",
        "canonical_joint_fr_orbit_signature", "signature_candidates",
        "signature_candidate_count",
    }
    fusion = body["fusion_replays"]
    braided = body["braided_replays"]
    if (
            not isinstance(fusion, list) or not fusion or
            not isinstance(braided, list) or
            fusion != sorted(
                fusion, key=lambda row: row["presentation"]["artifact_id"]) or
            braided != sorted(
                braided, key=lambda row: row["presentation"]["artifact_id"]) or
            any(not isinstance(row, dict) or set(row) != f_fields
                for row in fusion) or
            any(not isinstance(row, dict) or set(row) != r_fields
                for row in braided)):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 replay rows are not canonical")
    try:
        common_based_ring = fusion[0]["independent_category_identity"][
            "payload"]["based_ring_identity"]
        K2.validate_based_ring_identity(common_based_ring)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 common based ring is not canonical") from exc
    if common_based_ring["payload"] != payload:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 common based ring differs from its payload")
    f_by_presentation = {}
    f_reference_by_presentation = {}
    presentation_ids = set()
    for level, rows in (("F", fusion), ("R", braided)):
        for ordinal, row in enumerate(rows, 1):
            presentation = row["presentation"]
            presentation_schema = (
                "complete-exact-nf-presentation@v1" if level == "F" else
                "complete-exact-nfr-presentation@v1")
            _validate_reference(
                presentation, presentation_schema,
                "independent C7 presentation")
            presentation_id = presentation["artifact_id"]
            if presentation_id in presentation_ids:
                raise CausalFamilyIndependentC7Rejected(
                    "independent C7 repeats one presentation")
            presentation_ids.add(presentation_id)
            _validate_reference(
                row["logical_presentation"],
                F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
                R_ARTIFACT.LOGICAL_SCHEMA,
                "independent C7 logical presentation")
            _validate_spine_with_common_based_ring(
                row["independent_category_identity"], level,
                common_based_ring)
            _same_identity(
                row["primary_category_identity"],
                row["independent_category_identity"],
                "family independent-to-primary SP2")
            identity_payload = row["independent_category_identity"]["payload"]
            if identity_payload["based_ring_identity"]["payload"] != payload:
                raise CausalFamilyIndependentC7Rejected(
                    "independent C7 row changed its canonical based ring")
            candidates = _validate_signature_candidates(
                row["signature_candidates"],
                row["signature_candidate_count"], level + "-")
            expected_candidate_ids = [
                "%s-%06d-%08d" % (level, ordinal, minimizer_index)
                for minimizer_index in range(body["minimizer_count"])]
            if [candidate["candidate_id"] for candidate in candidates] != (
                    expected_candidate_ids):
                raise CausalFamilyIndependentC7Rejected(
                    "independent C7 did not retain the complete minimizer "
                    "fibre for one presentation")
            canonical_field = (
                "canonical_f_orbit_signature" if level == "F" else
                "canonical_joint_fr_orbit_signature")
            if (
                    row[canonical_field] != min(
                        candidate["signature"] for candidate in candidates) or
                    identity_payload[canonical_field] != row[canonical_field]):
                raise CausalFamilyIndependentC7Rejected(
                    "independent C7 canonical signature changed")
            if level == "F":
                f_by_presentation[presentation_id] = row[
                    "independent_category_identity"]
                f_reference_by_presentation[presentation_id] = presentation
            else:
                _validate_reference(
                    row["parent_fusion_presentation"],
                    "complete-exact-nf-presentation@v1",
                    "independent C7 R parent")
                parent_id = row["parent_fusion_presentation"]["artifact_id"]
                parent = f_by_presentation.get(parent_id)
                if parent is None:
                    raise CausalFamilyIndependentC7Rejected(
                        "independent C7 R row names an absent F replay")
                if row["parent_fusion_presentation"] != (
                        f_reference_by_presentation[parent_id]):
                    raise CausalFamilyIndependentC7Rejected(
                        "independent C7 R row changed its exact F reference")
                _same_identity(
                    row["independent_fusion_parent"], parent,
                    "independent C7 reused F parent")
                _require_exact_f_projection(
                    row["independent_category_identity"], parent,
                    "independent C7 R-to-F projection")
    for field, expected in (
            ("fusion_replay_count", len(fusion)),
            ("braided_replay_count", len(braided))):
        value = body[field]
        if (
                not isinstance(value, int) or isinstance(value, bool) or
                value != expected):
            raise CausalFamilyIndependentC7Rejected(
                "independent C7 replay accounting changed")
    if exact["replay_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalFamilyIndependentC7Rejected(
            "family independent C7 address changed")
    return exact


class CausalFamilyIndependentC7Execution:
    """Process-local independent C7 result and exact evidence closure."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalFamilyIndependentC7Rejected(
                "family independent C7 execution lacks its exact factory")
        validated = validate_result(result)
        object.__setattr__(
            self, "_result_raw", CI.canonical_bytes(validated))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("family independent C7 is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("family independent C7 is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("family independent C7 is process-local")

    @property
    def result(self):
        return CI.loads_exact_json(self._result_raw.decode("utf-8"))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalFamilyIndependentC7Rejected(
                "artifact is outside this independent C7 execution") from exc


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "family independent C7 evidence")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "family independent C7 artifact address has unequal bytes")
    store[reference["artifact_id"]] = raw


def execute_family_independent_c7(resolved_package, primary_execution):
    """Replay every scalar SP2 independently with family-level reuse."""
    if not isinstance(
            resolved_package, PACKAGE.ResolvedCausalFiniteFamilyPackage):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 requires a freshly reopened package")
    if not isinstance(primary_execution, PRIMARY.CausalFamilyIdentityExecution):
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 requires the primary family identity capability")
    package, fusion, braided = PRIMARY._package_inventory(resolved_package)
    primary_result = primary_execution.result
    package_raw = CI.canonical_bytes(package)
    package_reference = CONTRACT.artifact_reference(
        package["package_id"], PACKAGE.SCHEMA, package_raw)
    primary_reference = PRIMARY.result_reference(primary_result)
    if primary_result["body"]["source_package"] != package_reference:
        raise CausalFamilyIndependentC7Rejected(
            "independent C7 primary result belongs to another package")
    for reference, label in (
            (package_reference, "source package"),
            (primary_reference, "primary identity result")):
        try:
            raw = primary_execution.artifact_bytes(reference["artifact_id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyIndependentC7Rejected(
                "independent C7 lacks its " + label) from exc
        _reference_matches_raw(reference, raw, "independent C7 " + label)

    replay = _batch_replay(fusion, braided, primary_result)
    implementation, implementation_raw, implementation_reference, sources = (
        _implementation_snapshot())
    evaluator_input_raw = CI.canonical_bytes(replay["evaluator_input"])
    evaluator_input_reference = CONTRACT.artifact_reference(
        "causal-family-independent-c7-evaluator-input-sha256-" +
        _sha256(evaluator_input_raw),
        INDEPENDENT.EVALUATOR_INPUT_SCHEMA, evaluator_input_raw)
    evaluator_output_raw = CI.canonical_bytes(replay["evaluator_output"])
    evaluator_output_reference = CONTRACT.artifact_reference(
        "causal-family-independent-c7-evaluator-output-sha256-" +
        _sha256(evaluator_output_raw),
        INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA, evaluator_output_raw)
    runtime_raw = CI.canonical_bytes(replay["runtime"])
    runtime_reference = CONTRACT.artifact_reference(
        replay["runtime"]["attestation_id"],
        INDEPENDENT.EXECUTION_RUNTIME.SCHEMA, runtime_raw)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": package["body"]["source_lane"],
        "source_package": package_reference,
        "primary_identity_result": primary_reference,
        "implementation": implementation_reference,
        "runtime_contract": runtime_reference,
        "evaluator_input": evaluator_input_reference,
        "evaluator_output": evaluator_output_reference,
        "canonical_based_ring_payload": replay[
            "canonical_based_ring_payload"],
        "canonical_to_source_minimizers": replay[
            "canonical_to_source_minimizers"],
        "fusion_replays": replay["fusion_replays"],
        "braided_replays": replay["braided_replays"],
        "fusion_replay_count": len(replay["fusion_replays"]),
        "braided_replay_count": len(replay["braided_replays"]),
        "minimizer_count": len(replay["canonical_to_source_minimizers"]),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "replay_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    artifacts = {
        artifact_id: primary_execution.artifact_bytes(artifact_id)
        for artifact_id in primary_execution.artifact_ids}
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"], sources[row["logical_name"]])
    for reference, raw in replay["logical_artifacts"].values():
        _put_artifact(artifacts, reference, raw)
    _put_artifact(
        artifacts, evaluator_input_reference, evaluator_input_raw)
    _put_artifact(
        artifacts, evaluator_output_reference, evaluator_output_raw)
    _put_artifact(artifacts, runtime_reference, runtime_raw)
    result_raw = CI.canonical_bytes(result)
    result_reference = CONTRACT.artifact_reference(
        result["replay_id"], SCHEMA, result_raw)
    _put_artifact(artifacts, result_reference, result_raw)
    return CausalFamilyIndependentC7Execution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)


def result_reference(document):
    validate_result(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document["replay_id"], SCHEMA, raw)
