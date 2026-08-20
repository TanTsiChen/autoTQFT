"""Primary stages 1--2 qualification for causal A1 levels 1--4.

This module consumes the *process-local* result of the fresh A1 construction-
presentation membership replay.  For each manifest member independently it:

* transports the complete exact ``spec@v3`` N/F/R coordinates through the
  registered physical-blob and logical-presentation contracts without loss;
* projects the exact N/F parent and obtains a fresh primary fusion-validity
  receipt;
* checks the complete R child in a fresh process while consuming that exact
  positive F receipt, so pentagon is not recomputed by the child; and
* consumes those exact positive local-validity receipts and computes the
  ordinary primary SP2 F and joint-F/R identities without replaying pentagon
  or hexagon.

The four A1 levels have four different based rings (and ranks).  They are
therefore four independent subjects in this batch.  This layer does not
invent a shared-F family, a cross-member quotient, or a cross-member
equivalence assertion.  Primary SP2 evidence is not independent C7 evidence;
the local validity receipts share the ordinary ``Verify.jl`` implementation
and are not independent C6 evidence.  Consequently no category-identity,
equivalence, admission, release, current-view, writer, product, census, or
scientific authority is granted here.

Scientific conventions are inherited from the registered N/F/R artifact
contracts and the ordinary scalar SP2 implementation.  In particular see the
references recorded in ``atlas_f_primary_artifact.py``,
``atlas_r_primary_artifact.py``, ``GaugeClasses.jl``, and ``Spine.jl``.
The A1 construction convention is scientific-ref:
Bonderson_SU2k_q6j_FR@caltech_thesis_2007, Section 5.4.  The gauge-orbit
identity convention follows the references registered below.

scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
"""

import hashlib
import os
import tempfile

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import db_schema as DBS
import exact_runtime_attestation as RUNTIME
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_construction_membership as SOURCE
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_causal_symmetry_primary_subject_bound_local_validity \
    as LOCAL
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import symmetry_a1_s1 as A1


SCHEMA = "scientific-causal-a1-primary-qualification-result@v1-candidate"
QUALIFICATION_SCHEMA = (
    "scientific-causal-a1-primary-member-qualification@v1-candidate")
TRANSPORT_SCHEMA = (
    "scientific-causal-a1-logical-nfr-transport@v1-candidate")
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-a1-primary-qualification-implementation@v1-candidate")
PRIMARY_SP2_SCHEMA = (
    "symmetry-a1-primary-sp2-receipt-bound-identity@v2-candidate")
PRIMARY_SP2_DEPENDENCY_SCHEMA = (
    "symmetry-a1-primary-sp2-local-validity-dependency@v1-candidate")

AUTHORITY = (
    "primary_a1_typed_transport_local_validity_and_sp2_evidence_"
    "no_independent_assurance_no_category_authority")
QUALIFICATION_AUTHORITY = (
    "one_a1_member_primary_transport_local_validity_and_sp2_evidence_"
    "no_independent_assurance_no_admission")
TRANSPORT_AUTHORITY = (
    "lossless_exact_n_f_r_representation_transport_no_validity_no_identity_"
    "authority")
IMPLEMENTATION_AUTHORITY = (
    "selected_current_typed_transport_and_primary_scalar_sp2_components_"
    "no_independent_assurance_no_release")

RESULT_PREFIX = "causal-a1-primary-qualification-result-sha256-"
QUALIFICATION_PREFIX = "causal-a1-primary-member-qualification-sha256-"
TRANSPORT_PREFIX = "causal-a1-logical-nfr-transport-sha256-"
IMPLEMENTATION_PREFIX = "causal-a1-primary-qualification-implementation-sha256-"
COMPONENT_PREFIX = "causal-a1-primary-qualification-component-sha256-"
NF_PREFIX = "causal-a1-exact-nf-projection-sha256-"
N_BLOB_PREFIX = "causal-a1-n-coordinate-blob-sha256-"
F_BLOB_PREFIX = "causal-a1-f-coordinate-blob-sha256-"
R_BLOB_PREFIX = "causal-a1-r-coordinate-blob-sha256-"
SP2_PREFIX = "causal-a1-primary-sp2-integration-sha256-"

RESULT_TAG = "autotqft-causal-a1-primary-qualification-result@v1"
QUALIFICATION_TAG = "autotqft-causal-a1-primary-member-qualification@v1"
TRANSPORT_TAG = "autotqft-causal-a1-logical-nfr-transport@v1"
IMPLEMENTATION_TAG = "autotqft-causal-a1-primary-qualification-implementation@v1"
COMPONENT_TAG = "autotqft-causal-a1-primary-qualification-component@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_LEVELS = (1, 2, 3, 4)

_FUSION_PREDICATE_PLAN = LOCAL._F_PLAN
_BRAIDED_PREDICATE_PLAN = LOCAL._R_PLAN

# This is the selected transport and primary-SP2 execution slice.  The object
# and child validity executors bind their own selected implementations and
# runtimes in their receipts; they are retained verbatim in the outer closure.
_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_symmetry_a1_primary_qualification.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/symmetry_a1_s1.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/kb_identity_v2.py",
    "prototype/spine_origin.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/jl/symmetry_a1_s1_spine_identity.jl",
    "prototype/jl/symmetry_a1_primary_sp2_bound.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/Spine.jl",
    "prototype/jl/src/Solve.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/MSolveEngine.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/GaugeClasses.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/IdentityDomainRegistry.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
    "requirements.txt",
)

_MEMBER_TRUE_FIELDS = (
    "source_construction_membership_execution_bound",
    "source_package_exactly_bound",
    "member_treated_as_its_own_based_ring_subject",
    "typed_logical_n_f_r_transport_established",
    "complete_logical_coordinate_universes_checked",
    "fresh_primary_fusion_validity_established",
    "fresh_parent_dependent_braided_validity_established",
    "primary_sp2_identity_established",
    "primary_sp2_envelopes_exactly_python_reminted",
    "selected_qualification_component_bytes_bound",
    "pinned_exact_runtime_attested",
    "external_source_inputs_removed",
)

_RESULT_TRUE_FIELDS = (
    "source_construction_membership_execution_bound",
    "source_package_exactly_bound",
    "one_distinct_subject_per_level",
    "distinct_based_rings_and_ranks_established",
    "typed_logical_n_f_r_transport_established",
    "complete_logical_coordinate_universes_checked",
    "fresh_primary_fusion_validity_established",
    "fresh_parent_dependent_braided_validity_established",
    "primary_sp2_identity_established",
    "primary_sp2_envelopes_exactly_python_reminted",
    "selected_qualification_component_bytes_bound",
    "pinned_exact_runtime_attested",
    "external_source_inputs_removed",
    "one_qualification_per_manifest_member",
)

# Stable test/audit name for the result-level positive assertions.  Member
# documents intentionally carry only per-member propositions.
_TRUE_FIELDS = _RESULT_TRUE_FIELDS

_FALSE_FIELDS = (
    "shared_fusion_family_context_assumed",
    "shared_fusion_family_quotient_computed",
    "cross_member_equivalence_inferred",
    "cross_member_category_identity_inferred",
    "independent_c6_assurance_established",
    "independent_c7_assurance_established",
    "equivalence_authority",
    "category_identity_authority",
    "construction_to_category_identity_membership_established",
    "admission_authority",
    "release_qualification_established",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "category_rank_census_authority",
    "unbounded_family_census_authority",
    "scientific_authority",
)

SUCCESSOR_REQUIREMENTS = (
    {
        "ordinal": 1,
        "stage": "independent_c6_local_validity",
        "required_scope": "implementation_distinct_from_primary_verify_jl",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 2,
        "stage": "independent_c7_sp2_identity",
        "required_scope": "complete_aut_n_and_scalar_gauge_orbit_replay",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 3,
        "stage": "admission_and_construction_to_category_membership",
        "required_scope": "exact_presentation_identity_and_all_origins",
        "status": "REQUIRED_CURRENT_BYTE",
    },
    {
        "ordinal": 4,
        "stage": "release_basis_qualification_and_durable_package",
        "required_scope": "independent_c6_c7_join_without_old_verdict_reuse",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 5,
        "stage": "common_current_view_writer",
        "required_scope": "qualified_symmetry_package_only",
        "status": "REQUIRED_RELEASE_DECISION",
    },
)

_TRANSPORT_CHECKS = {
    "source_spec_v3_complete_scalar_n_f_r": True,
    "fusion_projection_changes_only_r_to_empty": True,
    "sparse_n_omission_means_exact_zero": True,
    "n_blob_decoded_to_complete_dense_logical_tensor": True,
    "f_blob_decoded_to_complete_parent_bound_logical_coordinates": True,
    "r_blob_decoded_to_complete_f_parent_bound_logical_coordinates": True,
    "spec_to_f_blob_to_logical_transport_exact": True,
    "spec_to_r_blob_to_logical_transport_exact": True,
    "all_logical_parent_identities_exact": True,
    "missing_coordinate_accepted": False,
    "category_identity_inferred": False,
}

_TRANSPORT_FIELDS = {
    "activation", "authority", "source_package",
    "source_construction_membership", "level", "rank",
    "physical_presentation", "fusion_projection", "based_ring_identity",
    "n_coordinate_blob", "f_coordinate_blob", "r_coordinate_blob",
    "logical_n", "logical_f", "logical_r", "coordinate_counts", "checks",
}

