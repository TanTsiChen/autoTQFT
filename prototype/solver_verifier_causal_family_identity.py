"""Family-scoped exact SP2 identities for one causal scalar package.

This layer consumes a freshly reopened causal finite-family package.  It
requires every F and F/R presentation to have its already bound positive
object-verification receipt, then invokes one Julia process for the complete
family.  The kernel constructs the common based-ring context once, computes
each F identity once, and reuses that exact F parent for every R child.

Python independently validates every returned SP2 envelope and saturated
character lattice.  It then compares the identity partition in both
directions with the separately proved F and joint F/R quotient partitions.
The result is candidate mathematical identity evidence.  It does not rerun
C4/C5/C8 or the quotient, establish candidate admission or current-view
membership, or invoke a database writer.
"""

import hashlib
import os
import subprocess
import tempfile

import atlas_r_scalar_subject as R_SUBJECT
import canonical_identity as CI
import db_schema as DBS
import exact_runtime_attestation as RUNTIME
import kb_identity_v2 as K2
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT


SCHEMA = "scientific-causal-family-sp2-consistency@v1-candidate"
AUTHORITY = (
    "candidate_scalar_family_sp2_and_quotient_consistency_"
    "no_admission_no_current_view_no_writer")
INPUT_SCHEMA = "scientific-scalar-family-identity-input@v1-candidate"
KERNEL_SCHEMA = "scientific-scalar-family-identity-kernel@v1-candidate"
SCOPE = "one_verified_multiplicity_free_scalar_family_identity_only"

RESULT_PREFIX = "causal-family-sp2-consistency-sha256-"
INPUT_PREFIX = "scalar-family-identity-input-sha256-"
KERNEL_PREFIX = "scalar-family-identity-kernel-sha256-"
IMPLEMENTATION_PREFIX = "scalar-family-identity-implementation-sha256-"
IMPLEMENTATION_SCHEMA = (
    "scientific-scalar-family-identity-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "exact_batched_scalar_sp2_identity_no_admission_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_family_identity_driver.jl")

_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_family_identity.py",
    "prototype/jl/scientific_scalar_family_identity_driver.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Spine.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/GaugeClasses.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/canonical_identity.py",
    "prototype/kb_identity_v2.py",
    "prototype/atlas_f_scalar_subject.py",
    "prototype/atlas_r_scalar_subject.py",
    "prototype/solver_verifier_causal_finite_family_package.py",
    "prototype/solver_verifier_scalar_fusion_quotient.py",
    "prototype/solver_verifier_scalar_braiding_quotient.py",
    "prototype/solver_verifier_contract.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
)

_TRUE_FIELDS = (
    "all_package_presentations_bound_to_positive_receipts",
    "complete_scalar_coordinate_universes_checked",
    "shared_based_ring_context_used",
    "each_fusion_identity_computed_once",
    "fusion_parent_identity_reused_for_braided_children",
    "every_sp2_envelope_independently_reminted",
    "every_character_lattice_independently_checked",
    "fusion_quotient_identity_consistency_established",
    "braided_quotient_identity_consistency_established",
    "same_quotient_orbit_implies_same_identity",
    "distinct_quotient_orbits_imply_distinct_identities",
)

_FALSE_FIELDS = (
    "object_validity_recomputed",
    "solution_family_exhaustion_recomputed",
    "global_quotient_recomputed",
    "solver_invoked",
    "heuristic_pruning_used",
    "matrix_equivalence_claimed",
    "candidate_admission_established",
    "current_view_membership_established",
    "released_authority",
    "writer_authority",
    "product_authority",
    "scientific_census_authority",
)


class CausalFamilyIdentityRejected(ValueError):
    """One family identity or quotient-consistency obligation failed."""


class CausalFamilyIdentityUnavailable(RuntimeError):
    """The exact family identity runtime was unavailable."""


