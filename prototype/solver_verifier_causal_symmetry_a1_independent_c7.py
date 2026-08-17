"""Independent C7 identity/equivalence replay for causal A1 levels 1--4.

This layer consumes the exact two-path C6 assurance capability.  It does not
rerun construction, transport, pentagon, hexagon, or either C6 verifier.  For
each of the four distinct based-ring/rank subjects it runs the existing
independent scalar C7 algorithm: exhaustive based-ring relabel minimizers,
canonical saturated gauge-character lattices, and isolated exact monomial
evaluation.  The independently reminted F/R SP2 identities must equal the
primary SP2 identities already bound behind the C6 receipts.

The quantified candidate universe is exactly the four members of the supplied
C6 result.  Every unordered cross-member pair is retained once.  Their ranks
are 2, 3, 4, and 5, so simple-object cardinality proves all six pairs are not
monoidally equivalent.  This is not a global category census.  Level one is
also required to intersect exactly the unique joint-F/R match in the retained
full category cross-path; levels two through four acquire no such claim.

All outputs are candidate evidence.  Admission, release, current-view,
writer, product, family-census, and novelty authority remain false.
"""

import hashlib
import json
import os
import shutil
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as C7
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import exact_runtime_attestation_v3 as C7_RUNTIME
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_c6_assurance as C6_ASSURANCE
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-a1-independent-c7@v1-candidate"
MEMBER_SCHEMA = "scientific-causal-a1-independent-c7-member@v1-candidate"
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-a1-independent-c7-implementation@v1-candidate")

AUTHORITY = (
    "four_distinct_a1_subject_complete_independent_c7_identity_and_"
    "pairwise_rank_obstruction_candidate_no_admission_no_release")
MEMBER_AUTHORITY = (
    "one_a1_subject_complete_independent_relabel_gauge_c7_agreement_"
    "candidate_no_release")
IMPLEMENTATION_AUTHORITY = (
    "complete_independent_scalar_c7_per_distinct_a1_subject_"
    "no_primary_orbit_no_category_algebra")

RESULT_PREFIX = "causal-a1-independent-c7-result-sha256-"
MEMBER_PREFIX = "causal-a1-independent-c7-member-sha256-"
IMPLEMENTATION_PREFIX = "causal-a1-independent-c7-implementation-sha256-"
MATH_PREFIX = "causal-a1-independent-c7-math-sha256-"
COMPONENT_PREFIX = "causal-a1-independent-c7-component-sha256-"

RESULT_TAG = "autotqft-causal-a1-independent-c7-result@v1"
MEMBER_TAG = "autotqft-causal-a1-independent-c7-member@v1"
IMPLEMENTATION_TAG = "autotqft-causal-a1-independent-c7-implementation@v1"
MATH_TAG = "autotqft-causal-a1-independent-c7-math@v1"
COMPONENT_TAG = "autotqft-causal-a1-independent-c7-component@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_causal_symmetry_a1_independent_c7_v1_candidate.schema.json")
_LEVELS = (1, 2, 3, 4)
_RANKS = (2, 3, 4, 5)

_INDEPENDENT_C7_ALGORITHM = (
    "complete-canonical-label-minimizer-fibre-plus-sympy-"
    "saturated-lattice-plus-isolated-exact-monomials@v1")

_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_symmetry_a1_independent_c7.py",
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/canonical_gauge_lattice.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v3.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/kb_identity_v2.py",
    "prototype/solver_verifier_contract.py",
    "prototype/jl/Manifest.toml",
    "prototype/jl/Project.toml",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v3.schema.json",
    "prototype/schemas/identity_domain_registry_v1_proposal.schema.json",
    "prototype/schemas/scientific_causal_symmetry_a1_independent_c7_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "requirements.txt",
)

_PROHIBITED_COMPONENTS = (
    "prototype/jl/src/Spine.jl",
    "prototype/jl/src/GaugeClasses.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
)

_RESULT_TRUE_FIELDS = (
    "source_c6_process_local_capability_consumed",
    "complete_source_c6_artifact_inventory_bound",
    "all_primary_independent_c6_receipts_consumed",
    "one_distinct_based_ring_and_rank_per_member",
    "one_complete_independent_f_and_r_c7_replay_per_member",
    "complete_canonical_label_minimizer_fibre_per_member",
    "all_primary_independent_sp2_identities_agree",
    "all_unordered_member_pairs_quantified_exactly_once",
    "all_cross_member_pairs_proved_non_equivalent_by_rank",
    "level_1_full_category_crosspath_exactly_intersected",
    "four_singleton_category_identity_classes_established",
    "candidate_category_identity_computed",
    "candidate_equivalence_partition_computed",
    "independent_c7_assurance_established",
)

_MEMBER_TRUE_FIELDS = (
    "exact_c6_fusion_and_braided_subjects_consumed",
    "exact_primary_and_independent_c6_receipts_consumed",
    "complete_independent_f_c7_replay_computed",
    "complete_independent_r_c7_replay_computed",
    "complete_relabel_minimizer_fibres_enumerated",
    "complete_gauge_invariant_vectors_evaluated",
    "primary_independent_f_sp2_identity_agreement",
    "primary_independent_r_sp2_identity_agreement",
    "same_member_r_to_f_projection_agreement",
    "candidate_category_identity_computed",
    "independent_c7_assurance_established",
)

_FALSE_FIELDS = (
    "construction_recomputed",
    "logical_transport_recomputed",
    "pentagon_recomputed",
    "hexagon_recomputed",
    "primary_c6_recomputed",
    "independent_c6_recomputed",
    "category_algebra_recomputed",
    "shared_fusion_family_context_assumed",
    "shared_fusion_family_quotient_computed",
    "unknown_coordinates_selected",
    "solver_invoked",
    "solution_family_exhaustion_computed",
    "global_category_census_computed",
    "symmetry_family_census_authority",
    "category_rank_census_authority",
    "admission_authority",
    "release_qualification_established",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "novelty_authority",
    "scientific_authority",
)

_QUANTIFIER = {
    "domain": "exact-four-members-of-source-a1-c6-assurance-result@v1",
    "member_quantifier": (
        "for_every_source_member_exactly_one_complete_f_and_one_complete_r_"
        "independent_c7_replay"),
    "pair_quantifier": (
        "for_every_unordered_pair_of_distinct_source_members_exactly_once"),
    "universe_cardinality": 4,
    "unordered_pair_cardinality": 6,
    "global_category_census_claimed": False,
}

_MATH_FIELDS = {
    "level", "scope", "algorithm", "equivalence_ruleset",
    "logical_presentation", "primary_semantic_subject",
    "independent_semantic_subject", "independent_fusion_parent",
    "canonical_based_ring_payload", "canonical_to_source_minimizers",
    "complete_minimizer_fibre", "based_ring_automorphism_order",
    "scalar_f_coordinate_count", "scalar_r_coordinate_count",
    "scalar_gauge_vertex_count", "f_character_matrix_sha256",
    "joint_character_matrix_sha256", "invariant_evaluation_input",
    "invariant_evaluation_output", "exact_runtime_attestation",
    "all_f_signature_candidates", "all_joint_fr_signature_candidates",
    "canonical_f_orbit_signature", "canonical_joint_fr_orbit_signature",
    "complete_sp2_envelope_agreement", "category_algebra_recomputed",
    "unknown_coordinates_selected", "solver_invoked",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "c8_computed",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
}


class CausalA1IndependentC7Rejected(ValueError):
    """The exact source closure, replay, or quantified claim failed closed."""