_QUALIFICATION_FIELDS = {
    "activation", "authority", "source_package",
    "source_construction_membership", "source_lane", "level", "rank",
    "based_ring_identity", "physical_presentation", "fusion_projection",
    "logical_transport", "logical_n", "logical_f", "logical_r",
    "primary_fusion_validity_receipt",
    "primary_braided_validity_receipt", "primary_sp2_integration",
    "primary_f_sp2_identity", "primary_r_sp2_identity",
    "primary_qualification_implementation", "primary_qualification_runtime",
    "coordinate_counts", *_MEMBER_TRUE_FIELDS, *_FALSE_FIELDS,
}

_MEMBER_ROW_FIELDS = {
    "level", "rank", "based_ring_identity", "physical_presentation",
    "source_construction_membership", "logical_transport",
    "primary_fusion_validity_receipt", "primary_braided_validity_receipt",
    "primary_f_sp2_identity", "primary_r_sp2_identity", "qualification",
}

_RESULT_FIELDS = {
    "activation", "authority", "source_package",
    "source_construction_membership_result", "source_lane",
    "construction_ruleset", "data_profile", "members", "levels", "ranks",
    "member_count", "successor_requirements",
    "primary_qualification_implementation",
    "primary_qualification_runtime", *_RESULT_TRUE_FIELDS, *_FALSE_FIELDS,
}


class CausalA1PrimaryQualificationRejected(ValueError):
    """The exact A1 primary qualification failed closed."""


class CausalA1PrimaryQualificationUnavailable(RuntimeError):
    """A pinned exact runtime required by primary qualification was absent."""


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            label + " is not an exact artifact reference") from exc
    allowed = {schema} if isinstance(schema, str) else set(schema)
    if reference["artifact_schema"] not in allowed:
        raise CausalA1PrimaryQualificationRejected(
            label + " changed artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, reference.get("artifact_schema"), label)
    if not isinstance(raw, bytes):
        raise CausalA1PrimaryQualificationRejected(
            label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalA1PrimaryQualificationRejected(
            label + " bytes differ from their exact reference")
    return raw


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            label + " is not one exact identity") from exc
    if not same:
        raise CausalA1PrimaryQualificationRejected(
            label + " changed exact identity")
    return left


def _component_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _component_reference(relative, raw):
    schema, media_type = _component_profile(relative)
    artifact_id = COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        COMPONENT_TAG, relative, _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot():
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        path = os.path.join(_REPO, *relative.split("/"))
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalA1PrimaryQualificationRejected(
                "primary qualification component is unavailable: " +
                relative) from exc
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "typed-nfr-transport-plus-per-member-primary-scalar-sp2@v1",
        "components": rows,
        "registered_typed_nfr_transport_used": True,
        "complete_coordinate_universes_redecoded": True,
        "one_distinct_based_ring_context_per_member": True,
        "shared_fusion_family_context_assumed": False,
        "cross_member_quotient_computed": False,
        "cross_member_equivalence_computed": False,
        "ordinary_verify_jl_used": True,
        "ordinary_sp2_orbit_implementation_used": True,
        "python_identity_registry_remint_used": True,
        "independent_c6_claimed": False,
        "independent_c7_claimed": False,
        "selected_component_bytes_bound": True,
        "complete_transitive_execution_closure_claimed": False,
        "category_identity_authority": False,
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
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA, raw)
    return document, raw, reference, sources


def _validate_implementation(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification implementation is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            exact["schema"] != IMPLEMENTATION_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification implementation envelope changed")
    body = exact["body"]
    expected_keys = {
        "authority", "implementation_profile", "components",
        "registered_typed_nfr_transport_used",
        "complete_coordinate_universes_redecoded",
        "one_distinct_based_ring_context_per_member",
        "shared_fusion_family_context_assumed",
        "cross_member_quotient_computed", "cross_member_equivalence_computed",
        "ordinary_verify_jl_used", "ordinary_sp2_orbit_implementation_used",
        "python_identity_registry_remint_used", "independent_c6_claimed",
        "independent_c7_claimed", "selected_component_bytes_bound",
        "complete_transitive_execution_closure_claimed",
        "category_identity_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority",
    }
    components = body.get("components")
    if (
            set(body) != expected_keys or
            body["authority"] != IMPLEMENTATION_AUTHORITY or
            body["implementation_profile"] !=
                "typed-nfr-transport-plus-per-member-primary-scalar-sp2@v1" or
            not isinstance(components, list) or
            [row.get("logical_name") for row in components
             if isinstance(row, dict)] != sorted(_COMPONENT_FILES) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"}
                for row in components) or
            any(body[field] is not True for field in (
                "registered_typed_nfr_transport_used",
                "complete_coordinate_universes_redecoded",
                "one_distinct_based_ring_context_per_member",
                "ordinary_verify_jl_used",
                "ordinary_sp2_orbit_implementation_used",
                "python_identity_registry_remint_used",
                "selected_component_bytes_bound")) or
            any(body[field] is not False for field in (
                "shared_fusion_family_context_assumed",
                "cross_member_quotient_computed",
                "cross_member_equivalence_computed",
                "independent_c6_claimed", "independent_c7_claimed",
                "complete_transitive_execution_closure_claimed",
                "category_identity_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"))):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification implementation changed scientific scope")
    for row in components:
        _validate_reference(
            row["artifact"], {
                "python-source@v1", "julia-source@v1",
                "json-document-source@v1", "json-schema-source@v1",
                "implementation-source@v1"},
            "primary qualification implementation component")
    if exact["implementation_id"] != _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification implementation address changed")
    return exact


def _runtime_environment(environment):
    clean = A1._source_blind_environment(
        os.environ if environment is None else environment)
    try:
        julia, project = A1._julia_runtime()
    except ValueError as exc:
        raise CausalA1PrimaryQualificationUnavailable(
            "the exact A1 Julia runtime is unavailable") from exc
    clean["JULIA_BIN"] = julia
    clean["JULIA_VERIFY_PROJECT"] = project
    return A1._source_blind_environment(clean)


def _ordinary_spine_integration_bound(
        spec, implementation_sources, local_validity_dependency, *,
        environment=None):
    """Compute SP2 identities from a bound subject and positive F/R evidence."""
    try:
        DBS.validate_spec_v3(spec)
        julia, project = A1._julia_runtime()
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary SP2 subject or exact Julia runtime is invalid") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise CausalA1PrimaryQualificationRejected(
            "primary SP2 requires one complete scalar presentation")
    script_relative = "prototype/jl/symmetry_a1_primary_sp2_bound.jl"
    if script_relative not in implementation_sources:
        raise CausalA1PrimaryQualificationRejected(
            "primary SP2 snapshot omitted its bound driver")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-a1-primary-sp2-") as temporary:
        spec_path = os.path.join(temporary, "subject.spec.json")
        dependency_path = os.path.join(
            temporary, "local-validity-dependency.json")
        with open(spec_path, "xb") as handle:
            handle.write(CI.canonical_bytes(spec))
        with open(dependency_path, "xb") as handle:
            handle.write(CI.canonical_bytes(local_validity_dependency))
        snapshot_root = os.path.join(temporary, "jl")
        for relative, raw in implementation_sources.items():
            if relative.startswith("prototype/jl/"):
                suffix = relative.removeprefix("prototype/jl/")
                target = os.path.join(snapshot_root, *suffix.split("/"))
            elif relative.startswith("prototype/"):
                suffix = relative.removeprefix("prototype/")
                target = os.path.join(temporary, *suffix.split("/"))
            else:
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(raw)
        result = A1._run_json(
            [
                julia, "--startup-file=no", "--history-file=no",
                "--project=" + project,
                os.path.join(
                    snapshot_root, "symmetry_a1_primary_sp2_bound.jl"),
                spec_path, dependency_path,
            ],
            environment=environment)
    return result


def _dual_labels(spec):
    coefficients = {tuple(row[:3]): row[3] for row in spec["N"]}
    duals = []
    for left in spec["labels"]:
        candidates = [
            right for right in spec["labels"]
            if coefficients.get((left, right, spec["unit"]), 0) == 1]
        if len(candidates) != 1:
            raise CausalA1PrimaryQualificationRejected(
                "logical N transport lacks one unique simple dual")
        duals.append(candidates[0])
    return duals


def _n_blob(spec):
    positions = {label: index for index, label in enumerate(spec["labels"])}
    rows = [
        {"a": a, "b": b, "c": c, "n": value}
        for a, b, c, value in spec["N"] if value > 0]
    rows.sort(key=lambda row: (
        positions[row["a"]], positions[row["b"]], positions[row["c"]]))
    return {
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


def _blob_reference(prefix, schema, document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), schema, raw), raw


def _identity_reference(identity, schema):
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw), raw


def _exact_nf_projection(spec):
    projection = _copy_exact(spec)
    projection["R"] = {}
    try:
        DBS.validate_spec_v3(projection)
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "exact NF projection is not spec@v3") from exc
    for field in spec:
        if field == "R":
            continue
        if CI.canonical_bytes(projection[field]) != CI.canonical_bytes(
                spec[field]):
            raise CausalA1PrimaryQualificationRejected(
                "NF projection changed a field other than R")
    if projection["R"] != {}:
        raise CausalA1PrimaryQualificationRejected(
            "NF projection retained R coordinates")
    return projection