_EXECUTION_FACTORY_TOKEN = object()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _reference_matches_raw(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIdentityRejected(
            label + " is not one exact artifact") from exc
    if expected != reference:
        raise CausalFamilyIdentityRejected(
            label + " bytes differ from their exact reference")
    return raw


def _resolved_bytes(resolved, reference, label):
    try:
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIdentityRejected(label + " is absent") from exc
    return _reference_matches_raw(reference, raw, label)


def _exact_document(resolved, reference, label):
    raw = _resolved_bytes(resolved, reference, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFamilyIdentityRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalFamilyIdentityRejected(
            label + " is not canonical exact JSON")
    return document


def _parse_spec(resolved, reference, level):
    expected = (
        "complete-exact-nf-presentation@v1" if level == "F" else
        "complete-exact-nfr-presentation@v1")
    if reference.get("artifact_schema") != expected:
        raise CausalFamilyIdentityRejected(
            level + " identity input has the wrong presentation profile")
    document = _exact_document(
        resolved, reference, level + " identity presentation")
    try:
        DBS.validate_spec_v3(document)
    except Exception as exc:
        raise CausalFamilyIdentityRejected(
            level + " identity input is not exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            any(row[3] > 1 for row in document["N"]) or
            (level == "F" and document["R"])):
        raise CausalFamilyIdentityRejected(
            level + " identity input is outside the scalar profile")
    # Empty F/R maps are complete when the N-derived strict-unit-normalized
    # coordinate universe is empty (for example, the unit-only category).
    # Do not confuse representation cardinality with completeness here: the
    # exact kernel below reconstructs fkeys/rkeys from N and requires exact key
    # equality in both directions before minting any identity.
    return document


def _positive_object_receipt(resolved, reference, presentation, level):
    receipt = _exact_document(
        resolved, reference, level + " object-verification receipt")
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except Exception as exc:
        raise CausalFamilyIdentityRejected(
            level + " object-verification receipt is invalid") from exc
    body = receipt["body"]
    expected = {
        "F": {
            "verifier_role": "primary_exact",
            "proposition_profile": "fusion-category-validity@v1",
            "parent_receipt_ids": [],
        },
        "R": {
            "verifier_role": "dependent_exact",
            "proposition_profile": "braided-fusion-category-validity@v1",
        },
    }[level]
    allowed_execution_topologies = {
        "F": {
            ("exact-scalar-closed-object@v1", False),
            ("shared-process-local-batch-exact-scalar-closed-object@v1",
             False),
        },
        "R": {
            (CHILD.VERIFICATION_ROUTE_PROFILE, True),
            ("shared-process-local-batch-parent-dependent-scalar-or-matrix-"
             "hexagon@v1", False),
        },
    }[level]
    if (
            body["subject"] != presentation or
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            any(body[field] != value for field, value in expected.items()
                if field != "parent_receipt_ids") or
            (body["verification_route_profile"], body["fresh_process"]) not in
                allowed_execution_topologies or
            (level == "F" and body["parent_receipt_ids"] != [])):
        raise CausalFamilyIdentityRejected(
            level + " identity input lacks its exact positive object receipt")
    return receipt


def _package_inventory(resolved):
    if not isinstance(resolved, PACKAGE.ResolvedCausalFiniteFamilyPackage):
        raise CausalFamilyIdentityRejected(
            "family identity requires one freshly reopened causal package")
    document = resolved.document
    body = document["body"]
    if body["source_lane"] != "category_coordinates":
        raise CausalFamilyIdentityRejected(
            "family identity currently requires category-coordinate causality")
    fusion_family = next(
        row for row in body["families"] if row["family_kind"] == "fusion")
    fusion = []
    fusion_by_id = {}
    for row in fusion_family["presentations"]:
        reference = row["presentation"]
        spec = _parse_spec(resolved, reference, "F")
        receipt = _positive_object_receipt(
            resolved, row["verification_receipt"], reference, "F")
        value = {
            "presentation": _copy_exact(reference),
            "spec": spec,
            "receipt": receipt,
            "receipt_reference": _copy_exact(row["verification_receipt"]),
        }
        fusion.append(value)
        fusion_by_id[reference["artifact_id"]] = value
    if not fusion:
        raise CausalFamilyIdentityRejected(
            "nonempty family identity requires at least one F presentation")

    braided = []
    for family in body["families"]:
        if family["family_kind"] != "braiding":
            continue
        parent_reference = family["parent_fusion_presentation"]
        try:
            parent = fusion_by_id[parent_reference["artifact_id"]]
        except KeyError as exc:
            raise CausalFamilyIdentityRejected(
                "one R family names an absent F parent") from exc
        if parent["presentation"] != parent_reference:
            raise CausalFamilyIdentityRejected(
                "one R family changed its F parent reference")
        for row in family["presentations"]:
            reference = row["presentation"]
            spec = _parse_spec(resolved, reference, "R")
            receipt = _positive_object_receipt(
                resolved, row["verification_receipt"], reference, "R")
            if receipt["body"]["parent_receipt_ids"] != [
                    parent["receipt"]["receipt_id"]]:
                raise CausalFamilyIdentityRejected(
                    "one R receipt changed its exact F parent receipt")
            parent_spec = parent["spec"]
            if any(
                    CI.canonical_bytes(spec[field]) !=
                        CI.canonical_bytes(parent_spec[field])
                    for field in (
                        "schema", "indexing", "labels", "unit", "N", "F",
                        "unrecognised", "multiplicity_free")):
                raise CausalFamilyIdentityRejected(
                    "one R presentation changed its exact F parent")
            braided.append({
                "presentation": _copy_exact(reference),
                "parent_fusion_presentation": _copy_exact(parent_reference),
                "spec": spec,
                "receipt": receipt,
                "receipt_reference": _copy_exact(
                    row["verification_receipt"]),
            })
    fusion.sort(key=lambda row: row["presentation"]["artifact_id"])
    braided.sort(key=lambda row: row["presentation"]["artifact_id"])
    return document, fusion, braided


def _component_reference(relative, raw):
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    artifact_id = (
        "scalar-family-identity-component-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-scalar-family-identity-component@v1",
            relative, _sha256(raw),
        ])))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot():
    raw_by_path = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_path[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "batched-multiplicity-free-scalar-sp2@v1",
        "components": rows,
        "shared_based_ring_context": True,
        "each_fusion_identity_once": True,
        "object_validity_recomputed": False,
        "solution_family_exhaustion_recomputed": False,
        "global_quotient_recomputed": False,
        "matrix_equivalence_claimed": False,
        "admission_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            IMPLEMENTATION_PREFIX,
            "autotqft-scalar-family-identity-implementation@v1", body),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    return (
        document, raw,
        CONTRACT.artifact_reference(
            document["implementation_id"], IMPLEMENTATION_SCHEMA, raw),
        raw_by_path,
    )


