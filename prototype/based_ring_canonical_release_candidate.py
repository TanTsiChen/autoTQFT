"""ADR 0037 non-authoritative release-candidate component entrypoints.

This module composes the closed evidence package, independent assurance-level
3 replay, separated N/canonical/context identities, and the unchanged
based-ring subject.  It deliberately does not admit a claim, invoke the Atlas
guarded writer, migrate history, change a product entrypoint, or grant release
authority.
"""

import hashlib
import json
import os
import subprocess

import jsonschema

import atlas_n_primary_artifact as N_ARTIFACT
import based_ring_canonical_evidence_package as PACKAGE
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_sat as SAT
import based_ring_canonicalization_integration as INTEGRATION
import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES
import kb_identity_v2 as K2


LOCATION_SCHEMA = "based-ring-canonical-package-location@candidate-v1"
PARSED_SCHEMA = "based-ring-canonical-package-parsed@candidate-v1"
E3_REPLAY_SCHEMA = "based-ring-canonical-e3-replay-result@candidate-v1"
N_VALIDITY_SCHEMA = "atlas-n-based-ring-validity-proposition@v2-candidate"
CANONICAL_PROPOSITION_SCHEMA = (
    "based-ring-canonical-identity-proposition@candidate-v1")
EQUIVALENCE_CONTEXT_SCHEMA = (
    "based-ring-equivalence-context@candidate-v1")
SUBJECT_RESOLUTION_SCHEMA = (
    "based-ring-subject-resolution@candidate-v1")

CANDIDATE_AUTHORITY = (
    "release_candidate_only_no_admission_no_writer_no_product_authority")
E3_PROFILE = "independent-python-julia-lrat-replay@proposal-v1"
E3_ROUTE = "lrat-certificate-e3@candidate-v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_CERTIFICATE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "based_ring_canonicalization_certificate_v2_proposal.schema.json")
_JULIA_REPLAY_PATH = os.path.join(
    _HERE, "jl", "based_ring_canonical_lrat_replay.jl")
_TOOLCHAIN_PATH = os.path.join(
    _HERE, "toolchains", "sat_evidence_toolchain_v1.json")
_REPO = os.path.dirname(_HERE)

E3_COMPONENT_BINDING_DOMAIN = (
    "autotqft.validator-component@direct-candidate-v1")
E3_COMPONENT_BINDING_NAMESPACE = "VC"
E3_COMPONENT_BINDING_SCHEMA = (
    "based-ring-canonical-e3-direct-component-binding-body@candidate-v1")
E3_COMPONENT_ROLE = "evidence_replayer"
E3_COMPONENT_SCOPE = "based_ring_canonicalization_e3"
E3_COMPONENT_PROFILE = "based-ring-canonical-composite-e3-replayer@candidate-1"

# Exact files consumed by the composite Python/Julia/reference-checker route.
# The binding is minted from current bytes, so it can include this owner
# without a self-referential hard-coded digest.  Frozen predecessor registries
# are deliberately not part of this direct implementation boundary.
E3_COMPONENT_SOURCE_PATHS = (
    "prototype/atlas_n_based_ring_independent.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/based_ring_canonical_evidence_package.py",
    "prototype/based_ring_canonical_lrat.py",
    "prototype/based_ring_canonical_release_candidate.py",
    "prototype/based_ring_canonical_sat.py",
    "prototype/based_ring_canonicalization_integration.py",
    "prototype/canonical_identity.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/jl/Manifest.toml",
    "prototype/jl/Project.toml",
    "prototype/jl/based_ring_canonical_lrat_replay.jl",
    "prototype/jl/src/BasedRingCanonicalIntegration.jl",
    "prototype/jl/src/BasedRingCanonicalLRAT.jl",
    "prototype/jl/src/BasedRingCanonicalSAT.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/kb_identity_v2.py",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/based_ring_canonical_evidence_package_v1_candidate.schema.json",
    "prototype/schemas/based_ring_canonicalization_certificate_v2_proposal.schema.json",
    "prototype/spine_origin.py",
    "prototype/toolchains/sat_evidence_toolchain_v1.json",
    "prototype/verify_based_ring.py",
    "requirements.txt",
)