def _logical_coordinates(spec):
    try:
        DBS.validate_spec_v3(spec)
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "logical transport source is not exact spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != [] or not spec["F"] or not spec["R"]):
        raise CausalA1PrimaryQualificationRejected(
            "A1 logical transport requires complete scalar N/F/R")
    n_blob = _n_blob(spec)
    try:
        logical_n = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(n_blob))["logical_presentation"]
        f_blob = F_ARTIFACT.blob_document_from_spec_v3(spec, logical_n)
        logical_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(f_blob))["logical_presentation"]
        r_blob = R_ARTIFACT.blob_document_from_spec_v3(spec, logical_f)
        logical_r = R_ARTIFACT.decode_r_blob(
            CI.canonical_bytes(r_blob))["logical_presentation"]
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        R_ARTIFACT.validate_logical_presentation_identity(logical_r)
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "complete typed logical N/F/R transport failed") from exc
    _same_identity(
        logical_f["payload"]["n_logical_presentation"], logical_n,
        "logical F-to-N parent")
    _same_identity(
        logical_r["payload"]["f_logical_presentation"], logical_f,
        "logical R-to-F parent")
    return {
        "n_blob": n_blob,
        "f_blob": f_blob,
        "r_blob": r_blob,
        "logical_n": logical_n,
        "logical_f": logical_f,
        "logical_r": logical_r,
    }


def _coordinate_counts(spec, logical):
    return {
        "physical_n_nonzero_rows": len(spec["N"]),
        "physical_f_nonunit_coordinates": len(spec["F"]),
        "physical_r_nonunit_coordinates": len(spec["R"]),
        "logical_n_dense_coordinates": len(
            logical["logical_n"]["payload"]["coefficients"]),
        "logical_f_all_admissible_coordinates": len(
            logical["logical_f"]["payload"]["coordinates"]),
        "logical_r_all_admissible_coordinates": len(
            logical["logical_r"]["payload"]["coordinates"]),
    }


def _transport_document(
        *, source_package, source_membership, level, spec_reference, spec,
        fusion_reference, based_ring_reference, blob_references,
        logical_references, coordinate_counts):
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": TRANSPORT_AUTHORITY,
        "source_package": _copy_exact(source_package),
        "source_construction_membership": _copy_exact(source_membership),
        "level": level,
        "rank": len(spec["labels"]),
        "physical_presentation": _copy_exact(spec_reference),
        "fusion_projection": _copy_exact(fusion_reference),
        "based_ring_identity": _copy_exact(based_ring_reference),
        "n_coordinate_blob": _copy_exact(blob_references["N"]),
        "f_coordinate_blob": _copy_exact(blob_references["F"]),
        "r_coordinate_blob": _copy_exact(blob_references["R"]),
        "logical_n": _copy_exact(logical_references["N"]),
        "logical_f": _copy_exact(logical_references["F"]),
        "logical_r": _copy_exact(logical_references["R"]),
        "coordinate_counts": _copy_exact(coordinate_counts),
        "checks": _copy_exact(_TRANSPORT_CHECKS),
    }
    document = {
        "schema": TRANSPORT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "transport_id": _content_id(TRANSPORT_PREFIX, TRANSPORT_TAG, body),
        "body": body,
    }
    validate_transport(document)
    return document


def validate_transport(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            "logical transport is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "transport_id", "body"} or
            exact["schema"] != TRANSPORT_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _TRANSPORT_FIELDS):
        raise CausalA1PrimaryQualificationRejected(
            "logical transport envelope changed")
    body = exact["body"]
    counts = body["coordinate_counts"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != TRANSPORT_AUTHORITY or
            body["level"] not in _LEVELS or
            body["rank"] != body["level"] + 1 or
            body["checks"] != _TRANSPORT_CHECKS or
            not isinstance(counts, dict) or set(counts) != {
                "physical_n_nonzero_rows",
                "physical_f_nonunit_coordinates",
                "physical_r_nonunit_coordinates",
                "logical_n_dense_coordinates",
                "logical_f_all_admissible_coordinates",
                "logical_r_all_admissible_coordinates"} or
            any(not isinstance(value, int) or isinstance(value, bool) or
                value <= 0 for value in counts.values())):
        raise CausalA1PrimaryQualificationRejected(
            "logical transport changed its fixed scope or counts")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("source_construction_membership", SOURCE.MEMBERSHIP_SCHEMA),
            ("physical_presentation", ADAPTER.BRAIDED_PRESENTATION_PROFILE),
            ("fusion_projection", ADAPTER.FUSION_PRESENTATION_PROFILE),
            ("based_ring_identity", "canonical-identity@v1"),
            ("n_coordinate_blob", N_ARTIFACT.BLOB_SCHEMA),
            ("f_coordinate_blob", F_ARTIFACT.BLOB_SCHEMA),
            ("r_coordinate_blob", R_ARTIFACT.BLOB_SCHEMA),
            ("logical_n", N_ARTIFACT.LOGICAL_SCHEMA),
            ("logical_f", F_ARTIFACT.LOGICAL_SCHEMA),
            ("logical_r", R_ARTIFACT.LOGICAL_SCHEMA)):
        _validate_reference(body[field], schema, "logical transport " + field)
    if exact["transport_id"] != _content_id(
            TRANSPORT_PREFIX, TRANSPORT_TAG, body):
        raise CausalA1PrimaryQualificationRejected(
            "logical transport address changed")
    return exact


def transport_reference(document):
    exact = validate_transport(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["transport_id"], TRANSPORT_SCHEMA, raw)