def _input_document(package_id, fusion, braided):
    body = {
        "schema": INPUT_SCHEMA,
        "scope": SCOPE,
        "package_id": package_id,
        "fusion": [{
            "presentation_id": row["presentation"]["artifact_id"],
            "relative_path": "fusion-%06d.json" % index,
        } for index, row in enumerate(fusion, 1)],
        "braided": [{
            "presentation_id": row["presentation"]["artifact_id"],
            "parent_fusion_presentation_id":
                row["parent_fusion_presentation"]["artifact_id"],
            "relative_path": "braided-%06d.json" % index,
        } for index, row in enumerate(braided, 1)],
    }
    raw = CI.canonical_bytes(body)
    reference = CONTRACT.artifact_reference(
        INPUT_PREFIX + _sha256(raw), INPUT_SCHEMA, raw)
    return body, raw, reference


def _run_kernel(input_document, input_raw, fusion, braided, environment):
    clean = dict(os.environ if environment is None else environment)
    julia = clean.get("JULIA_BIN", "").strip()
    project = clean.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise CausalFamilyIdentityUnavailable(
            "family identity requires JULIA_BIN and JULIA_VERIFY_PROJECT")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-scalar-family-identity-") as temporary:
        manifest_path = os.path.join(temporary, "manifest.json")
        with open(manifest_path, "xb") as handle:
            handle.write(input_raw)
        for kind, rows in (("fusion", fusion), ("braided", braided)):
            for index, row in enumerate(rows, 1):
                path = os.path.join(
                    temporary, "%s-%06d.json" % (kind, index))
                with open(path, "xb") as handle:
                    handle.write(CI.canonical_bytes(row["spec"]))
        completed = subprocess.run(
            [
                julia, "--startup-file=no", "--history-file=no",
                "--project=" + project, _DRIVER, manifest_path, temporary,
            ],
            cwd=_REPO, env=clean, capture_output=True, text=True,
            check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = ": " + detail[-1] if detail else ""
        raise CausalFamilyIdentityUnavailable(
            "scalar family identity kernel failed" + suffix)
    try:
        kernel = CI.loads_exact_json(completed.stdout)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyIdentityRejected(
            "scalar family identity kernel output is not exact JSON") from exc
    return kernel, CI.canonical_bytes(kernel)


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIdentityRejected(
            label + " is not a complete exact identity") from exc
    if not same:
        raise CausalFamilyIdentityRejected(label + " changed exact identity")
    return left


def _validate_f_identity(identity, spec, coordinate_count):
    try:
        K2.validate_spine_identity(identity, expected_level="F")
        signature = identity["payload"]["canonical_f_orbit_signature"]
        fkeys, _rkeys, _vertices, f_matrix, _joint_matrix = (
            R_SUBJECT._canonical_ring_character_matrices(
                identity["payload"]["based_ring_identity"]))
        if len(fkeys) != coordinate_count:
            raise ValueError("family F coordinate count changed")
        R_SUBJECT._validate_lattice_signature(
            signature, coordinate_count, f_matrix)
        expected = K2.mint_spine_identity(
            "F", spec["labels"], spec["unit"], spec["N"],
            canonical_f_orbit_signature=signature)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CausalFamilyIdentityRejected(
            "family kernel emitted an invalid F SP2 identity") from exc
    return _same_identity(identity, expected, "family F SP2 envelope")


def _validate_r_identity(identity, spec, coordinate_counts):
    try:
        K2.validate_spine_identity(identity, expected_level="R")
        payload = identity["payload"]
        f_signature = payload["canonical_f_orbit_signature"]
        joint_signature = payload["canonical_joint_fr_orbit_signature"]
        fkeys, rkeys, _vertices, f_matrix, joint_matrix = (
            R_SUBJECT._canonical_ring_character_matrices(
                payload["based_ring_identity"]))
        if (
                len(fkeys) != coordinate_counts[0] or
                len(rkeys) != coordinate_counts[1]):
            raise ValueError("family R coordinate counts changed")
        R_SUBJECT._validate_lattice_signature(
            f_signature, len(fkeys), f_matrix)
        R_SUBJECT._validate_lattice_signature(
            joint_signature, len(fkeys) + len(rkeys), joint_matrix)
        expected = K2.mint_spine_identity(
            "R", spec["labels"], spec["unit"], spec["N"],
            canonical_f_orbit_signature=f_signature,
            canonical_joint_fr_orbit_signature=joint_signature)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CausalFamilyIdentityRejected(
            "family kernel emitted an invalid R SP2 identity") from exc
    return _same_identity(identity, expected, "family R SP2 envelope")


def _validate_kernel(kernel, package_id, fusion, braided):
    fields = {
        "schema", "scope", "package_id", "outcome", "detail",
        "based_ring_automorphism_order", "fusion", "braided",
        "complete_scalar_coordinate_universes_checked",
        "shared_based_ring_context_used",
        "each_fusion_identity_computed_once",
        "fusion_parent_identity_reused_for_braided_children",
        "object_validity_recomputed", "solution_family_exhaustion_recomputed",
        "global_quotient_recomputed", "solver_invoked",
        "heuristic_pruning_used", "matrix_equivalence_claimed",
        "admission_authority", "current_view_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(kernel, dict) or set(kernel) != fields or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["scope"] != SCOPE or
            kernel["package_id"] != package_id or
            kernel["outcome"] != "PROVED" or
            not isinstance(kernel["detail"], str) or not kernel["detail"] or
            not isinstance(kernel["based_ring_automorphism_order"], int) or
            isinstance(kernel["based_ring_automorphism_order"], bool) or
            kernel["based_ring_automorphism_order"] < 1 or
            any(kernel[field] is not True for field in (
                "complete_scalar_coordinate_universes_checked",
                "shared_based_ring_context_used",
                "each_fusion_identity_computed_once",
                "fusion_parent_identity_reused_for_braided_children")) or
            any(kernel[field] is not False for field in (
                "object_validity_recomputed",
                "solution_family_exhaustion_recomputed",
                "global_quotient_recomputed", "solver_invoked",
                "heuristic_pruning_used", "matrix_equivalence_claimed",
                "admission_authority", "current_view_authority",
                "writer_authority", "product_authority"))):
        raise CausalFamilyIdentityRejected(
            "scalar family identity kernel crossed its claim boundary")

    f_fields = {
        "presentation_id", "category_identity", "scalar_f_coordinate_count"}
    r_fields = {
        "presentation_id", "parent_fusion_presentation_id",
        "fusion_parent_identity", "category_identity",
        "scalar_f_coordinate_count", "scalar_r_coordinate_count",
        "joint_coordinate_count",
    }
    expected_f_ids = [row["presentation"]["artifact_id"] for row in fusion]
    expected_r_ids = [row["presentation"]["artifact_id"] for row in braided]
    if (
            not isinstance(kernel["fusion"], list) or
            not isinstance(kernel["braided"], list) or
            [row.get("presentation_id") for row in kernel["fusion"]]
                != expected_f_ids or
            [row.get("presentation_id") for row in kernel["braided"]]
                != expected_r_ids or
            any(not isinstance(row, dict) or set(row) != f_fields
                for row in kernel["fusion"]) or
            any(not isinstance(row, dict) or set(row) != r_fields
                for row in kernel["braided"])):
        raise CausalFamilyIdentityRejected(
            "scalar family identity kernel changed presentation accounting")

    f_identities = {}
    for source, result in zip(fusion, kernel["fusion"]):
        coordinate_count = result["scalar_f_coordinate_count"]
        if (
                not isinstance(coordinate_count, int) or
                isinstance(coordinate_count, bool) or
                coordinate_count != len(source["spec"]["F"])):
            raise CausalFamilyIdentityRejected(
                "family F identity coordinate count changed")
        identity = _validate_f_identity(
            result["category_identity"], source["spec"], coordinate_count)
        if identity["payload"]["based_ring_identity"]["payload"][
                "automorphism_order"] != kernel[
                    "based_ring_automorphism_order"]:
            raise CausalFamilyIdentityRejected(
                "family identity automorphism census changed")
        f_identities[source["presentation"]["artifact_id"]] = identity

    r_identities = {}
    source_f_by_id = {
        row["presentation"]["artifact_id"]: row for row in fusion}
    for source, result in zip(braided, kernel["braided"]):
        parent_id = source["parent_fusion_presentation"]["artifact_id"]
        if result["parent_fusion_presentation_id"] != parent_id:
            raise CausalFamilyIdentityRejected(
                "family R identity changed its F parent")
        counts = (
            result["scalar_f_coordinate_count"],
            result["scalar_r_coordinate_count"],
        )
        if (
                any(not isinstance(value, int) or isinstance(value, bool)
                    for value in counts) or
                counts != (
                    len(source["spec"]["F"]), len(source["spec"]["R"])) or
                result["joint_coordinate_count"] != sum(counts)):
            raise CausalFamilyIdentityRejected(
                "family R identity coordinate counts changed")
        _same_identity(
            result["fusion_parent_identity"], f_identities[parent_id],
            "family R kernel F parent")
        identity = _validate_r_identity(
            result["category_identity"], source["spec"], counts)
        _same_identity(
            K2.expected_f_parent_identity(identity), f_identities[parent_id],
            "family R SP2 projected F parent")
        r_identities[source["presentation"]["artifact_id"]] = identity
    return f_identities, r_identities


def _trace_references(receipt, schema):
    return [
        reference
        for trace in receipt["body"]["execution_trace"]
        for reference in trace["evidence_artifacts"]
        if reference["artifact_schema"] == schema]


def _one_trace_reference(receipt, schema, label):
    references = _trace_references(receipt, schema)
    unique = {
        reference["artifact_id"]: reference for reference in references}
    if len(unique) != 1 or len(references) != 1:
        raise CausalFamilyIdentityRejected(
            label + " does not bind exactly one evidence artifact")
    return next(iter(unique.values()))


def _positive_quotient_receipt(resolved, reference, *, braided):
    receipt = _exact_document(
        resolved, reference,
        "joint F/R quotient receipt" if braided else "F quotient receipt")
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except Exception as exc:
        raise CausalFamilyIdentityRejected(
            "family quotient receipt is invalid") from exc
    expected_profile = (
        R_QUOTIENT.PROPOSITION_PROFILE if braided else
        F_QUOTIENT.PROPOSITION_PROFILE)
    expected_route = (
        R_QUOTIENT.VERIFICATION_ROUTE_PROFILE if braided else
        F_QUOTIENT.VERIFICATION_ROUTE_PROFILE)
    body = receipt["body"]
    if (
            body["outcome"] != "PROVED" or
            body["verifier_role"] !=
                "equivalence_certificate_exact_replay" or
            body["verification_scope"] != "global_presentation_quotient" or
            body["proposition_profile"] != expected_profile or
            body["verification_route_profile"] != expected_route or
            body["fresh_process"] is not True):
        raise CausalFamilyIdentityRejected(
            "family quotient receipt changed proposition or outcome")
    return receipt


def _fusion_quotient(resolved, package, fusion):
    family = next(
        row for row in package["body"]["families"]
        if row["family_kind"] == "fusion")
    reference = family["family_quotient_receipt"]
    if reference is None:
        raise CausalFamilyIdentityRejected(
            "nonempty F family lacks its proved quotient")
    receipt = _positive_quotient_receipt(resolved, reference, braided=False)
    candidate_reference = receipt["body"]["subject"]
    if candidate_reference["artifact_schema"] != F_QUOTIENT.CANDIDATE_SCHEMA:
        raise CausalFamilyIdentityRejected(
            "F quotient receipt subject is not its quotient candidate")
    candidate = F_QUOTIENT.loads_exact_scalar_fusion_quotient_candidate(
        _resolved_bytes(resolved, candidate_reference, "F quotient candidate"))
    if F_QUOTIENT.candidate_reference(candidate) != candidate_reference:
        raise CausalFamilyIdentityRejected(
            "F quotient candidate reference changed")
    kernel_reference = _one_trace_reference(
        receipt, F_QUOTIENT.KERNEL_SCHEMA, "F quotient receipt")
    kernel = _exact_document(resolved, kernel_reference, "F quotient kernel")
    try:
        F_QUOTIENT.validate_scalar_fusion_quotient_kernel(
            kernel, candidate["body"]["quotient_claim"])
    except Exception as exc:
        raise CausalFamilyIdentityRejected(
            "F quotient kernel differs from its proved claim") from exc
    if kernel["outcome"] != "PROVED" or kernel["quotient"] != candidate[
            "body"]["quotient_claim"]:
        raise CausalFamilyIdentityRejected(
            "F quotient kernel did not prove the bound partition")
    package_rows = {
        row["presentation"]["artifact_id"]: row["presentation"]
        for row in fusion}
    bindings = candidate["body"]["proposal_bindings"]
    candidate_rows = {
        row["proposal_artifact"]["artifact_id"]: row["proposal_artifact"]
        for row in bindings}
    if candidate_rows != package_rows:
        raise CausalFamilyIdentityRejected(
            "F quotient and package presentation sets differ")
    return {
        "receipt": reference,
        "candidate": candidate_reference,
        "kernel": kernel_reference,
        "bindings": bindings,
        "orbits": candidate["body"]["quotient_claim"]["orbits"],
    }


def _braided_quotient(resolved, package, braided):
    reference = package["body"]["global_joint_quotient_receipt"]
    if not braided:
        if reference is not None:
            raise CausalFamilyIdentityRejected(
                "empty R family acquired a joint quotient")
        return None
    if reference is None:
        raise CausalFamilyIdentityRejected(
            "nonempty R family lacks its proved joint quotient")
    receipt = _positive_quotient_receipt(resolved, reference, braided=True)
    candidate_reference = _one_trace_reference(
        receipt, R_QUOTIENT.CANDIDATE_SCHEMA, "joint quotient receipt")
    candidate = R_QUOTIENT.loads_exact_scalar_braiding_quotient_candidate(
        _resolved_bytes(
            resolved, candidate_reference, "joint quotient candidate"))
    if R_QUOTIENT.candidate_reference(candidate) != candidate_reference:
        raise CausalFamilyIdentityRejected(
            "joint quotient candidate reference changed")
    kernel_reference = _one_trace_reference(
        receipt, R_QUOTIENT.KERNEL_SCHEMA, "joint quotient receipt")
    kernel = _exact_document(
        resolved, kernel_reference, "joint quotient kernel")
    try:
        R_QUOTIENT.validate_scalar_braiding_quotient_kernel(kernel)
    except Exception as exc:
        raise CausalFamilyIdentityRejected(
            "joint quotient kernel is invalid") from exc
    if kernel["outcome"] != "PROVED" or kernel["quotient"] != candidate[
            "body"]["quotient_claim"]:
        raise CausalFamilyIdentityRejected(
            "joint quotient kernel did not prove the bound partition")
    package_rows = {
        row["presentation"]["artifact_id"]: {
            "presentation": row["presentation"],
            "parent": row["parent_fusion_presentation"],
        }
        for row in braided}
    bindings = candidate["body"]["pair_bindings"]
    candidate_rows = {
        row["proposal_artifact"]["artifact_id"]: {
            "presentation": row["proposal_artifact"],
            "parent": row["fusion_parent_subject"],
        }
        for row in bindings}
    if candidate_rows != package_rows:
        raise CausalFamilyIdentityRejected(
            "joint quotient and package F/R pairs differ")
    return {
        "receipt": reference,
        "candidate": candidate_reference,
        "kernel": kernel_reference,
        "bindings": bindings,
        "orbits": candidate["body"]["quotient_claim"]["orbits"],
    }


def _partition_from_quotient(
        bindings, orbits, reference_field, index_field):
    by_index = {
        row[index_field]: row[reference_field]["artifact_id"]
        for row in bindings}
    return tuple(sorted(
        tuple(sorted(by_index[index] for index in orbit))
        for orbit in orbits))


def _partition_from_identities(identities):
    by_identity = {}
    exact_by_id = {}
    for presentation_id, identity in identities.items():
        identity_id = identity["id"]
        prior = exact_by_id.get(identity_id)
        if prior is not None:
            _same_identity(identity, prior, "family equal-address identity")
        else:
            exact_by_id[identity_id] = identity
        by_identity.setdefault(identity_id, []).append(presentation_id)
    return tuple(sorted(
        tuple(sorted(values)) for values in by_identity.values()))


def _require_partition_agreement(
        quotient, identities, reference_field, index_field, label):
    quotient_partition = _partition_from_quotient(
        quotient["bindings"], quotient["orbits"], reference_field,
        index_field)
    identity_partition = _partition_from_identities(identities)
    if quotient_partition != identity_partition:
        raise CausalFamilyIdentityRejected(
            label + " quotient and complete SP2 identity partitions disagree")
    orbit_by_member = {}
    for orbit_index, members in enumerate(quotient_partition, 1):
        for member in members:
            orbit_by_member[member] = orbit_index
    member_index = {
        row[reference_field]["artifact_id"]: row[index_field]
        for row in quotient["bindings"]}
    return quotient_partition, orbit_by_member, member_index


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document[id_field], schema, raw)


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyIdentityRejected(
            "family identity result is not exact JSON") from exc
    required = {
        "schema", "canonicalizer", "digest_algorithm", "result_id", "body"}
    if (
            not isinstance(exact, dict) or set(exact) != required or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyIdentityRejected(
            "family identity result fields changed")
    body = exact["body"]
    body_fields = {
        "activation", "authority", "source_package", "source_lane",
        "identity_profile", "fusion_equivalence_ruleset",
        "braided_equivalence_ruleset", "runtime_contract", "implementation",
        "kernel_input", "kernel_result", "fusion_presentations",
        "braided_presentations", "fusion_quotient", "braided_quotient",
        "fusion_presentation_count", "braided_presentation_count",
        "fusion_identity_count", "braided_identity_count",
        *_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    if (
            set(body) != body_fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "category_coordinates" or
            body["identity_profile"] != K2.SPINE_KEY_SCHEMA or
            body["fusion_equivalence_ruleset"] != "equivalence@v1" or
            body["braided_equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalFamilyIdentityRejected(
            "family identity result crossed its claim boundary")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("runtime_contract", RUNTIME.SCHEMA),
            ("implementation", IMPLEMENTATION_SCHEMA),
            ("kernel_input", INPUT_SCHEMA),
            ("kernel_result", KERNEL_SCHEMA)):
        try:
            CONTRACT._validate_artifact_reference(body[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyIdentityRejected(
                "family identity " + field + " reference is invalid") from exc
        if body[field]["artifact_schema"] != schema:
            raise CausalFamilyIdentityRejected(
                "family identity " + field + " profile changed")
    quotient_profiles = (
        ("fusion_quotient", F_QUOTIENT.CANDIDATE_SCHEMA,
         F_QUOTIENT.KERNEL_SCHEMA, False),
        ("braided_quotient", R_QUOTIENT.CANDIDATE_SCHEMA,
         R_QUOTIENT.KERNEL_SCHEMA, True),
    )
    for field, candidate_schema, kernel_schema, nullable in quotient_profiles:
        quotient = body[field]
        if nullable and quotient is None:
            continue
        if (
                not isinstance(quotient, dict) or
                set(quotient) != {
                    "receipt", "candidate", "kernel", "orbit_count"} or
                not isinstance(quotient["orbit_count"], int) or
                isinstance(quotient["orbit_count"], bool) or
                quotient["orbit_count"] < 1):
            raise CausalFamilyIdentityRejected(
                "family identity " + field + " summary is invalid")
        for reference_field, schema in (
                ("receipt", CONTRACT.RECEIPT_SCHEMA),
                ("candidate", candidate_schema),
                ("kernel", kernel_schema)):
            try:
                CONTRACT._validate_artifact_reference(
                    quotient[reference_field])
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalFamilyIdentityRejected(
                    "family identity quotient reference is invalid") from exc
            if quotient[reference_field]["artifact_schema"] != schema:
                raise CausalFamilyIdentityRejected(
                    "family identity quotient reference profile changed")
    f_fields = {
        "presentation", "verification_receipt", "category_identity",
        "quotient_member_index", "quotient_orbit_index"}
    r_fields = f_fields | {"parent_fusion_presentation"}
    fusion = body["fusion_presentations"]
    braided = body["braided_presentations"]
    if (
            not isinstance(fusion, list) or not fusion or
            not isinstance(braided, list) or
            any(not isinstance(row, dict) or set(row) != f_fields
                for row in fusion) or
            any(not isinstance(row, dict) or set(row) != r_fields
                for row in braided) or
            fusion != sorted(
                fusion, key=lambda row: row["presentation"]["artifact_id"]) or
            braided != sorted(
                braided, key=lambda row: row["presentation"]["artifact_id"])):
        raise CausalFamilyIdentityRejected(
            "family identity presentation rows are not canonical")
    for level, rows in (("F", fusion), ("R", braided)):
        presentation_ids = [
            row["presentation"]["artifact_id"] for row in rows]
        if len(presentation_ids) != len(set(presentation_ids)):
            raise CausalFamilyIdentityRejected(
                "family identity repeats one presentation")
        for row in rows:
            try:
                CONTRACT._validate_artifact_reference(row["presentation"])
                CONTRACT._validate_artifact_reference(
                    row["verification_receipt"])
                if level == "R":
                    CONTRACT._validate_artifact_reference(
                        row["parent_fusion_presentation"])
                K2.validate_spine_identity(
                    row["category_identity"], expected_level=level)
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalFamilyIdentityRejected(
                    "family identity row is invalid") from exc
            if (
                    row["presentation"]["artifact_schema"] != (
                        "complete-exact-nf-presentation@v1" if level == "F"
                        else "complete-exact-nfr-presentation@v1") or
                    row["verification_receipt"]["artifact_schema"] !=
                        CONTRACT.RECEIPT_SCHEMA or
                    (level == "R" and row[
                        "parent_fusion_presentation"]["artifact_schema"] !=
                        "complete-exact-nf-presentation@v1") or
                    not isinstance(row["quotient_member_index"], int) or
                    isinstance(row["quotient_member_index"], bool) or
                    row["quotient_member_index"] < 1 or
                    not isinstance(row["quotient_orbit_index"], int) or
                    isinstance(row["quotient_orbit_index"], bool) or
                    row["quotient_orbit_index"] < 1):
                raise CausalFamilyIdentityRejected(
                    "family identity quotient indices are invalid")
        member_indices = [row["quotient_member_index"] for row in rows]
        orbit_indices = [row["quotient_orbit_index"] for row in rows]
        if set(member_indices) != set(range(1, len(rows) + 1)):
            raise CausalFamilyIdentityRejected(
                "family identity quotient member accounting changed")
        identity_to_orbits = {}
        orbit_to_identities = {}
        for row in rows:
            identity_id = row["category_identity"]["id"]
            orbit_index = row["quotient_orbit_index"]
            identity_to_orbits.setdefault(identity_id, set()).add(orbit_index)
            orbit_to_identities.setdefault(orbit_index, set()).add(identity_id)
        if (
                any(len(values) != 1
                    for values in identity_to_orbits.values()) or
                any(len(values) != 1
                    for values in orbit_to_identities.values()) or
                set(orbit_to_identities) !=
                    set(range(1, len(orbit_to_identities) + 1))):
            raise CausalFamilyIdentityRejected(
                "family identity quotient and SP2 partitions disagree")
    fusion_by_presentation = {
        row["presentation"]["artifact_id"]: row for row in fusion}
    for row in braided:
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        parent = fusion_by_presentation.get(parent_id)
        if parent is None or parent["presentation"] != row[
                "parent_fusion_presentation"]:
            raise CausalFamilyIdentityRejected(
                "family identity R row names an absent F parent")
        try:
            projected = K2.expected_f_parent_identity(
                row["category_identity"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyIdentityRejected(
                "family identity R row has no exact F projection") from exc
        _same_identity(
            projected, parent["category_identity"],
            "family identity portable R-to-F projection")
    if (
            body["fusion_presentation_count"] != len(fusion) or
            body["braided_presentation_count"] != len(braided) or
            body["fusion_identity_count"] != len({
                row["category_identity"]["id"] for row in fusion}) or
            body["braided_identity_count"] != len({
                row["category_identity"]["id"] for row in braided})):
        raise CausalFamilyIdentityRejected(
            "family identity result accounting changed")
    if (
            body["fusion_quotient"]["orbit_count"] !=
                body["fusion_identity_count"] or
            (not braided and body["braided_quotient"] is not None) or
            (braided and (
                body["braided_quotient"] is None or
                body["braided_quotient"]["orbit_count"] !=
                    body["braided_identity_count"]))):
        raise CausalFamilyIdentityRejected(
            "family identity quotient summary accounting changed")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, "autotqft-causal-family-sp2-consistency@v1", body):
        raise CausalFamilyIdentityRejected(
            "family identity result address changed")
    return exact


class CausalFamilyIdentityExecution:
    """Process-local exact family identity result and evidence bytes."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalFamilyIdentityRejected(
                "family identity execution lacks its exact factory")
        object.__setattr__(
            self, "_result_raw", CI.canonical_bytes(validate_result(result)))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("family identity executions are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("family identity executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("family identity executions are process-local")

    def __copy__(self):
        raise TypeError("family identity executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("family identity executions cannot be copied")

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
            raise CausalFamilyIdentityRejected(
                "artifact is outside this family identity execution") from exc


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "family identity evidence")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "family identity artifact address has unequal exact bytes")
    store[reference["artifact_id"]] = raw


def execute_family_identity_consistency(resolved_package, *, environment=None):
    """Compute family SP2 identities and prove two-way quotient agreement."""
    package, fusion, braided = _package_inventory(resolved_package)
    input_document, input_raw, input_reference = _input_document(
        package["package_id"], fusion, braided)
    implementation, implementation_raw, implementation_reference, sources = (
        _implementation_snapshot())
    clean = dict(os.environ if environment is None else environment)
    try:
        runtime = RUNTIME.observe(
            clean,
            observation_context="candidate_equivalence_fresh_replay_process",
            operational_timeout_seconds=None, repo=_REPO)
    except (OSError, ValueError) as exc:
        raise CausalFamilyIdentityUnavailable(
            "family identity runtime could not be attested") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    kernel, kernel_raw = _run_kernel(
        input_document, input_raw, fusion, braided, clean)
    f_identities, r_identities = _validate_kernel(
        kernel, package["package_id"], fusion, braided)
    kernel_reference = CONTRACT.artifact_reference(
        KERNEL_PREFIX + _sha256(kernel_raw), KERNEL_SCHEMA, kernel_raw)

    f_quotient = _fusion_quotient(resolved_package, package, fusion)
    r_quotient = _braided_quotient(
        resolved_package, package, braided)
    f_partition, f_orbit, f_member = _require_partition_agreement(
        f_quotient, f_identities, "proposal_artifact", "solver_index",
        "fusion")
    if r_quotient is None:
        r_partition = ()
        r_orbit = {}
        r_member = {}
    else:
        r_partition, r_orbit, r_member = _require_partition_agreement(
            r_quotient, r_identities, "proposal_artifact", "pair_index",
            "joint F/R")

    fusion_rows = [{
        "presentation": row["presentation"],
        "verification_receipt": row["receipt_reference"],
        "category_identity": _copy_exact(
            f_identities[row["presentation"]["artifact_id"]]),
        "quotient_member_index": f_member[
            row["presentation"]["artifact_id"]],
        "quotient_orbit_index": f_orbit[
            row["presentation"]["artifact_id"]],
    } for row in fusion]
    braided_rows = [{
        "presentation": row["presentation"],
        "parent_fusion_presentation": row["parent_fusion_presentation"],
        "verification_receipt": row["receipt_reference"],
        "category_identity": _copy_exact(
            r_identities[row["presentation"]["artifact_id"]]),
        "quotient_member_index": r_member[
            row["presentation"]["artifact_id"]],
        "quotient_orbit_index": r_orbit[
            row["presentation"]["artifact_id"]],
    } for row in braided]
    fusion_rows.sort(key=lambda row: row["presentation"]["artifact_id"])
    braided_rows.sort(key=lambda row: row["presentation"]["artifact_id"])

    package_raw = CI.canonical_bytes(package)
    package_reference = CONTRACT.artifact_reference(
        package["package_id"], PACKAGE.SCHEMA, package_raw)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_package": package_reference,
        "source_lane": package["body"]["source_lane"],
        "identity_profile": K2.SPINE_KEY_SCHEMA,
        "fusion_equivalence_ruleset": "equivalence@v1",
        "braided_equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "runtime_contract": runtime_reference,
        "implementation": implementation_reference,
        "kernel_input": input_reference,
        "kernel_result": kernel_reference,
        "fusion_presentations": fusion_rows,
        "braided_presentations": braided_rows,
        "fusion_quotient": {
            "receipt": f_quotient["receipt"],
            "candidate": f_quotient["candidate"],
            "kernel": f_quotient["kernel"],
            "orbit_count": len(f_partition),
        },
        "braided_quotient": (
            None if r_quotient is None else {
                "receipt": r_quotient["receipt"],
                "candidate": r_quotient["candidate"],
                "kernel": r_quotient["kernel"],
                "orbit_count": len(r_partition),
            }),
        "fusion_presentation_count": len(fusion_rows),
        "braided_presentation_count": len(braided_rows),
        "fusion_identity_count": len(f_partition),
        "braided_identity_count": len(r_partition),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(
            RESULT_PREFIX,
            "autotqft-causal-family-sp2-consistency@v1", body),
        "body": body,
    }
    validate_result(result)

    artifacts = {}
    _put_artifact(artifacts, package_reference, package_raw)
    index = {
        reference["artifact_id"]: reference
        for reference in package["body"]["artifact_index"]}
    for artifact_id in resolved_package.artifact_ids:
        _put_artifact(
            artifacts, index[artifact_id],
            resolved_package.artifact_bytes(artifact_id))
    _put_artifact(artifacts, runtime_reference, runtime_raw)
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"], sources[row["logical_name"]])
    _put_artifact(artifacts, input_reference, input_raw)
    _put_artifact(artifacts, kernel_reference, kernel_raw)
    result_raw = CI.canonical_bytes(result)
    result_reference = _reference(result, "result_id", SCHEMA)
    _put_artifact(artifacts, result_reference, result_raw)
    return CausalFamilyIdentityExecution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)


def result_reference(document):
    validate_result(document)
    return _reference(document, "result_id", SCHEMA)