_PACKAGE_PROFILE = {
    "object_kind": "atlas_evidence_package_manifest",
    "identity_profile": (
        "based-ring-canonicalization-evidence-package-body@v1"),
    "equivalence_ruleset": (
        "exact-role-closed-content-addressed-package-body-equality@v1"),
}
_N_VALIDITY_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": "n-based-ring-validity-proposition-body@v2",
    "equivalence_ruleset": (
        "exact-n-presentation-validity-replay-body-equality@v2"),
}
_CANONICAL_PROFILE = {
    "object_kind": "atlas_canonicalization_proposition",
    "identity_profile": (
        "based-ring-canonical-identity-proposition-body@v1"),
    "equivalence_ruleset": (
        "exact-logical-n-canonical-payload-route-evidence-body-equality@v1"),
}
_CONTEXT_PROFILE = {
    "object_kind": "atlas_equivalence_context",
    "identity_profile": "based-ring-equivalence-context-body@v1",
    "equivalence_ruleset": (
        "exact-canonical-pullback-and-complete-automorphism-action-body-"
        "equality@v1"),
}
_EVIDENCE_RESULT_PROFILE = {
    "object_kind": "scientific_evidence_replay_result",
    "identity_profile": "scientific-evidence-replay-result-body@v1",
    "equivalence_ruleset": "exact-evidence-replay-result-body-equality@v1",
}

_IDENTITY_REGISTRY = IDENTITIES.open_default_current_identity_registry()
_PROFILE_SELECTORS = (
        _PACKAGE_PROFILE,
        _N_VALIDITY_PROFILE,
        _CANONICAL_PROFILE,
        _CONTEXT_PROFILE,
        _EVIDENCE_RESULT_PROFILE,
    )
_PROFILE_ENTRIES = {
    selector["identity_profile"]:
        _IDENTITY_REGISTRY.resolve_profile(selector)
    for selector in _PROFILE_SELECTORS
}


class ReleaseCandidateEvidenceRejected(ValueError):
    """A completed release-candidate evidence validator rejected evidence."""


class ReleaseCandidateUnresolved(RuntimeError):
    """A component could not complete and issued no scientific verdict."""