class CausalA1IndependentC7Unavailable(RuntimeError):
    """The pinned isolated exact evaluator was unavailable."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _same_identity(left, right, label):
    try:
        same = left["id"] == right["id"] and CI.compare_identity_for_write(
            left, right)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " is not a complete exact identity") from exc
    if not same:
        raise CausalA1IndependentC7Rejected(label + " changed exact identity")
    return left


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(_SCHEMA_PATH, encoding="utf-8") as handle:
            schema = json.load(handle)
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 schema is unavailable or invalid") from exc
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 schema rejected the document") from exc


def _validate_reference(reference, schema, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " is not an exact artifact reference") from exc
    schemas = {schema} if isinstance(schema, str) else set(schema)
    if reference["artifact_schema"] not in schemas:
        raise CausalA1IndependentC7Rejected(label + " changed profile")
    expected_media = "application/json" if media_type is None else media_type
    if reference["media_type"] != expected_media:
        raise CausalA1IndependentC7Rejected(label + " changed media type")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(
        reference, reference["artifact_schema"], label,
        media_type=reference["media_type"])
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " cannot be rebound to exact bytes") from exc
    if expected != reference:
        raise CausalA1IndependentC7Rejected(
            label + " bytes differ from their exact reference")
    return raw


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "A1 independent C7 artifact")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "A1 independent C7 address has unequal bytes")
    store[reference["artifact_id"]] = raw


def _loads_canonical(raw, label):
    if not isinstance(raw, bytes):
        raise CausalA1IndependentC7Rejected(label + " is not bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1IndependentC7Rejected(
            label + " is not canonical exact JSON")
    return document


def _load_reference(store, reference, schema, label, *, canonical=True):
    _validate_reference(reference, schema, label)
    try:
        raw = store[reference["artifact_id"]]
    except KeyError as exc:
        raise CausalA1IndependentC7Rejected(label + " is absent") from exc
    _reference_matches_raw(reference, raw, label)
    if canonical:
        return _loads_canonical(raw, label)
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " is not duplicate-free exact JSON") from exc


def _component_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "json" and "/schemas/" in relative:
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _component_reference(relative, raw):
    schema, media_type = _component_profile(relative)
    artifact_id = COMPONENT_PREFIX + _sha256([
        COMPONENT_TAG, relative, _sha256(raw)])
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot():
    if any(relative in _COMPONENT_FILES for relative in _PROHIBITED_COMPONENTS):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 selected a primary orbit implementation")
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        path = os.path.join(_REPO, *relative.split("/"))
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 component is unavailable: " + relative
            ) from exc
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "per-distinct-based-ring-complete-independent-scalar-c7@v1"),
        "components": rows,
        "selected_component_bytes_bound": True,
        "one_distinct_based_ring_context_per_member": True,
        "canonical_n_recomputed": True,
        "complete_relabel_minimizer_fibre_recomputed": True,
        "complete_f_and_joint_fr_character_matrices_recomputed": True,
        "canonical_saturated_gauge_lattices_recomputed": True,
        "complete_exact_monomial_invariants_evaluated": True,
        "complete_sp2_envelopes_reminted": True,
        "primary_c7_orbit_implementation_imported": False,
        "cross_member_shared_fusion_family_assumed": False,
        "category_algebra_recomputed": False,
        "solver_invoked": False,
        "complete_transitive_import_closure_claimed": False,
        "admission_authority": False,
        "release_authority": False,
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
    return validate_implementation(document), sources


def validate_implementation(document):
    _schema_validate(document)
    if document.get("schema") != IMPLEMENTATION_SCHEMA:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 implementation changed schema")
    body = document["body"]
    required = {
        "authority", "implementation_profile", "components",
        "selected_component_bytes_bound",
        "one_distinct_based_ring_context_per_member",
        "canonical_n_recomputed",
        "complete_relabel_minimizer_fibre_recomputed",
        "complete_f_and_joint_fr_character_matrices_recomputed",
        "canonical_saturated_gauge_lattices_recomputed",
        "complete_exact_monomial_invariants_evaluated",
        "complete_sp2_envelopes_reminted",
        "primary_c7_orbit_implementation_imported",
        "cross_member_shared_fusion_family_assumed",
        "category_algebra_recomputed", "solver_invoked",
        "complete_transitive_import_closure_claimed",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    }
    true_fields = (
        "selected_component_bytes_bound",
        "one_distinct_based_ring_context_per_member",
        "canonical_n_recomputed",
        "complete_relabel_minimizer_fibre_recomputed",
        "complete_f_and_joint_fr_character_matrices_recomputed",
        "canonical_saturated_gauge_lattices_recomputed",
        "complete_exact_monomial_invariants_evaluated",
        "complete_sp2_envelopes_reminted",
    )
    false_fields = (
        "primary_c7_orbit_implementation_imported",
        "cross_member_shared_fusion_family_assumed",
        "category_algebra_recomputed", "solver_invoked",
        "complete_transitive_import_closure_claimed",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    )
    rows = body.get("components")
    if (
            set(body) != required or
            body["authority"] != IMPLEMENTATION_AUTHORITY or
            body["implementation_profile"] !=
                "per-distinct-based-ring-complete-independent-scalar-c7@v1" or
            any(body[field] is not True for field in true_fields) or
            any(body[field] is not False for field in false_fields) or
            not isinstance(rows, list) or
            [row.get("logical_name") for row in rows
             if isinstance(row, dict)] != sorted(_COMPONENT_FILES) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} for row in rows)):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 implementation crossed its boundary")
    for row in rows:
        schema, media_type = _component_profile(row["logical_name"])
        _validate_reference(
            row["artifact"], schema,
            "A1 independent C7 implementation component",
            media_type=media_type)
    if document["implementation_id"] != _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 implementation address changed")
    return document


def implementation_reference(document):
    validate_implementation(document)
    return CONTRACT.artifact_reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA,
        CI.canonical_bytes(document))


def _math_reference(math, member_level, category_level):
    raw = CI.canonical_bytes(math)
    artifact_id = MATH_PREFIX + _sha256([
        MATH_TAG, member_level, category_level, _sha256(raw)])
    return CONTRACT.artifact_reference(artifact_id, C7.MATH_SCHEMA, raw)


def _runtime_reference(runtime):
    C7_RUNTIME.validate_recorded(runtime, repo=_REPO)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], C7_RUNTIME.SCHEMA,
        CI.canonical_bytes(runtime))


def _identity_fields(identity, level, label):
    try:
        K2.validate_spine_identity(identity, expected_level=level)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " is not a complete SP2 identity") from exc
    return identity


def _validate_signature_rows(rows, prefix, count):
    if (
            not isinstance(rows, list) or len(rows) != count or
            rows != sorted(rows, key=lambda row: row.get("candidate_id", "")) or
            any(not isinstance(row, dict) or
                set(row) != {"candidate_id", "signature"} or
                row["candidate_id"] != "%s-%08d" % (prefix, index) or
                not isinstance(row["signature"], str)
                for index, row in enumerate(rows))):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 signature candidate universe changed")
    for row in rows:
        try:
            signature = CI.loads_exact_json(row["signature"])
        except (TypeError, ValueError) as exc:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 signature is not exact JSON") from exc
        if CI.canonical_json(signature) != row["signature"]:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 signature is not canonical")


def _reconstruct_math_evidence(logical, *, level):
    """Reconstruct the exact non-evaluator transcript from logical bytes.

    This checker-side derivation intentionally does not call
    ``replay_category_identity`` or the Julia evaluator.  It binds the recorded
    C7 transcript to the complete logical coordinate universe, the exhaustive
    relabel-minimizer fibre, and the independently constructed character
    matrices.  The recorded exact evaluator vectors are joined to this freshly
    derived candidate metadata later by ``_complete_signatures``.
    """
    try:
        if level == "F":
            F_ARTIFACT.validate_logical_presentation_identity(logical)
            logical_f = logical
            logical_r = None
        elif level == "R":
            R_ARTIFACT.validate_logical_presentation_identity(logical)
            logical_r = logical
            logical_f = logical_r["payload"]["f_logical_presentation"]
            F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        else:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 math level is not F or R")
        n_logical = logical_f["payload"]["n_logical_presentation"]
        labels, unit, tensor = C7._n_data(n_logical)
        if any(value > 1 for value in tensor.values()):
            raise CausalA1IndependentC7Rejected(
                "A1 independent scalar C7 received genuine multiplicity")
        canonical_payload, minimizers = C7._canonical_ring_and_minimizers(
            labels, unit, tensor)
        canonical_labels = canonical_payload["labels"]
        canonical_unit = canonical_payload["unit"]
        canonical_tensor = {
            (row[0], row[1], row[2]): row[3]
            for row in canonical_payload["N"]
        }
        fkeys, rkeys, vertices, f_matrix, joint_matrix = C7._coordinate_data(
            canonical_labels, canonical_unit, canonical_tensor)
        source_f = C7._source_f_table(
            logical_f, labels, unit, tensor)
        source_r = (
            None if logical_r is None else
            C7._source_r_table(logical_r, labels, unit, tensor))

        evaluator_candidates = []
        signature_metadata = []
        f_cache = {}
        joint_cache = {}
        for index, minimizer in enumerate(minimizers):
            f_values = C7._pull_values(fkeys, source_f, minimizer)
            descriptor, metadata = C7._signature_candidate(
                "F-%08d" % index, f_values, f_matrix, f_cache)
            evaluator_candidates.append(descriptor)
            signature_metadata.append(metadata)
            if source_r is not None:
                r_values = C7._pull_values(rkeys, source_r, minimizer)
                descriptor, metadata = C7._signature_candidate(
                    "R-%08d" % index, f_values + r_values,
                    joint_matrix, joint_cache)
                evaluator_candidates.append(descriptor)
                signature_metadata.append(metadata)
        evaluator_candidates.sort(key=lambda row: row["candidate_id"])
        signature_metadata.sort(key=lambda row: row["candidate_id"])
    except CausalA1IndependentC7Rejected:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 math could not be reconstructed from logical "
            "coordinates") from exc
    return {
        "labels": labels,
        "unit": unit,
        "sparse_n": C7._sparse_n(labels, tensor),
        "canonical_payload": canonical_payload,
        "minimizers": [list(row) for row in minimizers],
        "scalar_f_coordinate_count": len(fkeys),
        "scalar_r_coordinate_count": len(rkeys) if level == "R" else 0,
        "scalar_gauge_vertex_count": len(vertices),
        "f_character_matrix_sha256": _sha256(f_matrix),
        "joint_character_matrix_sha256": (
            _sha256(joint_matrix) if level == "R" else None),
        "evaluator_input": {
            "schema": C7.EVALUATOR_INPUT_SCHEMA,
            "candidates": evaluator_candidates,
        },
        "signature_metadata": signature_metadata,
    }


def _based_ring_rank(identity, label):
    try:
        based_ring = identity["payload"]["based_ring_identity"]
        K2.validate_based_ring_identity(based_ring)
        payload = based_ring["payload"]
        rank = payload["rank"]
        if len(payload["labels"]) != rank:
            raise ValueError("based-ring label cardinality differs from rank")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            label + " lacks a mechanically valid based-ring rank") from exc
    return rank


def _validate_math(math, logical, primary_identity, *, level):
    if (
            not isinstance(math, dict) or
            set(math) != {"schema", "body"} or
            math.get("schema") != C7.MATH_SCHEMA or
            not isinstance(math.get("body"), dict) or
            set(math["body"]) != _MATH_FIELDS):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 math profile changed")
    body = math["body"]
    expected_ruleset = (
        C7.F_EQUIVALENCE_RULESET if level == "F" else
        C7.R_EQUIVALENCE_RULESET)
    false_fields = (
        "category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_computed",
        "solution_set_orbit_partition_computed",
        "global_braiding_enumeration_computed", "c8_computed",
        "admission_authority", "current_view_authority",
        "released_authority", "writer_authority", "product_authority",
    )
    minimizers = body.get("canonical_to_source_minimizers")
    payload = body.get("canonical_based_ring_payload")
    reconstructed = _reconstruct_math_evidence(logical, level=level)
    if (
            body.get("level") != level or
            body.get("scope") !=
                "one-complete-multiplicity-free-presentation-full-sp2-replay" or
            body.get("algorithm") != _INDEPENDENT_C7_ALGORITHM or
            body.get("equivalence_ruleset") != expected_ruleset or
            body.get("complete_minimizer_fibre") is not True or
            body.get("complete_sp2_envelope_agreement") is not True or
            any(body.get(field) is not False for field in false_fields) or
            not isinstance(payload, dict) or
            payload.get("schema") != K2.BASED_RING_KEY_SCHEMA or
            not isinstance(minimizers, list) or not minimizers or
            minimizers != sorted(minimizers) or
            len({tuple(row) for row in minimizers}) != len(minimizers) or
            body.get("based_ring_automorphism_order") != len(minimizers) or
            payload.get("automorphism_order") != len(minimizers) or
            payload != reconstructed["canonical_payload"] or
            minimizers != reconstructed["minimizers"] or
            body.get("scalar_f_coordinate_count") !=
                reconstructed["scalar_f_coordinate_count"] or
            body.get("scalar_r_coordinate_count") !=
                reconstructed["scalar_r_coordinate_count"] or
            body.get("scalar_gauge_vertex_count") !=
                reconstructed["scalar_gauge_vertex_count"] or
            body.get("f_character_matrix_sha256") !=
                reconstructed["f_character_matrix_sha256"] or
            body.get("joint_character_matrix_sha256") !=
                reconstructed["joint_character_matrix_sha256"] or
            body.get("invariant_evaluation_input") !=
                reconstructed["evaluator_input"]):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 math crossed its complete replay boundary")
    _same_identity(
        body["logical_presentation"], logical,
        "A1 independent C7 logical presentation")
    _same_identity(
        body["primary_semantic_subject"], primary_identity,
        "A1 independent C7 primary subject")
    _same_identity(
        body["independent_semantic_subject"], primary_identity,
        "A1 independent C7 reminted subject")
    independent = _identity_fields(
        body["independent_semantic_subject"], level,
        "A1 independent C7 subject")
    if independent["payload"]["based_ring_identity"]["payload"] != payload:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 canonical based ring changed")
    fusion_parent = _identity_fields(
        body["independent_fusion_parent"], "F",
        "A1 independent C7 fusion parent")
    if level == "F":
        _same_identity(fusion_parent, independent, "A1 C7 F parent identity")
    else:
        _same_identity(
            fusion_parent, K2.expected_f_parent_identity(independent),
            "A1 C7 R-to-F projection")
    evaluator_input = body["invariant_evaluation_input"]
    evaluator_output = body["invariant_evaluation_output"]
    expected_ids = [
        row["candidate_id"] for row in evaluator_input["candidates"]]
    input_rows = evaluator_input.get("candidates")
    output_rows = evaluator_output.get("results")
    output_fields = {
        "schema", "input_sha256", "candidate_count", "results",
        "exact_algebraic_arithmetic",
        "primary_c7_orbit_implementation_imported",
        "category_identity_minted", "category_verdict_issued",
        "released_authority", "product_authority",
    }
    if (
            set(evaluator_input) != {"schema", "candidates"} or
            evaluator_input.get("schema") != C7.EVALUATOR_INPUT_SCHEMA or
            not isinstance(input_rows, list) or
            [row.get("candidate_id") for row in input_rows] != expected_ids or
            not isinstance(evaluator_output, dict) or
            set(evaluator_output) != output_fields or
            evaluator_output.get("schema") != C7.EVALUATOR_OUTPUT_SCHEMA or
            evaluator_output.get("input_sha256") !=
                _sha256(CI.canonical_bytes(evaluator_input)) or
            evaluator_output.get("candidate_count") != len(expected_ids) or
            not isinstance(output_rows, list) or
            [row.get("candidate_id") for row in output_rows] != expected_ids or
            any(not isinstance(row, dict) or set(row) != {
                    "candidate_id", "invariant_vector"}
                for row in output_rows) or
            evaluator_output.get("exact_algebraic_arithmetic") is not True or
            any(evaluator_output.get(field) is not False for field in (
                "primary_c7_orbit_implementation_imported",
                "category_identity_minted", "category_verdict_issued",
                "released_authority", "product_authority"))):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 evaluator accounting changed")
    try:
        signature_rows, _minimum = C7._complete_signatures(
            reconstructed["signature_metadata"], evaluator_output)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 evaluator vectors do not derive exact "
            "signatures") from exc
    derived_f_rows = [
        row for row in signature_rows
        if row["candidate_id"].startswith("F-")]
    derived_r_rows = [
        row for row in signature_rows
        if row["candidate_id"].startswith("R-")]
    f_rows = body["all_f_signature_candidates"]
    r_rows = body["all_joint_fr_signature_candidates"]
    _validate_signature_rows(f_rows, "F", len(minimizers))
    if f_rows != derived_f_rows:
        raise CausalA1IndependentC7Rejected(
            "A1 independent F signatures do not derive from evaluator vectors")
    f_signature = min(row["signature"] for row in derived_f_rows)
    if body["canonical_f_orbit_signature"] != f_signature:
        raise CausalA1IndependentC7Rejected(
            "A1 independent F signature is not canonical")
    if level == "F":
        if (
                derived_r_rows != [] or r_rows != [] or
                body["canonical_joint_fr_orbit_signature"] is not None):
            raise CausalA1IndependentC7Rejected(
                "A1 independent F C7 acquired joint-F/R evidence")
        joint_signature = None
    else:
        _validate_signature_rows(r_rows, "R", len(minimizers))
        if r_rows != derived_r_rows:
            raise CausalA1IndependentC7Rejected(
                "A1 independent R signatures do not derive from evaluator "
                "vectors")
        joint_signature = min(row["signature"] for row in derived_r_rows)
        if body["canonical_joint_fr_orbit_signature"] != joint_signature:
            raise CausalA1IndependentC7Rejected(
                "A1 independent joint-F/R signature is not canonical")
    reminted_fusion = K2.mint_spine_identity(
        "F", reconstructed["labels"], reconstructed["unit"],
        reconstructed["sparse_n"],
        canonical_f_orbit_signature=f_signature)
    _same_identity(
        fusion_parent, reminted_fusion,
        "A1 independent C7 evaluator-derived F envelope")
    reminted = (
        reminted_fusion if level == "F" else
        K2.mint_spine_identity(
            "R", reconstructed["labels"], reconstructed["unit"],
            reconstructed["sparse_n"],
            canonical_f_orbit_signature=f_signature,
            canonical_joint_fr_orbit_signature=joint_signature))
    _same_identity(
        independent, reminted,
        "A1 independent C7 evaluator-derived SP2 envelope")
    try:
        C7_RUNTIME.validate_recorded(
            body["exact_runtime_attestation"], repo=_REPO)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 runtime attestation changed") from exc
    return math


def _member_reference(document):
    validate_member(document)
    return CONTRACT.artifact_reference(
        document["member_id"], MEMBER_SCHEMA, CI.canonical_bytes(document))


def result_reference(document):
    validate_result(document)
    return CONTRACT.artifact_reference(
        document["result_id"], SCHEMA, CI.canonical_bytes(document))


def validate_member(document):
    _schema_validate(document)
    if document.get("schema") != MEMBER_SCHEMA:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 member changed schema")
    body = document["body"]
    required = {
        "activation", "authority", "source_lane", "level", "rank",
        "source_c6_member", "based_ring_identity", "fusion_subject",
        "braided_subject", "logical_f", "logical_r",
        "primary_fusion_c6_receipt", "independent_fusion_c6_receipt",
        "fusion_c6_assurance_receipt", "primary_braided_c6_receipt",
        "independent_braided_c6_receipt", "braided_c6_assurance_receipt",
        "primary_f_sp2_identity", "primary_r_sp2_identity",
        "independent_f_math", "independent_r_math",
        "independent_f_runtime", "independent_r_runtime",
        "independent_f_sp2_identity", "independent_r_sp2_identity",
        "fusion_equivalence_ruleset", "braided_equivalence_ruleset",
        "level_1_category_crosspath", "level_1_crosspath_pair_ordinal",
        "level_1_crosspath_exact_intersection", *_MEMBER_TRUE_FIELDS,
        *_FALSE_FIELDS,
    }
    if (
            set(body) != required or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != MEMBER_AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["level"] not in _LEVELS or
            body["rank"] != body["level"] + 1 or
            body["fusion_equivalence_ruleset"] != C7.F_EQUIVALENCE_RULESET or
            body["braided_equivalence_ruleset"] != C7.R_EQUIVALENCE_RULESET or
            any(body[field] is not True for field in _MEMBER_TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 member crossed its candidate boundary")
    for field, schema in (
            ("source_c6_member", C6_ASSURANCE.MEMBER_SCHEMA),
            ("based_ring_identity", "canonical-identity@v1"),
            ("fusion_subject", "complete-exact-nf-presentation@v1"),
            ("braided_subject", "complete-exact-nfr-presentation@v1"),
            ("logical_f", F_ARTIFACT.LOGICAL_SCHEMA),
            ("logical_r", R_ARTIFACT.LOGICAL_SCHEMA),
            ("primary_fusion_c6_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_fusion_c6_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("fusion_c6_assurance_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("primary_braided_c6_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_braided_c6_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("braided_c6_assurance_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_f_math", C7.MATH_SCHEMA),
            ("independent_r_math", C7.MATH_SCHEMA),
            ("independent_f_runtime", C7_RUNTIME.SCHEMA),
            ("independent_r_runtime", C7_RUNTIME.SCHEMA)):
        _validate_reference(body[field], schema, "A1 independent C7 " + field)
    f_identity = _identity_fields(
        body["independent_f_sp2_identity"], "F", "A1 independent F SP2")
    r_identity = _identity_fields(
        body["independent_r_sp2_identity"], "R", "A1 independent R SP2")
    _same_identity(
        body["primary_f_sp2_identity"], f_identity,
        "A1 primary-independent F SP2")
    _same_identity(
        body["primary_r_sp2_identity"], r_identity,
        "A1 primary-independent R SP2")
    _same_identity(
        K2.expected_f_parent_identity(r_identity), f_identity,
        "A1 independent member R-to-F projection")
    f_rank = _based_ring_rank(f_identity, "A1 independent member F SP2")
    r_rank = _based_ring_rank(r_identity, "A1 independent member R SP2")
    _same_identity(
        f_identity["payload"]["based_ring_identity"],
        r_identity["payload"]["based_ring_identity"],
        "A1 independent member F/R based ring")
    if f_rank != body["rank"] or r_rank != body["rank"]:
        raise CausalA1IndependentC7Rejected(
            "A1 independent member declared rank differs from its F/R SP2")
    if f_identity["payload"]["based_ring_identity"]["id"] != (
            body["based_ring_identity"]["artifact_id"]):
        raise CausalA1IndependentC7Rejected(
            "A1 independent member F based-ring reference changed")
    if body["level"] == 1:
        _validate_reference(
            body["level_1_category_crosspath"],
            "symmetry-category-crosspath-replay@v1",
            "A1 level-one category cross-path")
        if (
                body["level_1_crosspath_pair_ordinal"] != 4 or
                body["level_1_crosspath_exact_intersection"] is not True):
            raise CausalA1IndependentC7Rejected(
                "A1 level-one cross-path intersection changed")
    elif any(value is not None for value in (
            body["level_1_category_crosspath"],
            body["level_1_crosspath_pair_ordinal"])) or (
            body["level_1_crosspath_exact_intersection"] is not False):
        raise CausalA1IndependentC7Rejected(
            "A1 level two-through-four acquired a category cross-path")
    if document["member_id"] != _content_id(
            MEMBER_PREFIX, MEMBER_TAG, body):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 member address changed")
    return document


def _validate_inventory_rows(rows, expected_count, label):
    if (
            not isinstance(rows, list) or len(rows) != expected_count or
            rows != sorted(rows, key=lambda row: row.get("artifact_id", "")) or
            len({row.get("artifact_id") for row in rows}) != len(rows) or
            any(not isinstance(row, dict) or set(row) != {
                "artifact_id", "byte_count", "sha256"} or
                not isinstance(row["artifact_id"], str) or
                not row["artifact_id"] or
                not isinstance(row["byte_count"], int) or
                isinstance(row["byte_count"], bool) or row["byte_count"] < 0 or
                not isinstance(row["sha256"], str) or len(row["sha256"]) != 64
                for row in rows)):
        raise CausalA1IndependentC7Rejected(
            label + " inventory is incomplete or noncanonical")
    return rows


def validate_result(document):
    _schema_validate(document)
    if document.get("schema") != SCHEMA:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 result changed schema")
    body = document["body"]
    required = {
        "activation", "authority", "source_lane", "source_c6_assurance",
        "source_c6_inventory", "source_c6_artifact_count",
        "source_c6_inventory_sha256", "implementation",
        "generated_artifact_index", "generated_artifact_count",
        "generated_artifact_index_sha256", "quantifier", "levels", "ranks",
        "members", "member_count", "pairwise_non_equivalence",
        "unordered_pair_count", "identity_classes", "identity_class_count",
        *_RESULT_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    rows = body.get("members")
    pairs = body.get("pairwise_non_equivalence")
    classes = body.get("identity_classes")
    source_inventory = body.get("source_c6_inventory")
    generated = body.get("generated_artifact_index")
    member_fields = {
        "level", "rank", "based_ring_identity", "category_identity",
        "member",
    }
    pair_fields = {
        "left_level", "right_level", "left_rank", "right_rank",
        "left_based_ring_identity", "right_based_ring_identity",
        "left_category_identity", "right_category_identity", "outcome",
        "obstruction", "all_simple_object_cardinalities_compared",
        "gauge_or_relabel_search_needed_for_cross_member_obstruction",
    }
    class_fields = {"class_ordinal", "member_levels", "category_identity"}
    if (
            set(body) != required or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["quantifier"] != _QUANTIFIER or
            body["levels"] != list(_LEVELS) or
            body["ranks"] != list(_RANKS) or
            any(body[field] is not True for field in _RESULT_TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS) or
            not isinstance(rows, list) or len(rows) != 4 or
            [row.get("level") for row in rows if isinstance(row, dict)] !=
                list(_LEVELS) or
            [row.get("rank") for row in rows if isinstance(row, dict)] !=
                list(_RANKS) or
            any(not isinstance(row, dict) or set(row) != member_fields
                for row in rows) or
            body["member_count"] != len(rows) or
            not isinstance(pairs, list) or len(pairs) != 6 or
            any(not isinstance(row, dict) or set(row) != pair_fields
                for row in pairs) or
            body["unordered_pair_count"] != len(pairs) or
            not isinstance(classes, list) or len(classes) != 4 or
            any(not isinstance(row, dict) or set(row) != class_fields
                for row in classes) or
            body["identity_class_count"] != len(classes)):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 result crossed its finite candidate boundary")
    _validate_reference(
        body["source_c6_assurance"], C6_ASSURANCE.SCHEMA,
        "A1 independent C7 source C6 result")
    _validate_reference(
        body["implementation"], IMPLEMENTATION_SCHEMA,
        "A1 independent C7 implementation")
    _validate_inventory_rows(
        source_inventory, body["source_c6_artifact_count"], "source C6")
    if body["source_c6_inventory_sha256"] != _sha256(source_inventory):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 source inventory digest changed")
    if (
            not isinstance(generated, list) or
            generated != sorted(generated, key=lambda row: row["artifact_id"]) or
            len({row.get("artifact_id") for row in generated}) != len(generated) or
            body["generated_artifact_count"] != len(generated) or
            body["generated_artifact_index_sha256"] != _sha256(generated)):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 generated artifact index changed")
    for reference in generated:
        _validate_reference(
            reference, reference["artifact_schema"],
            "A1 independent C7 generated artifact",
            media_type=reference["media_type"])
    based_ring_ids = set()
    category_ids = set()
    member_refs = []
    by_level = {}
    for row in rows:
        _validate_reference(
            row["based_ring_identity"], "canonical-identity@v1",
            "A1 independent C7 result based ring")
        _validate_reference(
            row["member"], MEMBER_SCHEMA,
            "A1 independent C7 result member")
        identity = _identity_fields(
            row["category_identity"], "R",
            "A1 independent C7 result category identity")
        if _based_ring_rank(
                identity, "A1 independent C7 result category identity") != (
                row["rank"]):
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 result declared rank differs from its SP2")
        if row["category_identity"]["payload"]["based_ring_identity"]["id"] != (
                row["based_ring_identity"]["artifact_id"]):
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 result changed identity based ring")
        based_ring_ids.add(row["based_ring_identity"]["artifact_id"])
        category_ids.add(row["category_identity"]["id"])
        member_refs.append(row["member"])
        by_level[row["level"]] = row
    if len(based_ring_ids) != 4 or len(category_ids) != 4:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 collapsed distinct member identities")
    expected_pairs = []
    for left_index, left in enumerate(rows):
        for right in rows[left_index + 1:]:
            expected_pairs.append((left, right))
    for actual, (left, right) in zip(pairs, expected_pairs):
        if (
                actual["left_level"] != left["level"] or
                actual["right_level"] != right["level"] or
                actual["left_rank"] != left["rank"] or
                actual["right_rank"] != right["rank"] or
                actual["left_rank"] == actual["right_rank"] or
                actual["left_based_ring_identity"] !=
                    left["based_ring_identity"] or
                actual["right_based_ring_identity"] !=
                    right["based_ring_identity"] or
                actual["left_category_identity"] != left["category_identity"] or
                actual["right_category_identity"] !=
                    right["category_identity"] or
                actual["outcome"] != "PROVED_NON_EQUIVALENT" or
                actual["obstruction"] !=
                    "simple_object_cardinality_mismatch" or
                actual["all_simple_object_cardinalities_compared"] is not True or
                actual[
                    "gauge_or_relabel_search_needed_for_cross_member_obstruction"]
                    is not False):
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 pairwise quantifier changed")
    for ordinal, (actual, row) in enumerate(zip(classes, rows), 1):
        if actual != {
                "class_ordinal": ordinal,
                "member_levels": [row["level"]],
                "category_identity": row["category_identity"]}:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 identity partition changed")
    generated_ids = {row["artifact_id"] for row in generated}
    required_generated = {
        body["implementation"]["artifact_id"],
        *(row["artifact_id"] for row in member_refs),
    }
    if not required_generated.issubset(generated_ids):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 generated index omitted a root dependency")
    if document["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 result address changed")
    return document


def _source_inventory(execution):
    rows = []
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        rows.append({
            "artifact_id": artifact_id,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    rows.sort(key=lambda row: row["artifact_id"])
    return rows


def _receipt(store, reference, label):
    document = _load_reference(
        store, reference, CONTRACT.RECEIPT_SCHEMA, label)
    try:
        CONTRACT.validate_verification_receipt(document)
    except Exception as exc:
        raise CausalA1IndependentC7Rejected(
            label + " is not a valid receipt") from exc
    return document


def _source_member_inputs(store, result_row):
    member = C6_ASSURANCE.validate_member(_load_reference(
        store, result_row["assurance_member"], C6_ASSURANCE.MEMBER_SCHEMA,
        "A1 independent C7 source C6 member"))
    body = member["body"]
    if any(result_row[field] != body[field] for field in (
            "level", "rank", "based_ring_identity", "physical_presentation",
            "fusion_projection")):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 source C6 member changed subject")
    primary = PRIMARY.validate_qualification(_load_reference(
        store, body["source_primary_qualification"],
        PRIMARY.QUALIFICATION_SCHEMA,
        "A1 independent C7 primary qualification"))
    pbody = primary["body"]
    if any(pbody[field] != body[field] for field in (
            "level", "rank", "based_ring_identity", "physical_presentation",
            "fusion_projection", "logical_f", "logical_r")):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 primary qualification changed C6 subject")
    f_path = body["fusion_path"]
    r_path = body["braided_path"]
    receipts = {
        "primary_f": _receipt(
            store, f_path["primary_receipt"], "A1 primary F C6 receipt"),
        "independent_f": _receipt(
            store, f_path["independent_receipt"],
            "A1 independent F C6 receipt"),
        "assurance_f": _receipt(
            store, f_path["assurance_receipt"], "A1 composite F C6 receipt"),
        "primary_r": _receipt(
            store, r_path["primary_receipt"], "A1 primary R C6 receipt"),
        "independent_r": _receipt(
            store, r_path["independent_receipt"],
            "A1 independent R C6 receipt"),
        "assurance_r": _receipt(
            store, r_path["assurance_receipt"], "A1 composite R C6 receipt"),
    }
    for level, path, keys in (
            ("F", f_path, ("primary_f", "independent_f", "assurance_f")),
            ("R", r_path, ("primary_r", "independent_r", "assurance_r"))):
        for key in keys:
            receipt = receipts[key]
            if receipt["body"]["subject"] != path["subject"] or (
                    receipt["body"]["outcome"] != "PROVED"):
                raise CausalA1IndependentC7Rejected(
                    "A1 independent C7 consumed a changed " + level +
                    " C6 receipt/subject")
    expected_receipt_roles = {
        "primary_f": "primary_exact",
        "primary_r": "dependent_exact",
        "independent_f": "independent_exact_replay",
        "independent_r": "independent_exact_replay",
        "assurance_f": "assurance_composite_exact_replay",
        "assurance_r": "assurance_composite_exact_replay",
    }
    expected_profiles = {
        "primary_f": "fusion-category-validity@v1",
        "independent_f": "fusion-category-validity@v1",
        "assurance_f": "fusion-category-validity@v1",
        "primary_r": "braided-fusion-category-validity@v1",
        "independent_r": "braided-fusion-category-validity@v1",
        "assurance_r": "braided-fusion-category-validity@v1",
    }
    if any(
            receipts[key]["body"]["verifier_role"] != role or
            receipts[key]["body"]["proposition_profile"] !=
                expected_profiles[key]
            for key, role in expected_receipt_roles.items()):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 changed a primary/independent/composite "
            "C6 evidence role")
    logical_f = _load_reference(
        store, body["logical_f"], F_ARTIFACT.LOGICAL_SCHEMA,
        "A1 independent C7 logical F")
    logical_r = _load_reference(
        store, body["logical_r"], R_ARTIFACT.LOGICAL_SCHEMA,
        "A1 independent C7 logical R")
    try:
        F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        R_ARTIFACT.validate_logical_presentation_identity(logical_r)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 logical presentation is invalid") from exc
    _same_identity(
        logical_r["payload"]["f_logical_presentation"], logical_f,
        "A1 independent C7 logical R-to-F projection")
    primary_f_identity = _load_reference(
        store, pbody["primary_f_sp2_identity"], "canonical-identity@v1",
        "A1 independent C7 primary F SP2 identity")
    primary_r_identity = _load_reference(
        store, pbody["primary_r_sp2_identity"], "canonical-identity@v1",
        "A1 independent C7 primary R SP2 identity")
    _identity_fields(
        primary_f_identity, "F", "A1 independent C7 primary F SP2")
    _identity_fields(
        primary_r_identity, "R", "A1 independent C7 primary R SP2")
    _same_identity(
        K2.expected_f_parent_identity(primary_r_identity),
        primary_f_identity, "A1 independent C7 primary R-to-F projection")
    based_ring = _load_reference(
        store, body["based_ring_identity"], "canonical-identity@v1",
        "A1 independent C7 based-ring identity")
    try:
        K2.validate_based_ring_identity(based_ring)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 based-ring subject is invalid") from exc
    _same_identity(
        primary_f_identity["payload"]["based_ring_identity"], based_ring,
        "A1 independent C7 primary based-ring subject")
    if (
            based_ring["payload"]["rank"] != body["rank"] or
            len(based_ring["payload"]["labels"]) != body["rank"] or
            _based_ring_rank(
                primary_f_identity,
                "A1 independent C7 source primary F identity") != body["rank"] or
            _based_ring_rank(
                primary_r_identity,
                "A1 independent C7 source primary R identity") != body["rank"]):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 source body rank differs from its based ring/SP2")
    return {
        "member": member,
        "source_member_reference": C6_ASSURANCE._member_reference(member),
        "source_body": body,
        "primary": primary,
        "receipts": receipts,
        "logical_f": logical_f,
        "logical_r": logical_r,
        "primary_f_identity": primary_f_identity,
        "primary_r_identity": primary_r_identity,
        "based_ring": based_ring,
    }


def _crosspath_reference(store, c6_result):
    primary_result = PRIMARY.validate_result(_load_reference(
        store, c6_result["body"]["source_primary_qualification"],
        PRIMARY.SCHEMA, "A1 independent C7 source primary result"))
    package = PACKAGE.validate_package(_load_reference(
        store, primary_result["body"]["source_package"], PACKAGE.SCHEMA,
        "A1 independent C7 source package"))
    return package["body"]["level_1_category_crosspath_replay"]


def _validate_member_source_bindings(
        member_body, inputs, crosspath_reference, crosspath_pair):
    """Join every retained C7 member input back to the exact C6 closure."""
    source_body = inputs["source_body"]
    expected = {
        "level": source_body["level"],
        "rank": source_body["rank"],
        "source_c6_member": inputs["source_member_reference"],
        "based_ring_identity": source_body["based_ring_identity"],
        "fusion_subject": source_body["fusion_projection"],
        "braided_subject": source_body["physical_presentation"],
        "logical_f": source_body["logical_f"],
        "logical_r": source_body["logical_r"],
        "primary_fusion_c6_receipt": source_body["fusion_path"][
            "primary_receipt"],
        "independent_fusion_c6_receipt": source_body["fusion_path"][
            "independent_receipt"],
        "fusion_c6_assurance_receipt": source_body["fusion_path"][
            "assurance_receipt"],
        "primary_braided_c6_receipt": source_body["braided_path"][
            "primary_receipt"],
        "independent_braided_c6_receipt": source_body["braided_path"][
            "independent_receipt"],
        "braided_c6_assurance_receipt": source_body["braided_path"][
            "assurance_receipt"],
        "level_1_category_crosspath": crosspath_reference,
        "level_1_crosspath_pair_ordinal": crosspath_pair,
        "level_1_crosspath_exact_intersection":
            source_body["level"] == 1,
    }
    if any(member_body.get(field) != value for field, value in expected.items()):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 member changed an exact C6 input binding")
    _same_identity(
        member_body["primary_f_sp2_identity"], inputs["primary_f_identity"],
        "A1 independent C7 member/source primary F identity")
    _same_identity(
        member_body["primary_r_sp2_identity"], inputs["primary_r_identity"],
        "A1 independent C7 member/source primary R identity")
    _same_identity(
        inputs["primary_f_identity"]["payload"]["based_ring_identity"],
        inputs["based_ring"],
        "A1 independent C7 member/source based ring")
    return member_body


def _validate_crosspath_intersection(
        crosspath, crosspath_reference, independent_f, independent_r):
    expected_checks = {
        "category_input_was_N_only": True,
        "category_solve_frozen_before_symmetry_release_read": True,
        "category_global_f_coverage_replayed": True,
        "category_global_f_quotient_replayed": True,
        "category_all_hexagon_solution_sets_replayed": True,
        "category_joint_f_r_quotient_replayed": True,
        "all_category_presentations_freshly_verified": True,
        "symmetry_formula_and_general_verifier_replayed": True,
        "based_ring_identity_equal": True,
        "exact_joint_f_r_identity_match_unique": True,
        "external_source_input_used": False,
        "product_ingest_performed": False,
    }
    category_phase = crosspath.get("category_phase", {})
    category_replay = category_phase.get("independent_replay", {})
    projection = crosspath.get("scientific_projection")
    if (
            crosspath.get("schema") !=
                "symmetry-category-crosspath-replay@v1" or
            crosspath.get("claim_grade") !=
                "FULL_CATEGORY_CROSSPATH_REPLAYED" or
            crosspath.get("unique_exact_joint_f_r_match_pair_ordinal") != 4 or
            crosspath.get("checks") != expected_checks or
            not isinstance(projection, dict) or
            crosspath.get("scientific_projection_sha256") !=
                _sha256(CI.canonical_bytes(projection)) or
            category_phase.get("f_raw_solution_count") != 2 or
            category_phase.get("f_equivalence_orbit_count") != 2 or
            category_phase.get("braided_raw_solution_count") != 4 or
            category_phase.get("joint_f_r_equivalence_orbit_count") != 4 or
            category_phase.get("global_f_completeness_certified") is not True or
            category_phase.get("global_braided_completeness_certified")
                is not True or
            category_replay.get("schema") != "braided-result-replay@v1" or
            category_replay.get("replayed") is not True or
            not isinstance(category_replay.get("checks"), dict) or
            not category_replay["checks"] or
            any(value is not True
                for value in category_replay["checks"].values())):
        raise CausalA1IndependentC7Rejected(
            "A1 level-one cross-path changed its full-category claim")
    rows = crosspath.get("category_presentations")
    if (
            not isinstance(rows, list) or len(rows) != 4 or
            [row.get("pair_ordinal") for row in rows
             if isinstance(row, dict)] != [1, 2, 3, 4]):
        raise CausalA1IndependentC7Rejected(
            "A1 level-one cross-path category candidate universe changed")
    matches = [
        row for row in rows
        if isinstance(row, dict) and
        row.get("exact_joint_f_r_identity_match") is True]
    if len(matches) != 1 or matches[0].get("pair_ordinal") != 4:
        raise CausalA1IndependentC7Rejected(
            "A1 level-one cross-path unique exact match changed")
    selected = matches[0].get("ordinary_spine_integration", {})
    symmetry = crosspath.get("symmetry_phase", {}).get(
        "ordinary_spine_integration", {})
    for source, label in ((selected, "category"), (symmetry, "symmetry")):
        _same_identity(
            source.get("f_spine_identity"), independent_f,
            "A1 level-one " + label + " cross-path F identity")
        _same_identity(
            source.get("r_spine_identity"), independent_r,
            "A1 level-one " + label + " cross-path R identity")
    return crosspath_reference, 4


def _runtime_paths(environment):
    environment = os.environ if environment is None else environment
    julia = str(environment.get("JULIA_BIN", "")).strip()
    if not julia:
        julia = shutil.which("julia") or ""
    project = str(environment.get("JULIA_VERIFY_PROJECT", "")).strip()
    if not project:
        project = os.path.join(_HERE, "jl")
    if not julia or not os.path.isdir(project):
        raise CausalA1IndependentC7Unavailable(
            "A1 independent C7 exact Julia runtime is unavailable")
    return julia, project


def _member_document(
        inputs, f_math, r_math, f_math_reference, r_math_reference,
        f_runtime_reference, r_runtime_reference, crosspath_reference,
        crosspath_pair):
    source = inputs["member"]
    source_body = source["body"]
    f_identity = f_math["body"]["independent_semantic_subject"]
    r_identity = r_math["body"]["independent_semantic_subject"]
    level = source_body["level"]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": MEMBER_AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "level": level,
        "rank": source_body["rank"],
        "source_c6_member": C6_ASSURANCE._member_reference(source),
        "based_ring_identity": source_body["based_ring_identity"],
        "fusion_subject": source_body["fusion_projection"],
        "braided_subject": source_body["physical_presentation"],
        "logical_f": source_body["logical_f"],
        "logical_r": source_body["logical_r"],
        "primary_fusion_c6_receipt": source_body["fusion_path"][
            "primary_receipt"],
        "independent_fusion_c6_receipt": source_body["fusion_path"][
            "independent_receipt"],
        "fusion_c6_assurance_receipt": source_body["fusion_path"][
            "assurance_receipt"],
        "primary_braided_c6_receipt": source_body["braided_path"][
            "primary_receipt"],
        "independent_braided_c6_receipt": source_body["braided_path"][
            "independent_receipt"],
        "braided_c6_assurance_receipt": source_body["braided_path"][
            "assurance_receipt"],
        "primary_f_sp2_identity": inputs["primary_f_identity"],
        "primary_r_sp2_identity": inputs["primary_r_identity"],
        "independent_f_math": f_math_reference,
        "independent_r_math": r_math_reference,
        "independent_f_runtime": f_runtime_reference,
        "independent_r_runtime": r_runtime_reference,
        "independent_f_sp2_identity": f_identity,
        "independent_r_sp2_identity": r_identity,
        "fusion_equivalence_ruleset": C7.F_EQUIVALENCE_RULESET,
        "braided_equivalence_ruleset": C7.R_EQUIVALENCE_RULESET,
        "level_1_category_crosspath": crosspath_reference,
        "level_1_crosspath_pair_ordinal": crosspath_pair,
        "level_1_crosspath_exact_intersection": level == 1,
        **{field: True for field in _MEMBER_TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    document = {
        "schema": MEMBER_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "member_id": _content_id(MEMBER_PREFIX, MEMBER_TAG, body),
        "body": body,
    }
    return validate_member(document)


def _generated_index(references):
    by_id = {}
    for reference in references:
        prior = by_id.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                "A1 independent C7 generated reference collision")
        by_id[reference["artifact_id"]] = _copy_exact(reference)
    return [by_id[key] for key in sorted(by_id)]


def _result_document(
        source_result_reference, source_inventory, implementation_reference,
        generated_index, members):
    rows = []
    for member in members:
        body = member["body"]
        identity = body["independent_r_sp2_identity"]
        rows.append({
            "level": body["level"],
            "rank": body["rank"],
            "based_ring_identity": body["based_ring_identity"],
            "category_identity": identity,
            "member": _member_reference(member),
        })
    rows.sort(key=lambda row: row["level"])
    pairs = []
    # A monoidal equivalence induces a bijection on isomorphism classes of
    # simple objects.  Hence unequal finite ranks are a complete obstruction
    # for each cross-member comparison below; no heuristic identity-string
    # inequality is being promoted to a theorem.
    for left_index, left in enumerate(rows):
        for right in rows[left_index + 1:]:
            pairs.append({
                "left_level": left["level"],
                "right_level": right["level"],
                "left_rank": left["rank"],
                "right_rank": right["rank"],
                "left_based_ring_identity": left["based_ring_identity"],
                "right_based_ring_identity": right["based_ring_identity"],
                "left_category_identity": left["category_identity"],
                "right_category_identity": right["category_identity"],
                "outcome": "PROVED_NON_EQUIVALENT",
                "obstruction": "simple_object_cardinality_mismatch",
                "all_simple_object_cardinalities_compared": True,
                "gauge_or_relabel_search_needed_for_cross_member_obstruction":
                    False,
            })
    classes = [
        {
            "class_ordinal": ordinal,
            "member_levels": [row["level"]],
            "category_identity": row["category_identity"],
        }
        for ordinal, row in enumerate(rows, 1)
    ]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "source_c6_assurance": source_result_reference,
        "source_c6_inventory": source_inventory,
        "source_c6_artifact_count": len(source_inventory),
        "source_c6_inventory_sha256": _sha256(source_inventory),
        "implementation": implementation_reference,
        "generated_artifact_index": generated_index,
        "generated_artifact_count": len(generated_index),
        "generated_artifact_index_sha256": _sha256(generated_index),
        "quantifier": _copy_exact(_QUANTIFIER),
        "levels": list(_LEVELS),
        "ranks": list(_RANKS),
        "members": rows,
        "member_count": len(rows),
        "pairwise_non_equivalence": pairs,
        "unordered_pair_count": len(pairs),
        "identity_classes": classes,
        "identity_class_count": len(classes),
        **{field: True for field in _RESULT_TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    return validate_result(document)


def _validate_execution_closure(result, artifacts, source_ids):
    exact = validate_result(result)
    body = exact["body"]
    source_ids = tuple(sorted(source_ids))
    source_rows = body["source_c6_inventory"]
    if [row["artifact_id"] for row in source_rows] != list(source_ids):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 source inventory identity set changed")
    for row in source_rows:
        try:
            raw = artifacts[row["artifact_id"]]
        except KeyError as exc:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 source artifact is absent") from exc
        if len(raw) != row["byte_count"] or _sha256(raw) != row["sha256"]:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 source artifact bytes changed")
    source_result = C6_ASSURANCE.validate_result(_load_reference(
        artifacts, body["source_c6_assurance"], C6_ASSURANCE.SCHEMA,
        "A1 independent C7 source C6 result"))
    implementation = validate_implementation(_load_reference(
        artifacts, body["implementation"], IMPLEMENTATION_SCHEMA,
        "A1 independent C7 implementation"))
    current_implementation, _current_sources = _implementation_snapshot()
    if implementation != current_implementation:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 implementation differs from executing bytes")
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 component bytes are absent") from exc
        _reference_matches_raw(reference, raw, "A1 independent C7 component")
        if _component_reference(component["logical_name"], raw) != reference:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 component logical-name binding changed")
    required_generated_references = [
        body["implementation"],
        *(row["artifact"] for row in implementation["body"]["components"]),
    ]
    source_by_level = {
        row["level"]: row for row in source_result["body"]["members"]}
    if set(source_by_level) != set(_LEVELS):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 source C6 member universe changed")
    crosspath_reference = _crosspath_reference(artifacts, source_result)
    crosspath = _load_reference(
        artifacts, crosspath_reference,
        "symmetry-category-crosspath-replay@v1",
        "A1 independent C7 cross-path", canonical=False)
    for result_row in body["members"]:
        level = result_row["level"]
        member = validate_member(_load_reference(
            artifacts, result_row["member"], MEMBER_SCHEMA,
            "A1 independent C7 member"))
        mbody = member["body"]
        if (
                result_row["rank"] != mbody["rank"] or
                result_row["based_ring_identity"] !=
                    mbody["based_ring_identity"] or
                result_row["category_identity"] !=
                    mbody["independent_r_sp2_identity"] or
                mbody["source_c6_member"] !=
                    source_by_level[level]["assurance_member"]):
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 result/member/source join changed")
        required_generated_references.extend((
            result_row["member"],
            mbody["independent_f_math"],
            mbody["independent_r_math"],
            mbody["independent_f_runtime"],
            mbody["independent_r_runtime"],
        ))
        inputs = _source_member_inputs(artifacts, source_by_level[level])
        f_math = _load_reference(
            artifacts, mbody["independent_f_math"], C7.MATH_SCHEMA,
            "A1 independent C7 F math")
        r_math = _load_reference(
            artifacts, mbody["independent_r_math"], C7.MATH_SCHEMA,
            "A1 independent C7 R math")
        _validate_math(
            f_math, inputs["logical_f"], inputs["primary_f_identity"],
            level="F")
        _validate_math(
            r_math, inputs["logical_r"], inputs["primary_r_identity"],
            level="R")
        for math, reference in (
                (f_math, mbody["independent_f_runtime"]),
                (r_math, mbody["independent_r_runtime"])):
            runtime = _load_reference(
                artifacts, reference, C7_RUNTIME.SCHEMA,
                "A1 independent C7 runtime")
            if runtime != math["body"]["exact_runtime_attestation"]:
                raise CausalA1IndependentC7Rejected(
                    "A1 independent C7 math/runtime binding changed")
            try:
                C7_RUNTIME.validate_recorded(runtime, repo=_REPO)
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalA1IndependentC7Rejected(
                    "A1 independent C7 runtime is not reproducible") from exc
        _same_identity(
            f_math["body"]["independent_semantic_subject"],
            mbody["independent_f_sp2_identity"],
            "A1 independent C7 member F math")
        _same_identity(
            r_math["body"]["independent_semantic_subject"],
            mbody["independent_r_sp2_identity"],
            "A1 independent C7 member R math")
        if level == 1:
            member_crosspath_reference, member_crosspath_pair = (
                _validate_crosspath_intersection(
                crosspath, crosspath_reference,
                mbody["independent_f_sp2_identity"],
                mbody["independent_r_sp2_identity"]))
        else:
            member_crosspath_reference, member_crosspath_pair = None, None
        _validate_member_source_bindings(
            mbody, inputs, member_crosspath_reference,
            member_crosspath_pair)
    if body["generated_artifact_index"] != _generated_index(
            required_generated_references):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 generated artifact role closure changed")
    generated_ids = {
        reference["artifact_id"]
        for reference in body["generated_artifact_index"]}
    for reference in body["generated_artifact_index"]:
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 generated artifact is absent") from exc
        _reference_matches_raw(
            reference, raw, "A1 independent C7 generated artifact")
    root_reference = result_reference(exact)
    _reference_matches_raw(
        root_reference, artifacts.get(root_reference["artifact_id"]),
        "A1 independent C7 result")
    expected_ids = set(source_ids) | generated_ids | {
        root_reference["artifact_id"]}
    if set(artifacts) != expected_ids:
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 artifact inventory is partial or expanded")
    return exact


class CausalA1IndependentC7Execution:
    """Immutable process-local C7 candidate and its exact source closure."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_source_ids", "_sealed")

    def __init__(
            self, result, artifacts, source_ids, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 execution lacks its exact factory")
        exact = _validate_execution_closure(result, artifacts, source_ids)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_source_ids", tuple(sorted(source_ids)))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("A1 independent C7 executions are immutable")

    def __reduce__(self):
        raise TypeError("A1 independent C7 executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("A1 independent C7 executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    @property
    def source_c6_artifact_ids(self):
        return self._source_ids

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalA1IndependentC7Rejected(
                "artifact is outside this A1 independent C7 execution") from exc


def validate_execution(execution):
    if not isinstance(execution, CausalA1IndependentC7Execution):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 requires its process-local capability")
    artifacts = {
        artifact_id: execution.artifact_bytes(artifact_id)
        for artifact_id in execution.artifact_ids}
    return _validate_execution_closure(
        execution.result, artifacts, execution.source_c6_artifact_ids)


def execute_independent_c7(c6_execution, *, environment=None):
    """Replay C7 independently for all four exact C6-assured A1 members."""
    if not isinstance(
            c6_execution, C6_ASSURANCE.CausalA1C6AssuranceExecution):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 requires the process-local C6 assurance")
    source_result = C6_ASSURANCE.validate_result(c6_execution.result)
    source_reference = C6_ASSURANCE.result_reference(source_result)
    source_ids = tuple(c6_execution.artifact_ids)
    source_store = {
        artifact_id: c6_execution.artifact_bytes(artifact_id)
        for artifact_id in source_ids}
    _reference_matches_raw(
        source_reference, source_store[source_reference["artifact_id"]],
        "A1 independent C7 source C6 result")
    source_inventory = _source_inventory(c6_execution)
    implementation, component_sources = _implementation_snapshot()
    implementation_raw = CI.canonical_bytes(implementation)
    implementation_ref = implementation_reference(implementation)
    artifacts = dict(source_store)
    _put_artifact(artifacts, implementation_ref, implementation_raw)
    generated_references = [implementation_ref]
    for row in implementation["body"]["components"]:
        reference = row["artifact"]
        _put_artifact(
            artifacts, reference, component_sources[row["logical_name"]])
        generated_references.append(reference)

    julia, project = _runtime_paths(environment)
    crosspath_ref = _crosspath_reference(source_store, source_result)
    crosspath = _load_reference(
        source_store, crosspath_ref,
        "symmetry-category-crosspath-replay@v1",
        "A1 independent C7 cross-path", canonical=False)
    members = []
    source_rows = source_result["body"]["members"]
    if [row["level"] for row in source_rows] != list(_LEVELS):
        raise CausalA1IndependentC7Rejected(
            "A1 independent C7 source does not contain levels 1--4")
    for source_row in source_rows:
        inputs = _source_member_inputs(source_store, source_row)
        try:
            f_math = C7.replay_category_identity(
                inputs["logical_f"], inputs["primary_f_identity"], level="F",
                julia_bin=julia, julia_project=project)
            r_math = C7.replay_category_identity(
                inputs["logical_r"], inputs["primary_r_identity"], level="R",
                julia_bin=julia, julia_project=project)
        except C7.IndependentC7Unavailable as exc:
            raise CausalA1IndependentC7Unavailable(
                "A1 independent C7 exact evaluator did not complete") from exc
        except (C7.IndependentC7Rejected, C7.IndependentC7Disagreement) as exc:
            raise CausalA1IndependentC7Rejected(
                "A1 independent C7 mathematical replay disagreed") from exc
        _validate_math(
            f_math, inputs["logical_f"], inputs["primary_f_identity"],
            level="F")
        _validate_math(
            r_math, inputs["logical_r"], inputs["primary_r_identity"],
            level="R")
        _same_identity(
            f_math["body"]["independent_semantic_subject"],
            r_math["body"]["independent_fusion_parent"],
            "A1 independent C7 same-member F parent reuse")
        level = source_row["level"]
        f_math_ref = _math_reference(f_math, level, "F")
        r_math_ref = _math_reference(r_math, level, "R")
        f_runtime = f_math["body"]["exact_runtime_attestation"]
        r_runtime = r_math["body"]["exact_runtime_attestation"]
        f_runtime_ref = _runtime_reference(f_runtime)
        r_runtime_ref = _runtime_reference(r_runtime)
        for reference, document in (
                (f_math_ref, f_math), (r_math_ref, r_math),
                (f_runtime_ref, f_runtime), (r_runtime_ref, r_runtime)):
            _put_artifact(artifacts, reference, CI.canonical_bytes(document))
            generated_references.append(reference)
        if level == 1:
            member_crosspath, pair = _validate_crosspath_intersection(
                crosspath, crosspath_ref,
                f_math["body"]["independent_semantic_subject"],
                r_math["body"]["independent_semantic_subject"])
        else:
            member_crosspath, pair = None, None
        member = _member_document(
            inputs, f_math, r_math, f_math_ref, r_math_ref,
            f_runtime_ref, r_runtime_ref, member_crosspath, pair)
        member_ref = _member_reference(member)
        _put_artifact(artifacts, member_ref, CI.canonical_bytes(member))
        generated_references.append(member_ref)
        members.append(member)

    generated_index = _generated_index(generated_references)
    result = _result_document(
        source_reference, source_inventory, implementation_ref,
        generated_index, members)
    root_reference = result_reference(result)
    _put_artifact(artifacts, root_reference, CI.canonical_bytes(result))
    return CausalA1IndependentC7Execution(
        result, artifacts, source_ids, _factory_token=_EXECUTION_FACTORY_TOKEN)