def _validate_positive_receipt(receipt, subject, *, braided, parent_id=None):
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary local-validity receipt is invalid") from exc
    body = receipt["body"]
    expected = ({
        "verifier_role": "dependent_exact",
        "proposition_profile": "braided-fusion-category-validity@v1",
        "verification_route_profile": LOCAL.R_VERIFICATION_ROUTE_PROFILE,
        "fresh_process": True,
        "parent_receipt_ids": [parent_id],
    } if braided else {
        "verifier_role": "primary_exact",
        "proposition_profile": "fusion-category-validity@v1",
        "verification_route_profile": LOCAL.F_VERIFICATION_ROUTE_PROFILE,
        "fresh_process": False,
        "parent_receipt_ids": [],
    })
    expected_plan = [
        _copy_exact(row) for row in (
            _BRAIDED_PREDICATE_PLAN if braided else
            _FUSION_PREDICATE_PLAN)]
    if (
            body["subject"] != subject or
            body["verification_scope"] != "one_closed_presentation" or
            body["outcome"] != "PROVED" or
            any(body[field] != value for field, value in expected.items()) or
            body["predicate_plan"] != expected_plan or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CausalA1PrimaryQualificationRejected(
            "primary local-validity receipt changed scope or parent")
    return receipt


def _sp2_local_validity_dependency(
        *, physical_subject, fusion_subject, fusion_receipt,
        braided_receipt, fusion_kernel, braided_kernel,
        fusion_outcome, braided_outcome):
    """Bind identity computation to the exact already-proved local evidence."""
    for reference, schema, label in (
            (physical_subject, ADAPTER.BRAIDED_PRESENTATION_PROFILE,
             "SP2 physical subject"),
            (fusion_subject, ADAPTER.FUSION_PRESENTATION_PROFILE,
             "SP2 fusion subject"),
            (fusion_receipt, CONTRACT.RECEIPT_SCHEMA,
             "SP2 fusion receipt"),
            (braided_receipt, CONTRACT.RECEIPT_SCHEMA,
             "SP2 braided receipt"),
            (fusion_kernel, LOCAL.F_KERNEL_SCHEMA,
             "SP2 fusion kernel"),
            (braided_kernel, LOCAL.R_KERNEL_SCHEMA,
             "SP2 braided kernel")):
        _validate_reference(reference, schema, label)
    if fusion_outcome != "PROVED" or braided_outcome != "PROVED":
        raise CausalA1PrimaryQualificationRejected(
            "SP2 identity computation requires positive F/R local evidence")
    return {
        "schema": PRIMARY_SP2_DEPENDENCY_SCHEMA,
        "physical_subject": _copy_exact(physical_subject),
        "fusion_subject": _copy_exact(fusion_subject),
        "fusion_validity_receipt": _copy_exact(fusion_receipt),
        "braided_validity_receipt": _copy_exact(braided_receipt),
        "fusion_typed_kernel": _copy_exact(fusion_kernel),
        "braided_typed_kernel": _copy_exact(braided_kernel),
        "fusion_validity_outcome": fusion_outcome,
        "braided_validity_outcome": braided_outcome,
    }


def _validate_primary_sp2(
        spine, spec, based_ring, local_validity_dependency):
    required = {
        "schema", "local_validity_dependency",
        "identity_computation_only", "fusion_validity_recomputed",
        "braided_validity_recomputed", "pentagon_replayed",
        "hexagon_replayed",
        "fusion_equivalence_ruleset", "braided_equivalence_ruleset",
        "subject_binding",
        "canonical_f_orbit_signature",
        "canonical_joint_fr_orbit_signature",
        "f_spine_identity", "r_spine_identity",
        "category_identity_authority", "independent_c7_authority",
        "release_authority",
    }
    spec_raw = CI.canonical_bytes(spec)
    if (
            not isinstance(spine, dict) or set(spine) != required or
            spine["schema"] != PRIMARY_SP2_SCHEMA or
            spine["subject_binding"] != {
                "artifact_schema": ADAPTER.BRAIDED_PRESENTATION_PROFILE,
                "byte_count": len(spec_raw),
                "sha256": _sha256(spec_raw),
            } or
            spine["local_validity_dependency"] !=
                local_validity_dependency or
            spine["identity_computation_only"] is not True or
            spine["fusion_validity_recomputed"] is not False or
            spine["braided_validity_recomputed"] is not False or
            spine["pentagon_replayed"] is not False or
            spine["hexagon_replayed"] is not False or
            spine["fusion_equivalence_ruleset"] != "equivalence@v1" or
            spine["braided_equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            spine["category_identity_authority"] is not False or
            spine["independent_c7_authority"] is not False or
            spine["release_authority"] is not False):
        raise CausalA1PrimaryQualificationRejected(
            "primary SP2 integration changed scope or outcome")
    f_identity = spine["f_spine_identity"]
    r_identity = spine["r_spine_identity"]
    try:
        K2.validate_spine_identity(f_identity, expected_level="F")
        K2.validate_spine_identity(r_identity, expected_level="R")
        expected_f = K2.mint_spine_identity(
            "F", spec["labels"], spec["unit"], spec["N"],
            canonical_f_orbit_signature=
                spine["canonical_f_orbit_signature"])
        expected_r = K2.mint_spine_identity(
            "R", spec["labels"], spec["unit"], spec["N"],
            canonical_f_orbit_signature=
                spine["canonical_f_orbit_signature"],
            canonical_joint_fr_orbit_signature=
                spine["canonical_joint_fr_orbit_signature"])
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary SP2 identities are invalid") from exc
    _same_identity(f_identity, expected_f, "primary F SP2 remint")
    _same_identity(r_identity, expected_r, "primary R SP2 remint")
    _same_identity(
        f_identity["payload"]["based_ring_identity"], based_ring,
        "primary F SP2 based ring")
    _same_identity(
        r_identity["payload"]["based_ring_identity"], based_ring,
        "primary R SP2 based ring")
    _same_identity(
        K2.expected_f_parent_identity(r_identity), f_identity,
        "primary R SP2 projected F parent")
    return _copy_exact(f_identity), _copy_exact(r_identity)


def validate_qualification(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary member qualification is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "qualification_id", "body"} or
            exact["schema"] != QUALIFICATION_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _QUALIFICATION_FIELDS):
        raise CausalA1PrimaryQualificationRejected(
            "primary member qualification envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != QUALIFICATION_AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["level"] not in _LEVELS or
            body["rank"] != body["level"] + 1 or
            any(body[field] is not True for field in _MEMBER_TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalA1PrimaryQualificationRejected(
            "primary member qualification changed scientific scope")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("source_construction_membership", SOURCE.MEMBERSHIP_SCHEMA),
            ("based_ring_identity", "canonical-identity@v1"),
            ("physical_presentation", ADAPTER.BRAIDED_PRESENTATION_PROFILE),
            ("fusion_projection", ADAPTER.FUSION_PRESENTATION_PROFILE),
            ("logical_transport", TRANSPORT_SCHEMA),
            ("logical_n", N_ARTIFACT.LOGICAL_SCHEMA),
            ("logical_f", F_ARTIFACT.LOGICAL_SCHEMA),
            ("logical_r", R_ARTIFACT.LOGICAL_SCHEMA),
            ("primary_fusion_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("primary_braided_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("primary_sp2_integration", PRIMARY_SP2_SCHEMA),
            ("primary_f_sp2_identity", "canonical-identity@v1"),
            ("primary_r_sp2_identity", "canonical-identity@v1"),
            ("primary_qualification_implementation", IMPLEMENTATION_SCHEMA),
            ("primary_qualification_runtime", RUNTIME.SCHEMA)):
        _validate_reference(
            body[field], schema, "primary qualification " + field)
    if exact["qualification_id"] != _content_id(
            QUALIFICATION_PREFIX, QUALIFICATION_TAG, body):
        raise CausalA1PrimaryQualificationRejected(
            "primary member qualification address changed")
    return exact


def qualification_reference(document):
    exact = validate_qualification(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["qualification_id"], QUALIFICATION_SCHEMA, raw)


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "result_id",
                "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _RESULT_FIELDS):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification result envelope changed")
    body = exact["body"]
    members = body["members"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["construction_ruleset"] != A1.RULESET or
            body["data_profile"] != A1.DATA_PROFILE or
            body["levels"] != list(_LEVELS) or
            body["ranks"] != [level + 1 for level in _LEVELS] or
            body["member_count"] != len(_LEVELS) or
            body["successor_requirements"] != [
                _copy_exact(row) for row in SUCCESSOR_REQUIREMENTS] or
            any(body[field] is not True for field in _RESULT_TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS) or
            not isinstance(members, list) or len(members) != len(_LEVELS) or
            [row.get("level") for row in members
             if isinstance(row, dict)] != list(_LEVELS) or
            [row.get("rank") for row in members
             if isinstance(row, dict)] != [level + 1 for level in _LEVELS] or
            any(not isinstance(row, dict) or set(row) != _MEMBER_ROW_FIELDS
                for row in members)):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification result changed fixed scientific scope")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("source_construction_membership_result", SOURCE.SCHEMA),
            ("primary_qualification_implementation", IMPLEMENTATION_SCHEMA),
            ("primary_qualification_runtime", RUNTIME.SCHEMA)):
        _validate_reference(body[field], schema, "primary result " + field)
    based_ring_ids = []
    presentation_ids = []
    for row in members:
        for field, schema in (
                ("based_ring_identity", "canonical-identity@v1"),
                ("physical_presentation",
                 ADAPTER.BRAIDED_PRESENTATION_PROFILE),
                ("source_construction_membership", SOURCE.MEMBERSHIP_SCHEMA),
                ("logical_transport", TRANSPORT_SCHEMA),
                ("primary_fusion_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
                ("primary_braided_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
                ("primary_f_sp2_identity", "canonical-identity@v1"),
                ("primary_r_sp2_identity", "canonical-identity@v1"),
                ("qualification", QUALIFICATION_SCHEMA)):
            _validate_reference(row[field], schema, "primary result " + field)
        based_ring_ids.append(row["based_ring_identity"]["artifact_id"])
        presentation_ids.append(row["physical_presentation"]["artifact_id"])
    if (
            len(set(based_ring_ids)) != len(_LEVELS) or
            len(set(presentation_ids)) != len(_LEVELS)):
        raise CausalA1PrimaryQualificationRejected(
            "A1 levels were collapsed into a shared subject or based ring")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification result address changed")
    return exact


def result_reference(document):
    exact = validate_result(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(exact["result_id"], SCHEMA, raw)


def _put_raw(store, artifact_id, raw):
    if not isinstance(raw, bytes):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification retained non-byte evidence")
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "primary qualification artifact address has unequal bytes")
    store[artifact_id] = raw


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "primary qualification artifact")
    _put_raw(store, reference["artifact_id"], raw)


def _document_from_store(store, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = store[reference["artifact_id"]]
        _reference_matches_raw(reference, raw, label)
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, TypeError, ValueError, UnicodeDecodeError) as exc:
        if isinstance(exc, CausalA1PrimaryQualificationRejected):
            raise
        raise CausalA1PrimaryQualificationRejected(
            label + " is unavailable or not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1PrimaryQualificationRejected(
            label + " is not canonical exact JSON")
    return document


def _validate_recorded_runtime(store, reference, context, label):
    runtime = _document_from_store(store, reference, RUNTIME.SCHEMA, label)
    try:
        RUNTIME.validate_recorded(runtime, repo=_REPO)
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            label + " is not a valid pinned-runtime attestation") from exc
    if runtime["observation_context"] != context:
        raise CausalA1PrimaryQualificationRejected(
            label + " changed its scientific observation context")
    return runtime


def _validate_component_rows(store, rows, label, *, expected_names):
    if (
            not isinstance(rows, list) or not rows or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"] for row in rows) or
            rows != sorted(rows, key=lambda row: row["logical_name"]) or
            len({row["logical_name"] for row in rows}) != len(rows) or
            [row["logical_name"] for row in rows] != sorted(expected_names)):
        raise CausalA1PrimaryQualificationRejected(
            label + " component index is malformed")
    references = []
    for row in rows:
        reference = row["artifact"]
        try:
            raw = store[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise CausalA1PrimaryQualificationRejected(
                label + " component bytes are missing") from exc
        _reference_matches_raw(reference, raw, label + " component")
        references.append(reference)
    if len({reference["artifact_id"] for reference in references}) != len(
            references):
        raise CausalA1PrimaryQualificationRejected(
            label + " component index repeats one artifact")
    return references


def _validate_source_implementation(store, reference):
    document = _document_from_store(
        store, reference, SOURCE.IMPLEMENTATION_SCHEMA,
        "source construction implementation")
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            document["schema"] != SOURCE.IMPLEMENTATION_SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document["body"], dict)):
        raise CausalA1PrimaryQualificationRejected(
            "source construction implementation envelope changed")
    body = document["body"]
    fixed = {
        "authority": SOURCE.IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "a1-independent-formula-plus-general-verifier-replay@v1",
        "primary_a1_wzw_jl_component_included": False,
        "primary_a1_generator_invoked": False,
        "independent_formula_implementation": True,
        "general_verify_jl_shared_with_primary": True,
        "independent_c6_claimed": False,
        "selected_component_bytes_bound": True,
        "complete_transitive_python_import_closure_claimed": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    if (
            set(body) != {"components", *fixed} or
            any(body[field] != value for field, value in fixed.items()) or
            document["implementation_id"] != SOURCE._content_id(
                SOURCE.IMPLEMENTATION_PREFIX, SOURCE.IMPLEMENTATION_TAG,
                body)):
        raise CausalA1PrimaryQualificationRejected(
            "source construction implementation changed its authority")
    _validate_component_rows(
        store, body["components"], "source construction implementation",
        expected_names=SOURCE._COMPONENT_FILES)
    return document


def _validate_executor_implementation(store, receipt, *, braided):
    body = receipt["body"]
    implementation_reference = body["implementation"]
    document = _document_from_store(
        store, implementation_reference, LOCAL.IMPLEMENTATION_SCHEMA,
        "subject-bound R implementation" if braided else
        "subject-bound F implementation")
    label = (
        "subject-bound R implementation" if braided else
        "subject-bound F implementation")
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            document["schema"] != LOCAL.IMPLEMENTATION_SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document["body"], dict)):
        raise CausalA1PrimaryQualificationRejected(
            label + " envelope changed")
    fixed = {
        "authority": LOCAL.IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-subject-bound-symmetry-primary-f-then-r-local-validity@v1"),
        "f_subject_sha256_and_byte_count_emitted": True,
        "r_parent_nf_sha256_and_byte_count_emitted": True,
        "r_child_nfr_sha256_and_byte_count_emitted": True,
        "r_parent_receipt_sha256_and_byte_count_emitted": True,
        "runtime_and_implementation_sha256_and_byte_count_emitted": True,
        "positive_f_typed_kernel_required_by_r": True,
        "fusion_validity_recomputed_by_r": False,
        "pentagon_replayed_by_r": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_body = document["body"]
    if (
            set(implementation_body) != {"components", *fixed} or
            any(implementation_body[field] != value
                for field, value in fixed.items()) or
            document["implementation_id"] != (
                "symmetry-subject-bound-local-validity-implementation-"
                "sha256-" + _sha256(CI.canonical_bytes([
                    "autotqft-symmetry-subject-bound-local-validity-"
                    "implementation@v1",
                    implementation_body,
                ])))):
        raise CausalA1PrimaryQualificationRejected(
            label + " changed its exact authority or identity")
    component_references = _validate_component_rows(
        store, implementation_body["components"], label,
        expected_names=LOCAL._COMPONENT_FILES)
    if sorted(
            component_references,
            key=lambda value: value["artifact_id"]) != body[
                "component_closure"]:
        raise CausalA1PrimaryQualificationRejected(
            label + " differs from the receipt component closure")
    return document


def _receipt_references(receipt):
    body = receipt["body"]
    references = [
        body["subject"], body["runtime_contract"], body["implementation"],
        *body["component_closure"],
    ]
    for trace in body["execution_trace"]:
        references.extend(trace["evidence_artifacts"])
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise CausalA1PrimaryQualificationRejected(
                "receipt contains unequal references for one address")
        unique[artifact_id] = reference
    return tuple(unique.values())


def _validate_receipt_evidence_closure(
        store, receipt, subject, *, braided, parent_receipt=None):
    parent_id = None if parent_receipt is None else parent_receipt["receipt_id"]
    _validate_positive_receipt(
        receipt, subject, braided=braided, parent_id=parent_id)
    for reference in _receipt_references(receipt):
        try:
            raw = store[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise CausalA1PrimaryQualificationRejected(
                "primary receipt evidence is missing") from exc
        _reference_matches_raw(reference, raw, "primary receipt evidence")

    receipt_body = receipt["body"]
    expected_context = (
        "braided_child_from_fusion_parent_process" if braided else
        "single_closed_presentation_primary_process")
    _validate_recorded_runtime(
        store, receipt_body["runtime_contract"], expected_context,
        "subject-bound R runtime" if braided else "subject-bound F runtime")
    _validate_executor_implementation(store, receipt, braided=braided)
    try:
        subject_raw = store[subject["artifact_id"]]
        runtime_reference = receipt_body["runtime_contract"]
        runtime_raw = store[runtime_reference["artifact_id"]]
        implementation_reference = receipt_body["implementation"]
        implementation_raw = store[implementation_reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary subject-bound receipt omits an exact input artifact") \
            from exc

    if not braided:
        try:
            kernel_reference = LOCAL._one_typed_kernel_reference(
                receipt, LOCAL.F_KERNEL_SCHEMA)
            kernel = _document_from_store(
                store, kernel_reference, LOCAL.F_KERNEL_SCHEMA,
                "subject-bound F kernel")
            LOCAL.validate_fusion_receipt_evidence(
                receipt,
                subject_reference=subject,
                runtime_reference=runtime_reference,
                implementation_reference=implementation_reference,
                kernel_reference=kernel_reference)
            LOCAL.validate_fusion_kernel(
                kernel,
                subject_reference=subject,
                subject_raw=subject_raw,
                runtime_reference=runtime_reference,
                runtime_raw=runtime_raw,
                implementation_reference=implementation_reference,
                implementation_raw=implementation_raw)
        except Exception as exc:
            if isinstance(exc, CausalA1PrimaryQualificationRejected):
                raise
            raise CausalA1PrimaryQualificationRejected(
                "primary subject-bound F evidence is invalid") from exc
        if kernel["indexing"] != "scalar@v1" or kernel[
                "outcome"] != "PROVED":
            raise CausalA1PrimaryQualificationRejected(
                "primary F kernel changed indexing or positive outcome")
        return kernel_reference, kernel

    if parent_receipt is None:
        raise CausalA1PrimaryQualificationRejected(
            "subject-bound R receipt lacks its exact F parent")
    parent_body = parent_receipt["body"]
    parent_kernel_reference, _parent_kernel = (
        _validate_receipt_evidence_closure(
            store, parent_receipt, parent_body["subject"], braided=False))
    parent_receipt_reference = CONTRACT.document_reference(parent_receipt)
    try:
        parent_receipt_raw = store[parent_receipt_reference["artifact_id"]]
        parent_raw = store[parent_body["subject"]["artifact_id"]]
        parent_kernel_raw = store[parent_kernel_reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise CausalA1PrimaryQualificationRejected(
            "primary R evidence omits its exact typed F parent") from exc
    _reference_matches_raw(
        parent_receipt_reference, parent_receipt_raw,
        "primary subject-bound F parent receipt")
    try:
        kernel_reference = LOCAL._one_typed_kernel_reference(
            receipt, LOCAL.R_KERNEL_SCHEMA)
        kernel = _document_from_store(
            store, kernel_reference, LOCAL.R_KERNEL_SCHEMA,
            "subject-bound R kernel")
        kernel_raw = store[kernel_reference["artifact_id"]]
        LOCAL.validate_braided_receipt_evidence(
            receipt,
            child_reference=subject,
            parent_receipt_id=parent_receipt["receipt_id"],
            parent_reference=parent_body["subject"],
            parent_receipt_reference=parent_receipt_reference,
            parent_kernel_reference=parent_kernel_reference,
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=kernel_reference)
        LOCAL.validate_braided_kernel(
            kernel,
            parent_reference=parent_body["subject"],
            parent_raw=parent_raw,
            child_reference=subject,
            child_raw=subject_raw,
            parent_receipt_reference=parent_receipt_reference,
            parent_receipt_raw=parent_receipt_raw,
            parent_kernel_reference=parent_kernel_reference,
            parent_kernel_raw=parent_kernel_raw,
            runtime_reference=runtime_reference,
            runtime_raw=runtime_raw,
            implementation_reference=implementation_reference,
            implementation_raw=implementation_raw)
    except Exception as exc:
        if isinstance(exc, CausalA1PrimaryQualificationRejected):
            raise
        raise CausalA1PrimaryQualificationRejected(
            "primary subject-bound R evidence is invalid") from exc
    if kernel["indexing"] != "scalar@v1" or kernel[
            "outcome"] != "PROVED":
        raise CausalA1PrimaryQualificationRejected(
            "primary R kernel changed indexing or positive outcome")
    child_spec = _document_from_store(
        store, subject, ADAPTER.BRAIDED_PRESENTATION_PROFILE,
        "subject-bound R exact child")
    parent_spec = _document_from_store(
        store, parent_body["subject"], ADAPTER.FUSION_PRESENTATION_PROFILE,
        "subject-bound F exact parent")
    if CI.canonical_bytes(parent_spec) != CI.canonical_bytes(
            _exact_nf_projection(child_spec)):
        raise CausalA1PrimaryQualificationRejected(
            "subject-bound R parent is not the child's exact NF projection")
    # Keep the raw result live through the join; the exact reference above is
    # not a substitute for checking the persisted kernel bytes.
    if CI.canonical_bytes(kernel) != kernel_raw:
        raise CausalA1PrimaryQualificationRejected(
            "primary subject-bound R kernel bytes are not canonical")
    return kernel_reference, kernel


def _validate_package_member_ownership(
        member_body, source_row, package_body, package_row):
    package_bindings = {
        "family_manifest_identity": package_body[
            "family_manifest_identity"],
        "family_member_identity": package_row["family_member_identity"],
        "construction_replay_identity": package_row[
            "construction_replay_identity"],
        "construction_artifact": package_row["family_member_artifact"],
        "physical_presentation": package_row["presentation"],
        "proposal_origins": package_row["origin_artifacts"],
    }
    if any(member_body[field] != value
           for field, value in package_bindings.items()):
        raise CausalA1PrimaryQualificationRejected(
            "source membership differs from its exact package member")
    if (
            source_row["physical_presentation"] != package_row[
                "presentation"] or
            source_row["construction_replay_identity"] != package_row[
                "construction_replay_identity"]):
        raise CausalA1PrimaryQualificationRejected(
            "source result row differs from its exact package member")


def _validate_source_closure(store, source_result, package):
    package_body = package["body"]
    resolver = {}
    for reference in package_body["artifact_index"]:
        try:
            raw = store[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise CausalA1PrimaryQualificationRejected(
                "source package evidence is incomplete") from exc
        _reference_matches_raw(reference, raw, "source package evidence")
        resolver[reference["artifact_id"]] = raw
    try:
        PACKAGE._validate_resolved_evidence(package, resolver)
        resolved_package = PACKAGE.ResolvedCausalA1FamilyPackage(
            package, resolver)
        for package_member in package_body["members"]:
            SOURCE._member_input(resolved_package, package_member)
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "source package identities do not reclose mechanically") from exc

    source_body = source_result["body"]
    _validate_source_implementation(store, source_body["implementation"])
    _validate_recorded_runtime(
        store, source_body["runtime_contract"],
        "first_positive_fresh_replay_process",
        "source construction-membership runtime")
    source_rows = {row["level"]: row for row in source_body["members"]}
    package_rows = {
        row["level"]: row for row in package_body["members"]}
    for level in _LEVELS:
        row = source_rows[level]
        package_row = package_rows[level]
        membership = SOURCE.validate_membership(_document_from_store(
            store, row["construction_membership"], SOURCE.MEMBERSHIP_SCHEMA,
            "source construction membership"))
        member_body = membership["body"]
        if (
                member_body["source_package"] != source_body[
                    "source_package"] or
                member_body["implementation"] != source_body[
                    "implementation"] or
                member_body["runtime_contract"] != source_body[
                    "runtime_contract"] or
                member_body["level"] != level or
                member_body["physical_presentation"] != row[
                    "physical_presentation"] or
                member_body["construction_replay_identity"] != row[
                    "construction_replay_identity"] or
                member_body["fresh_construction_replay"] != row[
                    "fresh_construction_replay"]):
            raise CausalA1PrimaryQualificationRejected(
                "source construction membership differs from its result")
        _validate_package_member_ownership(
            member_body, row, package_body, package_row)
        presentation = _document_from_store(
            store, row["physical_presentation"],
            ADAPTER.BRAIDED_PRESENTATION_PROFILE,
            "source construction presentation")
        fresh = _document_from_store(
            store, row["fresh_construction_replay"], A1.INDEPENDENT_SCHEMA,
            "source fresh construction replay")
        try:
            SOURCE._validate_fresh_replay(fresh, level, presentation)
        except Exception as exc:
            raise CausalA1PrimaryQualificationRejected(
                "source fresh construction replay changed its exact result") \
                from exc
        for field in (
                "family_manifest_identity", "family_member_identity",
                "construction_replay_identity", "construction_artifact",
                "physical_presentation", "fresh_construction_replay"):
            reference = member_body[field]
            try:
                raw = store[reference["artifact_id"]]
            except (KeyError, TypeError) as exc:
                raise CausalA1PrimaryQualificationRejected(
                    "source membership evidence is incomplete") from exc
            _reference_matches_raw(
                reference, raw, "source membership evidence")
        for reference in member_body["proposal_origins"]:
            try:
                raw = store[reference["artifact_id"]]
            except (KeyError, TypeError) as exc:
                raise CausalA1PrimaryQualificationRejected(
                    "source proposal-origin evidence is incomplete") from exc
            _reference_matches_raw(
                reference, raw, "source proposal-origin evidence")


def _validate_transport_closure(
        store, transport, expected_spec, expected_nf, expected_based_ring):
    body = transport["body"]
    spec = _document_from_store(
        store, body["physical_presentation"],
        ADAPTER.BRAIDED_PRESENTATION_PROFILE, "transport physical N/F/R")
    nf = _document_from_store(
        store, body["fusion_projection"],
        ADAPTER.FUSION_PRESENTATION_PROFILE, "transport exact N/F parent")
    if (
            CI.canonical_bytes(spec) != CI.canonical_bytes(expected_spec) or
            CI.canonical_bytes(nf) != CI.canonical_bytes(expected_nf)):
        raise CausalA1PrimaryQualificationRejected(
            "transport closure changed physical N/F/R bytes")
    if nf != _exact_nf_projection(spec):
        raise CausalA1PrimaryQualificationRejected(
            "transport NF parent is not the exact R-empty projection")

    blobs = {
        "N": _document_from_store(
            store, body["n_coordinate_blob"], N_ARTIFACT.BLOB_SCHEMA,
            "transport N blob"),
        "F": _document_from_store(
            store, body["f_coordinate_blob"], F_ARTIFACT.BLOB_SCHEMA,
            "transport F blob"),
        "R": _document_from_store(
            store, body["r_coordinate_blob"], R_ARTIFACT.BLOB_SCHEMA,
            "transport R blob"),
    }
    logical = {
        "N": _document_from_store(
            store, body["logical_n"], N_ARTIFACT.LOGICAL_SCHEMA,
            "transport logical N"),
        "F": _document_from_store(
            store, body["logical_f"], F_ARTIFACT.LOGICAL_SCHEMA,
            "transport logical F"),
        "R": _document_from_store(
            store, body["logical_r"], R_ARTIFACT.LOGICAL_SCHEMA,
            "transport logical R"),
    }
    try:
        decoded_n = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(blobs["N"]))["logical_presentation"]
        decoded_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(blobs["F"]))["logical_presentation"]
        decoded_r = R_ARTIFACT.decode_r_blob(
            CI.canonical_bytes(blobs["R"]))["logical_presentation"]
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "transport closure could not decode complete logical N/F/R") \
            from exc
    for level, decoded in (("N", decoded_n), ("F", decoded_f), ("R", decoded_r)):
        _same_identity(decoded, logical[level], "transport decoded " + level)
    if blobs["N"] != _n_blob(spec):
        raise CausalA1PrimaryQualificationRejected(
            "transport sparse N blob changed its exact zero semantics")
    if blobs["F"] != F_ARTIFACT.blob_document_from_spec_v3(
            spec, logical["N"]):
        raise CausalA1PrimaryQualificationRejected(
            "transport F blob changed its complete coordinate universe")
    if blobs["R"] != R_ARTIFACT.blob_document_from_spec_v3(
            spec, logical["F"]):
        raise CausalA1PrimaryQualificationRejected(
            "transport R blob changed its complete coordinate universe")
    _same_identity(
        logical["F"]["payload"]["n_logical_presentation"], logical["N"],
        "transport F logical parent")
    _same_identity(
        logical["R"]["payload"]["f_logical_presentation"], logical["F"],
        "transport R logical parent")
    based_ring = _document_from_store(
        store, body["based_ring_identity"], "canonical-identity@v1",
        "transport based ring")
    try:
        K2.validate_based_ring_identity(based_ring)
        expected = K2.mint_based_ring_identity(
            spec["labels"], spec["unit"], spec["N"])
    except Exception as exc:
        raise CausalA1PrimaryQualificationRejected(
            "transport based ring identity is invalid") from exc
    _same_identity(based_ring, expected_based_ring, "construction based ring")
    _same_identity(based_ring, expected, "transport based-ring remint")
    computed = _coordinate_counts(spec, {
        "logical_n": logical["N"],
        "logical_f": logical["F"],
        "logical_r": logical["R"],
    })
    if body["coordinate_counts"] != computed:
        raise CausalA1PrimaryQualificationRejected(
            "transport logical coordinate counts changed")
    return logical


def _validate_execution_closure(result, artifacts):
    exact = validate_result(result)
    body = exact["body"]
    source_result = _document_from_store(
        artifacts, body["source_construction_membership_result"],
        SOURCE.SCHEMA, "source construction-membership result")
    SOURCE.validate_result(source_result)
    if (
            source_result["body"]["source_package"] !=
                body["source_package"] or
            source_result["body"]["levels"] != body["levels"]):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification changed its source result or package")
    package = _document_from_store(
        artifacts, body["source_package"], PACKAGE.SCHEMA,
        "source A1 package")
    PACKAGE.validate_package(package)
    _validate_source_closure(artifacts, source_result, package)
    implementation = _validate_implementation(_document_from_store(
        artifacts, body["primary_qualification_implementation"],
        IMPLEMENTATION_SCHEMA, "primary qualification implementation"))
    for component in implementation["body"]["components"]:
        raw = artifacts.get(component["artifact"]["artifact_id"])
        if raw is None:
            raise CausalA1PrimaryQualificationRejected(
                "primary qualification implementation component is missing")
        _reference_matches_raw(
            component["artifact"], raw,
            "primary qualification implementation component")
    _validate_recorded_runtime(
        artifacts, body["primary_qualification_runtime"],
        "candidate_equivalence_fresh_replay_process",
        "primary qualification runtime")

    source_rows = {
        row["level"]: row for row in source_result["body"]["members"]}
    f_kernel_ids = []
    r_kernel_ids = []
    for row in body["members"]:
        level = row["level"]
        source_row = source_rows[level]
        if (
                row["physical_presentation"] !=
                    source_row["physical_presentation"] or
                row["source_construction_membership"] !=
                    source_row["construction_membership"]):
            raise CausalA1PrimaryQualificationRejected(
                "primary member changed its source construction membership")
        membership = SOURCE.validate_membership(_document_from_store(
            artifacts, row["source_construction_membership"],
            SOURCE.MEMBERSHIP_SCHEMA, "source construction membership"))
        if (
                membership["body"]["level"] != level or
                membership["body"]["physical_presentation"] !=
                    row["physical_presentation"] or
                membership["body"]["source_package"] !=
                    body["source_package"]):
            raise CausalA1PrimaryQualificationRejected(
                "primary member source membership changed level or subject")
        spec = _document_from_store(
            artifacts, row["physical_presentation"],
            ADAPTER.BRAIDED_PRESENTATION_PROFILE,
            "primary physical presentation")
        try:
            DBS.validate_spec_v3(spec)
        except Exception as exc:
            raise CausalA1PrimaryQualificationRejected(
                "primary physical presentation is not spec@v3") from exc
        if len(spec["labels"]) != row["rank"]:
            raise CausalA1PrimaryQualificationRejected(
                "primary member rank differs from its presentation")
        construction = _document_from_store(
            artifacts, membership["body"]["construction_replay_identity"],
            "canonical-identity@v1", "construction replay identity")
        candidate = construction["payload"]["candidate"]
        if (
                candidate["coordinates"]["level"] != level or
                CI.canonical_bytes(candidate["spec"]) !=
                    CI.canonical_bytes(spec)):
            raise CausalA1PrimaryQualificationRejected(
                "primary member differs from its construction candidate")
        based_ring = candidate["based_ring_identity"]
        transport = validate_transport(_document_from_store(
            artifacts, row["logical_transport"], TRANSPORT_SCHEMA,
            "primary logical transport"))
        if (
                transport["body"]["source_package"] != body["source_package"] or
                transport["body"]["source_construction_membership"] !=
                    row["source_construction_membership"] or
                transport["body"]["level"] != level or
                transport["body"]["rank"] != row["rank"] or
                transport["body"]["physical_presentation"] !=
                    row["physical_presentation"] or
                transport["body"]["based_ring_identity"] !=
                    row["based_ring_identity"]):
            raise CausalA1PrimaryQualificationRejected(
                "primary logical transport changed member ownership")
        nf = _document_from_store(
            artifacts, transport["body"]["fusion_projection"],
            ADAPTER.FUSION_PRESENTATION_PROFILE, "primary exact NF parent")
        logical = _validate_transport_closure(
            artifacts, transport, spec, nf, based_ring)

        f_receipt = _document_from_store(
            artifacts, row["primary_fusion_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "primary F validity receipt")
        f_kernel_reference, _f_kernel = _validate_receipt_evidence_closure(
            artifacts, f_receipt, transport["body"]["fusion_projection"],
            braided=False)
        r_receipt = _document_from_store(
            artifacts, row["primary_braided_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "primary R validity receipt")
        r_kernel_reference, _r_kernel = _validate_receipt_evidence_closure(
            artifacts, r_receipt, row["physical_presentation"],
            braided=True, parent_receipt=f_receipt)
        f_kernel_ids.append(f_kernel_reference["artifact_id"])
        r_kernel_ids.append(r_kernel_reference["artifact_id"])
        sp2_dependency = _sp2_local_validity_dependency(
            physical_subject=row["physical_presentation"],
            fusion_subject=transport["body"]["fusion_projection"],
            fusion_receipt=row["primary_fusion_validity_receipt"],
            braided_receipt=row["primary_braided_validity_receipt"],
            fusion_kernel=f_kernel_reference,
            braided_kernel=r_kernel_reference,
            fusion_outcome=f_receipt["body"]["outcome"],
            braided_outcome=r_receipt["body"]["outcome"])

        spine = _document_from_store(
            artifacts,
            _document_from_store(
                artifacts, row["qualification"], QUALIFICATION_SCHEMA,
                "primary member qualification")["body"][
                    "primary_sp2_integration"],
            PRIMARY_SP2_SCHEMA, "primary SP2 integration")
        f_identity, r_identity = _validate_primary_sp2(
            spine, spec, based_ring, sp2_dependency)
        f_stored = _document_from_store(
            artifacts, row["primary_f_sp2_identity"],
            "canonical-identity@v1", "primary F SP2 identity")
        r_stored = _document_from_store(
            artifacts, row["primary_r_sp2_identity"],
            "canonical-identity@v1", "primary R SP2 identity")
        _same_identity(f_stored, f_identity, "stored primary F SP2 identity")
        _same_identity(r_stored, r_identity, "stored primary R SP2 identity")

        qualification = validate_qualification(_document_from_store(
            artifacts, row["qualification"], QUALIFICATION_SCHEMA,
            "primary member qualification"))
        qbody = qualification["body"]
        expected_bindings = {
            "source_package": body["source_package"],
            "source_construction_membership":
                row["source_construction_membership"],
            "level": level,
            "rank": row["rank"],
            "based_ring_identity": row["based_ring_identity"],
            "physical_presentation": row["physical_presentation"],
            "fusion_projection": transport["body"]["fusion_projection"],
            "logical_transport": row["logical_transport"],
            "logical_n": transport["body"]["logical_n"],
            "logical_f": transport["body"]["logical_f"],
            "logical_r": transport["body"]["logical_r"],
            "primary_fusion_validity_receipt":
                row["primary_fusion_validity_receipt"],
            "primary_braided_validity_receipt":
                row["primary_braided_validity_receipt"],
            "primary_f_sp2_identity": row["primary_f_sp2_identity"],
            "primary_r_sp2_identity": row["primary_r_sp2_identity"],
            "primary_qualification_implementation":
                body["primary_qualification_implementation"],
            "primary_qualification_runtime":
                body["primary_qualification_runtime"],
            "coordinate_counts": transport["body"]["coordinate_counts"],
        }
        if any(qbody[field] != value
               for field, value in expected_bindings.items()):
            raise CausalA1PrimaryQualificationRejected(
                "primary member qualification changed an exact binding")
        if qbody["primary_sp2_integration"]["artifact_id"] != (
                SP2_PREFIX + _sha256(CI.canonical_bytes(spine))):
            raise CausalA1PrimaryQualificationRejected(
                "primary SP2 integration address changed")
        # Keep the decoded objects live through this join so a future edit
        # cannot silently remove all three parent checks as dead validation.
        if set(logical) != {"N", "F", "R"}:
            raise CausalA1PrimaryQualificationRejected(
                "primary logical transport omitted one level")
    if (
            len(set(f_kernel_ids)) != len(_LEVELS) or
            len(set(r_kernel_ids)) != len(_LEVELS)):
        raise CausalA1PrimaryQualificationRejected(
            "A1 levels reused a subject-bound F or R kernel identity")
    return exact


_EXECUTION_FACTORY_TOKEN = object()


class CausalA1PrimaryQualificationExecution:
    """Nonserializable result plus its exact process-local evidence closure."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalA1PrimaryQualificationRejected(
                "primary qualification execution lacks its fresh factory")
        exact = _validate_execution_closure(result, artifacts)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("primary qualification executions are immutable")

    def __reduce__(self):
        raise TypeError("primary qualification executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("primary qualification executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalA1PrimaryQualificationRejected(
                "artifact is outside this primary qualification execution") \
                from exc


def execute_primary_qualification(construction_execution, *, environment=None):
    """Run primary symmetry qualification stages 1--2 for levels 1--4."""
    if not isinstance(
            construction_execution,
            SOURCE.CausalA1ConstructionMembershipExecution):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification requires fresh construction membership")
    source_result = construction_execution.result
    source_body = source_result["body"]
    if (
            source_body["levels"] != list(_LEVELS) or
            source_body["source_lane"] != "symmetry_coordinates" or
            source_body["construction_presentation_membership_established"]
                is not True):
        raise CausalA1PrimaryQualificationRejected(
            "primary qualification requires exact A1 levels 1--4 membership")
    source_result_reference = SOURCE.result_reference(source_result)
    source_package_reference = source_body["source_package"]

    artifacts = {}
    for artifact_id in construction_execution.artifact_ids:
        _put_raw(
            artifacts, artifact_id,
            construction_execution.artifact_bytes(artifact_id))
    _put_artifact(
        artifacts, source_result_reference,
        CI.canonical_bytes(source_result))

    implementation, implementation_raw, implementation_reference, sources = (
        _implementation_snapshot())
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"], sources[row["logical_name"]])

    clean = _runtime_environment(environment)
    try:
        runtime = RUNTIME.observe(
            clean,
            observation_context="candidate_equivalence_fresh_replay_process",
            operational_timeout_seconds=None, repo=_REPO)
    except (OSError, ValueError) as exc:
        raise CausalA1PrimaryQualificationUnavailable(
            "primary qualification runtime could not be attested") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    _put_artifact(artifacts, runtime_reference, runtime_raw)

    rows = []
    for source_row in source_body["members"]:
        level = source_row["level"]
        membership_reference = source_row["construction_membership"]
        membership_raw = construction_execution.artifact_bytes(
            membership_reference["artifact_id"])
        membership = SOURCE.validate_membership(
            CI.loads_exact_json(membership_raw.decode("utf-8")))
        presentation_reference = source_row["physical_presentation"]
        presentation_raw = construction_execution.artifact_bytes(
            presentation_reference["artifact_id"])
        _reference_matches_raw(
            presentation_reference, presentation_raw,
            "source A1 physical presentation")
        try:
            spec = DBS.validate_spec_v3(
                CI.loads_exact_json(presentation_raw.decode("utf-8")))
        except Exception as exc:
            raise CausalA1PrimaryQualificationRejected(
                "source A1 presentation is not exact spec@v3") from exc
        if (
                spec["indexing"] != "scalar@v1" or
                spec["multiplicity_free"] is not True or
                spec["unrecognised"] != [] or
                len(spec["labels"]) != level + 1):
            raise CausalA1PrimaryQualificationRejected(
                "source A1 member changed level, rank, or scalar completeness")

        construction_reference = membership["body"][
            "construction_replay_identity"]
        construction_raw = construction_execution.artifact_bytes(
            construction_reference["artifact_id"])
        _reference_matches_raw(
            construction_reference, construction_raw,
            "source A1 construction identity")
        construction = CI.loads_exact_json(construction_raw.decode("utf-8"))
        candidate = construction["payload"]["candidate"]
        if (
                candidate["coordinates"]["level"] != level or
                CI.canonical_bytes(candidate["spec"]) != presentation_raw):
            raise CausalA1PrimaryQualificationRejected(
                "source construction identity changed member presentation")
        based_ring = candidate["based_ring_identity"]
        based_ring_reference, based_ring_raw = _identity_reference(
            based_ring, "canonical-identity@v1")
        _put_artifact(artifacts, based_ring_reference, based_ring_raw)

        nf = _exact_nf_projection(spec)
        nf_raw = CI.canonical_bytes(nf)
        nf_reference = CONTRACT.artifact_reference(
            NF_PREFIX + _sha256(nf_raw),
            ADAPTER.FUSION_PRESENTATION_PROFILE, nf_raw)
        _put_artifact(artifacts, nf_reference, nf_raw)

        logical = _logical_coordinates(spec)
        blob_references = {}
        for name, prefix, schema in (
                ("N", N_BLOB_PREFIX, N_ARTIFACT.BLOB_SCHEMA),
                ("F", F_BLOB_PREFIX, F_ARTIFACT.BLOB_SCHEMA),
                ("R", R_BLOB_PREFIX, R_ARTIFACT.BLOB_SCHEMA)):
            reference, raw = _blob_reference(
                prefix, schema, logical[name.lower() + "_blob"])
            blob_references[name] = reference
            _put_artifact(artifacts, reference, raw)
        logical_references = {}
        for name, schema in (
                ("N", N_ARTIFACT.LOGICAL_SCHEMA),
                ("F", F_ARTIFACT.LOGICAL_SCHEMA),
                ("R", R_ARTIFACT.LOGICAL_SCHEMA)):
            reference, raw = _identity_reference(
                logical["logical_" + name.lower()], schema)
            logical_references[name] = reference
            _put_artifact(artifacts, reference, raw)
        counts = _coordinate_counts(spec, logical)
        transport = _transport_document(
            source_package=source_package_reference,
            source_membership=membership_reference,
            level=level,
            spec_reference=presentation_reference,
            spec=spec,
            fusion_reference=nf_reference,
            based_ring_reference=based_ring_reference,
            blob_references=blob_references,
            logical_references=logical_references,
            coordinate_counts=counts)
        transport_raw = CI.canonical_bytes(transport)
        transport_ref = transport_reference(transport)
        _put_artifact(artifacts, transport_ref, transport_raw)

        try:
            f_execution = LOCAL.execute_fusion_parent(
                nf_reference, nf_raw, environment=clean)
            f_receipt = _validate_positive_receipt(
                f_execution.receipt, nf_reference, braided=False)
            r_execution = LOCAL.execute_braided_child(
                f_execution, presentation_reference, presentation_raw,
                environment=clean)
            r_receipt = _validate_positive_receipt(
                r_execution.receipt, presentation_reference, braided=True,
                parent_id=f_receipt["receipt_id"])
        except (OSError, RuntimeError, TypeError, ValueError) as exc:
            if isinstance(exc, CausalA1PrimaryQualificationRejected):
                raise
            raise CausalA1PrimaryQualificationRejected(
                "fresh primary local validity failed for A1 level %d" % level) \
                from exc
        for execution in (f_execution, r_execution):
            for artifact_id in execution.artifact_ids:
                _put_raw(
                    artifacts, artifact_id,
                    execution.artifact_bytes(artifact_id))
        f_receipt_reference = CONTRACT.document_reference(f_receipt)
        r_receipt_reference = CONTRACT.document_reference(r_receipt)
        f_kernel_reference = LOCAL._one_typed_kernel_reference(
            f_receipt, LOCAL.F_KERNEL_SCHEMA)
        r_kernel_reference = LOCAL._one_typed_kernel_reference(
            r_receipt, LOCAL.R_KERNEL_SCHEMA)
        sp2_dependency = _sp2_local_validity_dependency(
            physical_subject=presentation_reference,
            fusion_subject=nf_reference,
            fusion_receipt=f_receipt_reference,
            braided_receipt=r_receipt_reference,
            fusion_kernel=f_kernel_reference,
            braided_kernel=r_kernel_reference,
            fusion_outcome=f_receipt["body"]["outcome"],
            braided_outcome=r_receipt["body"]["outcome"])

        try:
            spine = _ordinary_spine_integration_bound(
                spec, sources, sp2_dependency, environment=clean)
            f_identity, r_identity = _validate_primary_sp2(
                spine, spec, based_ring, sp2_dependency)
        except (OSError, RuntimeError, TypeError, ValueError) as exc:
            if isinstance(exc, CausalA1PrimaryQualificationRejected):
                raise
            raise CausalA1PrimaryQualificationRejected(
                "fresh primary SP2 identity failed for A1 level %d" % level) \
                from exc
        spine_raw = CI.canonical_bytes(spine)
        spine_reference = CONTRACT.artifact_reference(
            SP2_PREFIX + _sha256(spine_raw),
            PRIMARY_SP2_SCHEMA, spine_raw)
        _put_artifact(artifacts, spine_reference, spine_raw)
        f_identity_reference, f_identity_raw = _identity_reference(
            f_identity, "canonical-identity@v1")
        r_identity_reference, r_identity_raw = _identity_reference(
            r_identity, "canonical-identity@v1")
        _put_artifact(artifacts, f_identity_reference, f_identity_raw)
        _put_artifact(artifacts, r_identity_reference, r_identity_raw)

        qualification_body = {
            "activation": "scientific-milestone-candidate",
            "authority": QUALIFICATION_AUTHORITY,
            "source_package": source_package_reference,
            "source_construction_membership": membership_reference,
            "source_lane": "symmetry_coordinates",
            "level": level,
            "rank": len(spec["labels"]),
            "based_ring_identity": based_ring_reference,
            "physical_presentation": presentation_reference,
            "fusion_projection": nf_reference,
            "logical_transport": transport_ref,
            "logical_n": logical_references["N"],
            "logical_f": logical_references["F"],
            "logical_r": logical_references["R"],
            "primary_fusion_validity_receipt": f_receipt_reference,
            "primary_braided_validity_receipt": r_receipt_reference,
            "primary_sp2_integration": spine_reference,
            "primary_f_sp2_identity": f_identity_reference,
            "primary_r_sp2_identity": r_identity_reference,
            "primary_qualification_implementation": implementation_reference,
            "primary_qualification_runtime": runtime_reference,
            "coordinate_counts": counts,
            **{field: True for field in _MEMBER_TRUE_FIELDS},
            **{field: False for field in _FALSE_FIELDS},
        }
        qualification = {
            "schema": QUALIFICATION_SCHEMA,
            "canonicalizer": CONTRACT.CANONICALIZER,
            "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
            "qualification_id": _content_id(
                QUALIFICATION_PREFIX, QUALIFICATION_TAG, qualification_body),
            "body": qualification_body,
        }
        qualification_raw = CI.canonical_bytes(qualification)
        qualification_ref = qualification_reference(qualification)
        _put_artifact(artifacts, qualification_ref, qualification_raw)
        rows.append({
            "level": level,
            "rank": len(spec["labels"]),
            "based_ring_identity": based_ring_reference,
            "physical_presentation": presentation_reference,
            "source_construction_membership": membership_reference,
            "logical_transport": transport_ref,
            "primary_fusion_validity_receipt": f_receipt_reference,
            "primary_braided_validity_receipt": r_receipt_reference,
            "primary_f_sp2_identity": f_identity_reference,
            "primary_r_sp2_identity": r_identity_reference,
            "qualification": qualification_ref,
        })

    if (
            [row["level"] for row in rows] != list(_LEVELS) or
            len({row["based_ring_identity"]["artifact_id"]
                 for row in rows}) != len(_LEVELS) or
            len({row["physical_presentation"]["artifact_id"]
                 for row in rows}) != len(_LEVELS)):
        raise CausalA1PrimaryQualificationRejected(
            "A1 levels do not form four distinct ordered subjects")

    result_body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_package": source_package_reference,
        "source_construction_membership_result": source_result_reference,
        "source_lane": "symmetry_coordinates",
        "construction_ruleset": A1.RULESET,
        "data_profile": A1.DATA_PROFILE,
        "members": rows,
        "levels": [row["level"] for row in rows],
        "ranks": [row["rank"] for row in rows],
        "member_count": len(rows),
        "successor_requirements": [
            _copy_exact(row) for row in SUCCESSOR_REQUIREMENTS],
        "primary_qualification_implementation": implementation_reference,
        "primary_qualification_runtime": runtime_reference,
        **{field: True for field in _RESULT_TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, result_body),
        "body": result_body,
    }
    validate_result(result)
    result_raw = CI.canonical_bytes(result)
    _put_artifact(artifacts, result_reference(result), result_raw)
    return CausalA1PrimaryQualificationExecution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)