class ReleaseCandidateDisagreement(RuntimeError):
    """Independent completed components disagree and admission must stop."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _e3_dependency_digest():
    if (
            tuple(sorted(E3_COMPONENT_SOURCE_PATHS)) !=
                E3_COMPONENT_SOURCE_PATHS or
            len(set(E3_COMPONENT_SOURCE_PATHS)) !=
                len(E3_COMPONENT_SOURCE_PATHS)):
        raise ReleaseCandidateUnresolved(
            "E3 direct component source inventory is not canonical")
    rows = []
    root = os.path.realpath(_REPO)
    for relative in E3_COMPONENT_SOURCE_PATHS:
        candidate = os.path.join(root, relative)
        path = os.path.realpath(candidate)
        if (
                os.path.commonpath((root, path)) != root or
                not os.path.isfile(path) or os.path.islink(candidate)):
            raise ReleaseCandidateUnresolved(
                "E3 direct component source closure is unavailable")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise ReleaseCandidateUnresolved(
                "E3 direct component source closure is unavailable") from exc
        rows.append({"path": relative, "sha256": _sha256(raw)})
    return _sha256(CI.canonical_bytes(rows))


def build_e3_component_binding():
    """Bind the E3 result to its direct exact implementation closure."""
    payload = {
        "schema": E3_COMPONENT_BINDING_SCHEMA,
        "role": E3_COMPONENT_ROLE,
        "scope": E3_COMPONENT_SCOPE,
        "component_profile": E3_COMPONENT_PROFILE,
        "entrypoint": {
            "module": "based_ring_canonical_release_candidate",
            "callable": "replay_e3_evidence",
        },
        "dependency_paths": list(E3_COMPONENT_SOURCE_PATHS),
        "dependency_sha256": _e3_dependency_digest(),
        "callbacks_activated": True,
        "released_authority": False,
        "product_authority": False,
    }
    return CI.mint_identity(
        E3_COMPONENT_BINDING_DOMAIN, E3_COMPONENT_BINDING_NAMESPACE, payload)


def validate_e3_component_binding(binding):
    try:
        CI.validate_identity(
            binding, expected_domain=E3_COMPONENT_BINDING_DOMAIN,
            expected_namespace=E3_COMPONENT_BINDING_NAMESPACE)
        expected = build_e3_component_binding()
        if (
                binding["id"] != expected["id"] or
                not CI.compare_identity_for_write(binding, expected)):
            raise ValueError("E3 direct component identity changed")
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("E3 direct component binding is invalid") from exc
    return binding


def _profile_entry(profile):
    return _PROFILE_ENTRIES[profile["identity_profile"]]


def _mint(profile, payload):
    entry = _profile_entry(profile)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_profile_identity(profile, identity):
    entry = _profile_entry(profile)
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("candidate identity differs from its bound profile")
    return identity


def _identity_reference(identity):
    return {
        "schema": "canonical-identity-reference@v1",
        "id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _same_identity(left, right, label):
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError(label + " identities differ")


def _member_index(manifest):
    PACKAGE.validate_manifest(manifest)
    return {
        row["role"]: row
        for row in manifest["package_identity"]["payload"]["members"]
    }


def _validate_package_profile(manifest):
    PACKAGE.validate_manifest(manifest)
    identity = manifest["package_identity"]
    _validate_profile_identity(_PACKAGE_PROFILE, identity)
    expected = _mint(_PACKAGE_PROFILE, identity["payload"])
    _same_identity(identity, expected, "package-profile")
    return manifest


def locate_package(manifest, package_root):
    """Complete the content locator without persisting a machine path."""
    _validate_package_profile(manifest)
    try:
        members = PACKAGE.validate_package_members(manifest, package_root)
    except PACKAGE.PackageEvidenceRejected as exc:
        raise ReleaseCandidateEvidenceRejected(
            "closed package locator rejected a declared member") from exc
    except PACKAGE.PackageLocatorUnresolved as exc:
        raise ReleaseCandidateUnresolved(
            "closed package locator could not complete") from exc
    return {
        "schema": LOCATION_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "evidence_package": _copy_exact(manifest["package_identity"]),
        "verified_members": members,
        "all_declared_members_stream_verified": True,
        "operational_root_persisted": False,
        "evidence_replayed": False,
        "released_authority": False,
        "product_authority": False,
    }


def validate_location_receipt(location, manifest):
    _validate_package_profile(manifest)
    if not isinstance(location, dict) or set(location) != {
            "schema", "authority", "evidence_package",
            "verified_members", "all_declared_members_stream_verified",
            "operational_root_persisted", "evidence_replayed",
            "released_authority", "product_authority"}:
        raise ValueError("invalid package-location receipt")
    _same_identity(
        location["evidence_package"], manifest["package_identity"],
        "located package")
    expected_members = manifest["package_identity"]["payload"]["members"]
    if (
            location["schema"] != LOCATION_SCHEMA or
            location["authority"] != CANDIDATE_AUTHORITY or
            location["verified_members"] != expected_members or
            location["all_declared_members_stream_verified"] is not True or
            location["operational_root_persisted"] is not False or
            location["evidence_replayed"] is not False or
            location["released_authority"] is not False or
            location["product_authority"] is not False):
        raise ValueError("package-location receipt crossed its boundary")
    return location


def _load_certificate_schema():
    with open(_CERTIFICATE_SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _structural_certificate(raw):
    try:
        text = raw.decode("utf-8")
        certificate = CI.loads_exact_json(text)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ReleaseCandidateEvidenceRejected(
            "certificate member is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(certificate) != raw:
        raise ReleaseCandidateEvidenceRejected(
            "certificate member is not canonical exact JSON bytes")
    schema = _load_certificate_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    try:
        jsonschema.validate(certificate, schema)
    except jsonschema.ValidationError as exc:
        raise ReleaseCandidateEvidenceRejected(
            "certificate member violates its immutable shape") from exc
    return certificate


def _certificate_member_bindings(certificate):
    return {
        "lex_minimality_cnf": certificate["statements"][
            "strictly_smaller_relabeling_does_not_exist"]["cnf"],
        "lex_minimality_lrat": certificate["statements"][
            "strictly_smaller_relabeling_does_not_exist"]["proof"],
        "minimizer_completeness_cnf": certificate["statements"][
            "unlisted_minimizer_does_not_exist"]["cnf"],
        "minimizer_completeness_lrat": certificate["statements"][
            "unlisted_minimizer_does_not_exist"]["proof"],
    }


def _crosscheck_certificate_package(raw, certificate, manifest):
    members = _member_index(manifest)
    certificate_member = members["canonicalization_certificate"]
    if (
            certificate_member["sha256"] != _sha256(raw) or
            certificate_member["byte_count"] != len(raw)):
        raise ReleaseCandidateEvidenceRejected(
            "certificate bytes differ from the package binding")
    for role, binding in _certificate_member_bindings(certificate).items():
        member = members[role]
        if (
                binding["name"] != member["logical_name"] or
                binding["format"] != member["encoding_profile"] or
                binding["sha256"] != member["sha256"] or
                binding["byte_count"] != member["byte_count"]):
            raise ReleaseCandidateEvidenceRejected(
                "certificate statement differs from package-member binding")


def parse_package(location, manifest, package_root):
    """Parse the canonical certificate without replaying its propositions."""
    validate_location_receipt(location, manifest)
    try:
        with PACKAGE.open_verified_member(
                manifest, package_root,
                "canonicalization_certificate") as handle:
            raw = handle.read()
    except PACKAGE.PackageEvidenceRejected as exc:
        raise ReleaseCandidateEvidenceRejected(
            "certificate member failed package verification") from exc
    except PACKAGE.PackageLocatorUnresolved as exc:
        raise ReleaseCandidateUnresolved(
            "certificate member is operationally unavailable") from exc
    certificate = _structural_certificate(raw)
    _crosscheck_certificate_package(raw, certificate, manifest)
    return {
        "schema": PARSED_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "evidence_package": _copy_exact(manifest["package_identity"]),
        "certificate": certificate,
        "certificate_sha256": _sha256(raw),
        "shape_validated": True,
        "statement_member_bindings_validated": True,
        "evidence_replayed": False,
        "released_authority": False,
        "product_authority": False,
    }


def validate_parsed_package(parsed, manifest):
    _validate_package_profile(manifest)
    if not isinstance(parsed, dict) or set(parsed) != {
            "schema", "authority", "evidence_package", "certificate",
            "certificate_sha256", "shape_validated",
            "statement_member_bindings_validated", "evidence_replayed",
            "released_authority", "product_authority"}:
        raise ValueError("invalid parsed-package receipt")
    _same_identity(
        parsed["evidence_package"], manifest["package_identity"],
        "parsed package")
    raw = CI.canonical_bytes(parsed["certificate"])
    certificate = _structural_certificate(raw)
    _crosscheck_certificate_package(raw, certificate, manifest)
    if (
            parsed["schema"] != PARSED_SCHEMA or
            parsed["authority"] != CANDIDATE_AUTHORITY or
            parsed["certificate_sha256"] != _sha256(raw) or
            parsed["shape_validated"] is not True or
            parsed["statement_member_bindings_validated"] is not True or
            parsed["evidence_replayed"] is not False or
            parsed["released_authority"] is not False or
            parsed["product_authority"] is not False):
        raise ValueError("parsed-package receipt crossed its boundary")
    return parsed


def _run_julia_replay(certificate_path, package_root, julia_bin, julia_project):
    executable = os.fspath(julia_bin)
    project = os.fspath(julia_project)
    if (
            not os.path.isabs(executable) or
            not os.path.isfile(executable) or
            not os.access(executable, os.X_OK) or
            not os.path.isabs(project) or not os.path.isdir(project)):
        raise ReleaseCandidateUnresolved(
            "independent Julia replay runtime is unavailable")
    try:
        completed = subprocess.run(
            [
                executable,
                "--project=" + project,
                _JULIA_REPLAY_PATH,
                certificate_path,
                os.fspath(package_root),
            ],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise ReleaseCandidateUnresolved(
            "independent Julia replay could not start") from exc
    if completed.returncode != 0:
        raise ReleaseCandidateUnresolved(
            "independent Julia replay did not complete; no verdict follows")
    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    if not lines:
        raise ReleaseCandidateUnresolved(
            "independent Julia replay emitted no structured result")
    try:
        result = CI.loads_exact_json(lines[-1])
    except (TypeError, ValueError) as exc:
        raise ReleaseCandidateUnresolved(
            "independent Julia replay result is not exact JSON") from exc
    required = {
        "schema", "certificate_replayed", "canonical_payload_sha256",
        "lex_minimality_lrat_replayed",
        "minimizer_completeness_lrat_replayed", "automorphism_order",
        "legacy_primary_selector",
        "legacy_primary_target_to_source_labels",
        "automorphism_representation",
        "canonical_label_image_permutations",
        "assurance_level_3_route_still_requires_reference_replay",
    }
    if (
            not isinstance(result, dict) or set(result) != required or
            result["schema"] !=
                "based-ring-canonicalization-certificate-replay@proposal-v2" or
            result["certificate_replayed"] is not True or
            result["lex_minimality_lrat_replayed"] is not True or
            result["minimizer_completeness_lrat_replayed"] is not True or
            result[
                "assurance_level_3_route_still_requires_reference_replay"]
                is not True):
        raise ReleaseCandidateUnresolved(
            "independent Julia replay result violates its contract")
    return result


def _run_reference_replays(package_root, reference_checker):
    executable = os.fspath(reference_checker)
    if (
            not os.path.isabs(executable) or
            not os.path.isfile(executable) or
            not os.access(executable, os.X_OK)):
        raise ReleaseCandidateUnresolved(
            "source-pinned LRAT reference checker is unavailable")
    results = []
    for statement, stem in (
            ("strictly_smaller_relabeling_does_not_exist", "lex-minimality"),
            ("unlisted_minimizer_does_not_exist",
             "minimizer-completeness")):
        try:
            completed = subprocess.run(
                [
                    executable,
                    os.path.join(package_root, stem + ".cnf"),
                    os.path.join(package_root, stem + ".lrat"),
                ],
                text=True,
                capture_output=True,
                check=False,
            )
        except OSError as exc:
            raise ReleaseCandidateUnresolved(
                "LRAT reference replay could not start") from exc
        transcript = completed.stdout + completed.stderr
        if (
                completed.returncode not in {0, 20} or
                "VERIFIED" not in transcript):
            raise ReleaseCandidateUnresolved(
                "LRAT reference replay did not complete; no verdict follows")
        results.append({
            "statement": statement,
            "checker_profile": (
                "source-pinned-lrat-trim-development-reference@v1"),
            "completed": True,
            "returncode": completed.returncode,
            "checker_alone_is_authority": False,
        })
    return results


def _problem_and_context(certificate):
    source = certificate["source_presentation"]
    problem = SAT.prepare_problem(
        source["labels"], source["unit"], source["N"])
    primary = INTEGRATION._decode_label_mapping(
        problem, certificate["primary_target_to_source_labels"])
    minimizers = tuple(
        INTEGRATION._decode_label_mapping(problem, mapping)
        for mapping in certificate[
            "complete_minimizer_target_to_source_labels"])
    payload, minimizers = INTEGRATION._normalize_witnesses(
        problem,
        certificate["canonical_payload"]["canonical_cell_vector"],
        primary,
        minimizers,
        expected_payload=certificate["canonical_payload"],
    )
    context = INTEGRATION.normalized_equivalence_context_fields(
        problem, payload, minimizers)
    return problem, payload, minimizers, context


def replay_e3_evidence(
        parsed, manifest, package_root, *, julia_bin, julia_project,
        reference_checker):
    """Run Python, independent Julia, and reference replay with no timeout."""
    validate_parsed_package(parsed, manifest)
    evidence_replayer_component_binding = build_e3_component_binding()
    try:
        PACKAGE.validate_package_members(manifest, package_root)
        certificate = LRAT.validate_certificate_bundle(
            parsed["certificate"], package_root)
    except (
            PACKAGE.PackageEvidenceRejected,
            LRAT.LratEvidenceRejected) as exc:
        raise ReleaseCandidateEvidenceRejected(
            "completed Python/package validator rejected E3 evidence") \
            from exc
    except PACKAGE.PackageLocatorUnresolved as exc:
        raise ReleaseCandidateUnresolved(
            "E3 evidence package is operationally unavailable") from exc

    _problem, canonical_payload, minimizers, context = _problem_and_context(
        certificate)
    certificate_path = os.path.join(
        os.fspath(package_root), "certificate.json")
    julia = _run_julia_replay(
        certificate_path, package_root, julia_bin, julia_project)
    expected_julia_context = {
        "selector": julia["legacy_primary_selector"],
        "canonical_to_source_labels":
            julia["legacy_primary_target_to_source_labels"],
        "automorphism_representation":
            julia["automorphism_representation"],
        "canonical_label_image_permutations":
            julia["canonical_label_image_permutations"],
    }
    if (
            julia["canonical_payload_sha256"] !=
                certificate["canonical_payload_sha256"] or
            julia["automorphism_order"] != len(minimizers) or
            CI.canonical_bytes(expected_julia_context) !=
                CI.canonical_bytes(context)):
        raise ReleaseCandidateDisagreement(
            "Python and independent Julia canonical results disagree")
    references = _run_reference_replays(package_root, reference_checker)
    try:
        PACKAGE.validate_package_members(manifest, package_root)
    except PACKAGE.PackageEvidenceRejected as exc:
        raise ReleaseCandidateEvidenceRejected(
            "E3 package changed across independent replay") from exc
    except PACKAGE.PackageLocatorUnresolved as exc:
        raise ReleaseCandidateUnresolved(
            "E3 package stability could not be established") from exc

    toolchain_raw = open(_TOOLCHAIN_PATH, "rb").read()
    payload = {
        "schema": E3_REPLAY_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "assurance_profile": E3_PROFILE,
        "assurance_level": 3,
        "evidence_package": _copy_exact(manifest["package_identity"]),
        "evidence_replayer_component": _copy_exact(
            evidence_replayer_component_binding),
        "certificate_sha256": parsed["certificate_sha256"],
        "source_presentation_sha256": certificate[
            "source_presentation_sha256"],
        "canonical_payload_sha256": certificate[
            "canonical_payload_sha256"],
        "canonical_payload": _copy_exact(canonical_payload),
        "normalized_equivalence_context": _copy_exact(context),
        "python_full_reconstruction_and_replay": {
            "profile": "python-lrat-full-reconstruction@candidate-v1",
            "completed": True,
            "both_propositions_replayed": True,
        },
        "julia_full_reconstruction_and_replay": {
            "profile": "julia-lrat-independent-reconstruction@candidate-v1",
            "completed": True,
            "both_propositions_replayed": True,
            "normalized_result_agrees": True,
        },
        "third_party_reference_replays": references,
        "toolchain_manifest_sha256": _sha256(toolchain_raw),
        "all_required_replays_completed": True,
        "solver_or_producer_return_is_authority": False,
        "reference_checker_alone_is_authority": False,
        "runtime_paths_in_identity": False,
        "released_authority": False,
        "product_authority": False,
    }
    return _mint(_EVIDENCE_RESULT_PROFILE, payload)


def validate_e3_result(result, parsed, manifest):
    _validate_profile_identity(_EVIDENCE_RESULT_PROFILE, result)
    validate_parsed_package(parsed, manifest)
    evidence_replayer_component_binding = build_e3_component_binding()
    validate_e3_component_binding(evidence_replayer_component_binding)
    payload = result["payload"]
    required = {
        "schema", "authority", "assurance_profile", "assurance_level",
        "evidence_package", "evidence_replayer_component",
        "certificate_sha256", "source_presentation_sha256",
        "canonical_payload_sha256", "canonical_payload",
        "normalized_equivalence_context",
        "python_full_reconstruction_and_replay",
        "julia_full_reconstruction_and_replay",
        "third_party_reference_replays", "toolchain_manifest_sha256",
        "all_required_replays_completed",
        "solver_or_producer_return_is_authority",
        "reference_checker_alone_is_authority", "runtime_paths_in_identity",
        "released_authority", "product_authority",
    }
    if not isinstance(payload, dict) or set(payload) != required:
        raise ValueError("invalid E3 replay-result body")
    _same_identity(
        payload["evidence_package"], manifest["package_identity"],
        "E3 package")
    _same_identity(
        payload["evidence_replayer_component"],
        evidence_replayer_component_binding, "E3 component")
    certificate = parsed["certificate"]
    _problem, canonical, _minimizers, context = _problem_and_context(
        certificate)
    toolchain_raw = open(_TOOLCHAIN_PATH, "rb").read()
    if (
            payload["schema"] != E3_REPLAY_SCHEMA or
            payload["authority"] != CANDIDATE_AUTHORITY or
            payload["assurance_profile"] != E3_PROFILE or
            payload["assurance_level"] != 3 or
            payload["certificate_sha256"] != parsed["certificate_sha256"] or
            payload["source_presentation_sha256"] !=
                certificate["source_presentation_sha256"] or
            payload["canonical_payload_sha256"] !=
                certificate["canonical_payload_sha256"] or
            CI.canonical_bytes(payload["canonical_payload"]) !=
                CI.canonical_bytes(canonical) or
            CI.canonical_bytes(payload["normalized_equivalence_context"]) !=
                CI.canonical_bytes(context) or
            payload["python_full_reconstruction_and_replay"].get(
                "completed") is not True or
            payload["julia_full_reconstruction_and_replay"].get(
                "completed") is not True or
            len(payload["third_party_reference_replays"]) != 2 or
            any(row.get("completed") is not True
                for row in payload["third_party_reference_replays"]) or
            payload["toolchain_manifest_sha256"] != _sha256(toolchain_raw) or
            payload["all_required_replays_completed"] is not True or
            payload["solver_or_producer_return_is_authority"] is not False or
            payload["reference_checker_alone_is_authority"] is not False or
            payload["runtime_paths_in_identity"] is not False or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False):
        raise ValueError("E3 replay result crossed its candidate boundary")
    return result


def build_n_validity_proposition(logical_identity):
    proposal = INTEGRATION.build_n_validity_admission(logical_identity)
    INTEGRATION.replay_n_validity_admission(proposal)
    source = proposal["payload"]
    payload = {
        "schema": N_VALIDITY_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "logical_presentation": _copy_exact(source["logical_presentation"]),
        "profile": source["profile"],
        "ordinary_replay": _copy_exact(source["ordinary_replay"]),
        "independent_replay": _copy_exact(source["independent_replay"]),
        "outcome": source["outcome"],
        "semantic_subject_present": False,
        "canonicalization_premise_present": False,
        "released_authority": False,
        "product_authority": False,
    }
    return _mint(_N_VALIDITY_PROFILE, payload)


def validate_n_validity_proposition(identity):
    _validate_profile_identity(_N_VALIDITY_PROFILE, identity)
    payload = identity["payload"]
    if not isinstance(payload, dict) or "logical_presentation" not in payload:
        raise ValueError("invalid N-validity-v2 proposition")
    expected = build_n_validity_proposition(payload["logical_presentation"])
    _same_identity(identity, expected, "N-validity-v2")
    if (
            payload["semantic_subject_present"] is not False or
            payload["canonicalization_premise_present"] is not False):
        raise ValueError("N-validity-v2 reacquired canonicalization or subject")
    return identity


def _certificate_matches_logical(logical_identity, certificate):
    N_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    logical_problem, _rows = INTEGRATION._logical_problem(logical_identity)
    certificate_problem = SAT.prepare_problem(
        certificate["source_presentation"]["labels"],
        certificate["source_presentation"]["unit"],
        certificate["source_presentation"]["N"],
    )
    if (
            logical_problem.labels != certificate_problem.labels or
            logical_problem.unit_index != certificate_problem.unit_index or
            logical_problem.dual != certificate_problem.dual or
            dict(logical_problem.coefficient_map) !=
                dict(certificate_problem.coefficient_map)):
        raise ReleaseCandidateEvidenceRejected(
            "certificate does not bind the requested complete logical N")
    return certificate_problem


def build_canonical_proposition(
        logical_identity, parsed, e3_result, manifest):
    validate_e3_result(e3_result, parsed, manifest)
    certificate = parsed["certificate"]
    _certificate_matches_logical(logical_identity, certificate)
    _problem, canonical, _minimizers, _context = _problem_and_context(
        certificate)
    payload = {
        "schema": CANONICAL_PROPOSITION_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "logical_presentation": _copy_exact(logical_identity),
        "canonical_payload": _copy_exact(canonical),
        "canonicalization_ruleset": SAT.RULESET,
        "route": E3_ROUTE,
        "evidence_package": _copy_exact(manifest["package_identity"]),
        "evidence_replay_result": _copy_exact(e3_result),
        "automorphism_order_established": True,
        "equivalence_context_required_for_n_subject": False,
        "released_authority": False,
        "product_authority": False,
    }
    return _mint(_CANONICAL_PROFILE, payload)


def validate_canonical_proposition(identity, parsed, e3_result, manifest):
    _validate_profile_identity(_CANONICAL_PROFILE, identity)
    payload = identity["payload"]
    if not isinstance(payload, dict) or "logical_presentation" not in payload:
        raise ValueError("invalid canonicalization proposition")
    expected = build_canonical_proposition(
        payload["logical_presentation"], parsed, e3_result, manifest)
    _same_identity(identity, expected, "canonicalization proposition")
    if (
            payload["automorphism_order_established"] is not True or
            payload["equivalence_context_required_for_n_subject"] is not
                False):
        raise ValueError("canonicalization proposition crossed claim scope")
    return identity


def build_equivalence_context(
        canonical_proposition, parsed, e3_result, manifest):
    validate_canonical_proposition(
        canonical_proposition, parsed, e3_result, manifest)
    context = e3_result["payload"]["normalized_equivalence_context"]
    payload = {
        "schema": EQUIVALENCE_CONTEXT_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "logical_presentation": _copy_exact(
            canonical_proposition["payload"]["logical_presentation"]),
        "canonical_proposition": _copy_exact(canonical_proposition),
        "canonical_payload": _copy_exact(
            canonical_proposition["payload"]["canonical_payload"]),
        **_copy_exact(context),
        "evidence_package": _copy_exact(manifest["package_identity"]),
        "evidence_replay_result": _copy_exact(e3_result),
        "required_for_n_subject": False,
        "required_for_complete_f_or_fr_quotient": True,
        "released_authority": False,
        "product_authority": False,
    }
    return _mint(_CONTEXT_PROFILE, payload)


def validate_equivalence_context(
        identity, canonical_proposition, parsed, e3_result, manifest):
    _validate_profile_identity(_CONTEXT_PROFILE, identity)
    expected = build_equivalence_context(
        canonical_proposition, parsed, e3_result, manifest)
    _same_identity(identity, expected, "based-ring equivalence context")
    payload = identity["payload"]
    if (
            payload["required_for_n_subject"] is not False or
            payload["required_for_complete_f_or_fr_quotient"] is not True):
        raise ValueError("equivalence context crossed its claim boundary")
    return identity


def resolve_based_ring_subject(
        n_validity, canonical_proposition, *, parsed, e3_result, manifest):
    """Resolve the unchanged subject without consuming the stronger context."""
    validate_n_validity_proposition(n_validity)
    validate_canonical_proposition(
        canonical_proposition, parsed, e3_result, manifest)
    n_payload = n_validity["payload"]
    canonical_payload = canonical_proposition["payload"]
    if n_payload["outcome"] != "PROVED_VALID":
        raise ValueError("proved-invalid N has no based-ring subject")
    _same_identity(
        n_payload["logical_presentation"],
        canonical_payload["logical_presentation"],
        "subject-resolution logical N")
    subject = CI.mint_identity(
        K2.BASED_RING_DOMAIN, "BR",
        canonical_payload["canonical_payload"])
    K2.validate_based_ring_identity(subject)
    return {
        "schema": SUBJECT_RESOLUTION_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "n_validity_proposition": _copy_exact(n_validity),
        "canonical_proposition": _copy_exact(canonical_proposition),
        "based_ring_subject": subject,
        "equivalence_context_consumed": False,
        "released_authority": False,
        "product_authority": False,
    }


def validate_subject_resolution(receipt, *, parsed, e3_result, manifest):
    if not isinstance(receipt, dict) or set(receipt) != {
            "schema", "authority", "n_validity_proposition",
            "canonical_proposition", "based_ring_subject",
            "equivalence_context_consumed", "released_authority",
            "product_authority"}:
        raise ValueError("invalid based-ring subject-resolution receipt")
    expected = resolve_based_ring_subject(
        receipt["n_validity_proposition"],
        receipt["canonical_proposition"],
        parsed=parsed,
        e3_result=e3_result,
        manifest=manifest)
    if receipt != expected:
        raise ValueError("based-ring subject resolution does not replay")
    return receipt


def validate_proposition(identity, *, scope, **inputs):
    """Scoped proposition-validator component entrypoint."""
    if scope == "n_based_ring_validity_v2":
        if inputs:
            raise ValueError("N-validity scope received unrelated inputs")
        return validate_n_validity_proposition(identity)
    if scope == "based_ring_canonical_identity":
        return validate_canonical_proposition(identity, **inputs)
    raise ValueError("proposition validator does not support this scope")


def validate_subject_and_parent(value, *, scope, **inputs):
    """Scoped subject-resolution component entrypoint."""
    if scope != "based_ring_subject_from_validity_and_canonical":
        raise ValueError("subject validator does not support this scope")
    return validate_subject_resolution(value, **inputs)


def validate_additional_artifact_relation(
        identity, *, scope, canonical_proposition, parsed, e3_result,
        manifest):
    """Require the exact context before complete F or joint F/R quotienting."""
    if scope != "based_ring_equivalence_context_for_f_or_fr":
        raise ValueError("relation validator does not support this scope")
    return validate_equivalence_context(
        identity, canonical_proposition, parsed, e3_result, manifest)
