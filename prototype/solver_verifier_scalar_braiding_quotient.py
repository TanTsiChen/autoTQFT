"""Global joint F/R quotient over fully covered scalar braiding families.

The executor consumes a frozen family of positive dependent braided-child
receipts and one positive per-F R-family C8 receipt for every parent.  It then
freshly replays only the complete joint ``Aut(N) semidirect Gauge`` relation.
Every raw F/R presentation remains in the quotient evidence; no category
identity, admission, writer action, or product row is created here.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_scalar_braiding_coverage as COVERAGE
import solver_verifier_solution_domain as DOMAIN
import theory_candidate as CANDIDATE


CANDIDATE_SCHEMA = (
    "scientific-scalar-braiding-quotient-candidate@v1-candidate")
CANDIDATE_AUTHORITY = (
    "untrusted_scalar_braiding_global_joint_quotient_candidate_no_verdict_no_identity_no_writer")
CANDIDATE_CANONICALIZER = "autotqft-exact-json@v1"
CANDIDATE_DIGEST_ALGORITHM = "sha256"
QUOTIENT_RULESET = (
    "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R")
EQUIVALENCE_PROFILE = "joint-fr-equivalence@v1"

KERNEL_SCHEMA = (
    "scientific-scalar-braiding-global-quotient-kernel@v1-candidate")
KERNEL_SCOPE = (
    "covered_scalar_fr_family_global_joint_presentation_quotient_no_identity_no_writer")
IMPLEMENTATION_SCHEMA = (
    "scientific-scalar-braiding-global-quotient-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_scalar_braiding_global_joint_quotient_no_identity_no_writer")
PROPOSITION_PROFILE = (
    "exact-scalar-braiding-global-joint-presentation-quotient@v1")
VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-scalar-joint-autn-gauge-global-quotient-replay@v1")

_OUTCOMES = {"PROVED", "UNRESOLVED", "IMPLEMENTATION_FAILURE"}
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_scalar_braiding_quotient_candidate_v1_candidate.schema.json")

_COMPONENT_FILES = (
    "prototype/solver_verifier_scalar_braiding_quotient.py",
    "prototype/schemas/scientific_scalar_braiding_quotient_candidate_v1_candidate.schema.json",
    "prototype/solver_verifier_scalar_braiding_coverage.py",
    "prototype/schemas/scientific_scalar_braiding_coverage_candidate_v1_candidate.schema.json",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_solution_domain_family_input_v1_candidate.schema.json",
    "prototype/solver_verifier_frozen_family.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_scalar_braiding_quotient_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/GaugeClasses.jl",
)
_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and
    relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})


class ScalarBraidingQuotientRejected(ValueError):
    """The family, coverage dependencies, or quotient candidate is invalid."""


class ScalarBraidingQuotientUnavailable(RuntimeError):
    """The pinned exact joint-quotient runtime is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _candidate_id(body):
    return "scalar-braiding-quotient-candidate-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-scalar-braiding-quotient-candidate@v1",
            CANDIDATE_SCHEMA,
            body,
        ]))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise ScalarBraidingQuotientRejected(label + " bytes are not frozen")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarBraidingQuotientRejected(
            label + " reference is invalid") from exc
    if reference != expected:
        raise ScalarBraidingQuotientRejected(
            label + " bytes differ from their artifact reference")


def _input_reference(resolved_input):
    document = resolved_input.document
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["input_id"], DOMAIN.SCHEMA, raw), raw


def _receipt_references(receipt):
    body = receipt["body"]
    references = [
        body["subject"], body["runtime_contract"], body["implementation"],
        *body["component_closure"],
    ]
    for row in body["execution_trace"]:
        references.extend(row["evidence_artifacts"])
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarBraidingQuotientRejected(
                "coverage receipt has an unequal artifact collision")
        unique[artifact_id] = reference
    return tuple(unique.values())


def _validate_coverage_group(group, group_index):
    if not isinstance(group, dict) or set(group) != {
            "resolved_input", "coverage_execution"}:
        raise ScalarBraidingQuotientRejected(
            "joint quotient coverage group has the wrong capability fields")
    resolved_input = group["resolved_input"]
    execution = group["coverage_execution"]
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainFamilyInput):
        raise ScalarBraidingQuotientRejected(
            "joint quotient group lacks a resolved R-family input")
    if not isinstance(execution, COVERAGE.ScalarBraidingCoverageExecution):
        raise ScalarBraidingQuotientRejected(
            "joint quotient group lacks a scalar-braiding C8 capability")
    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise ScalarBraidingQuotientRejected(
            "joint quotient coverage receipt is invalid") from exc
    input_reference, _input_raw = _input_reference(resolved_input)
    receipt_body = receipt["body"]
    if (
            receipt_body["verification_scope"] !=
            "declared_solution_family" or
            receipt_body["proposition_profile"] !=
            COVERAGE.PROPOSITION_PROFILE or
            receipt_body["subject"] != input_reference or
            receipt_body["outcome"] != "PROVED"):
        raise ScalarBraidingQuotientRejected(
            "joint quotient requires the exact positive per-F R-family C8 receipt")
    receipt_reference = CONTRACT.document_reference(receipt)
    receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    _artifact_bytes_match(
        receipt_reference, receipt_raw, "R-family coverage receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarBraidingQuotientRejected(
                "coverage execution omits receipt evidence") from exc
        _artifact_bytes_match(
            reference, raw, "R-family coverage receipt evidence")

    input_body = resolved_input.document["body"]
    candidate_ref = input_body["coverage_certificate_candidate"]
    candidate_raw = resolved_input.artifact_bytes(candidate_ref["artifact_id"])
    coverage_candidate = (
        COVERAGE.loads_exact_scalar_braiding_coverage_candidate(candidate_raw))
    candidate_body = coverage_candidate["body"]
    parent_subject = candidate_body["fusion_parent_subject"]
    parent_receipt = candidate_body["fusion_parent_receipt"]
    dispositions = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in input_body["proposal_dispositions"]}
    pairs = []
    member_ids = []
    for local_index, row in enumerate(
            candidate_body["proposal_bindings"], 1):
        proposal = row["proposal_artifact"]
        disposition = dispositions.get(proposal["artifact_id"])
        if (
                disposition is None or
                disposition["proposal_artifact"] != proposal or
                disposition["outcome"] != "PROVED"):
            raise ScalarBraidingQuotientRejected(
                "R-family coverage group differs from its child dispositions")
        pairs.append({
            "group_index": group_index,
            "local_solver_index": local_index,
            "fusion_parent_subject": _copy_exact(parent_subject),
            "proposal_artifact": _copy_exact(proposal),
            "child_receipt": _copy_exact(disposition["object_receipt"]),
        })
        member_ids.append(proposal["artifact_id"])
    expected_parents = sorted({
        parent_receipt["artifact_id"],
        *[row["child_receipt"]["artifact_id"] for row in pairs],
    })
    if receipt_body["parent_receipt_ids"] != expected_parents:
        raise ScalarBraidingQuotientRejected(
            "R-family coverage receipt dependency closure changed")
    portable = {
        "group_index": group_index,
        "fusion_parent_subject": _copy_exact(parent_subject),
        "fusion_parent_receipt": _copy_exact(parent_receipt),
        "solution_domain_input": input_reference,
        "coverage_receipt": receipt_reference,
        "member_subject_ids": member_ids,
    }
    return portable, pairs, resolved_input, execution


def _validated_groups(coverage_groups):
    if not isinstance(coverage_groups, (list, tuple)) or not coverage_groups:
        raise ScalarBraidingQuotientRejected(
            "joint quotient requires every per-F coverage capability")
    portable_groups = []
    pairs = []
    resolved = []
    parent_ids = set()
    member_ids = set()
    for index, group in enumerate(coverage_groups, 1):
        portable, local_pairs, resolved_input, execution = (
            _validate_coverage_group(group, index))
        parent_id = portable["fusion_parent_subject"]["artifact_id"]
        if parent_id in parent_ids:
            raise ScalarBraidingQuotientRejected(
                "one fusion parent has more than one R-family coverage group")
        parent_ids.add(parent_id)
        overlap = member_ids & set(portable["member_subject_ids"])
        if overlap:
            raise ScalarBraidingQuotientRejected(
                "one F/R pair belongs to more than one coverage group")
        member_ids.update(portable["member_subject_ids"])
        portable_groups.append(portable)
        pairs.extend(local_pairs)
        resolved.append((resolved_input, execution))
    for pair_index, pair in enumerate(pairs, 1):
        pair["pair_index"] = pair_index
    return portable_groups, pairs, resolved


def _validate_partition(rows, pair_count, label):
    if any(row != sorted(row) for row in rows):
        raise ScalarBraidingQuotientRejected(
            label + " members are not ordered")
    if rows != sorted(rows, key=lambda row: row[0]):
        raise ScalarBraidingQuotientRejected(
            label + " rows are not canonical")
    flattened = [member for row in rows for member in row]
    if sorted(flattened) != list(range(1, pair_count + 1)):
        raise ScalarBraidingQuotientRejected(
            label + " does not partition every raw F/R pair exactly once")


def validate_scalar_braiding_quotient_candidate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient structural contract failed") from exc
    if document["candidate_id"] != _candidate_id(document["body"]):
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient identity is stale")
    body = document["body"]
    if body["authority"] != CANDIDATE_AUTHORITY:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient authority changed")
    try:
        CONTRACT._validate_artifact_reference(body["braided_family"])
        for group in body["coverage_groups"]:
            for field in (
                    "fusion_parent_subject", "fusion_parent_receipt",
                    "solution_domain_input", "coverage_receipt"):
                CONTRACT._validate_artifact_reference(group[field])
        for pair in body["pair_bindings"]:
            for field in (
                    "fusion_parent_subject", "proposal_artifact",
                    "child_receipt"):
                CONTRACT._validate_artifact_reference(pair[field])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient has an invalid artifact reference") from exc
    if (
            body["braided_family"]["artifact_schema"] != FAMILY.SCHEMA or
            body["member_proposition_profile"] !=
            COVERAGE.MEMBER_PROPOSITION_PROFILE or
            body["equivalence_profile"] != EQUIVALENCE_PROFILE or
            body["quotient_ruleset"] != QUOTIENT_RULESET):
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient binds another proposition")
    groups = body["coverage_groups"]
    if [row["group_index"] for row in groups] != list(
            range(1, len(groups) + 1)):
        raise ScalarBraidingQuotientRejected(
            "coverage group indices are not consecutive")
    if len({
            row["fusion_parent_subject"]["artifact_id"]
            for row in groups}) != len(groups):
        raise ScalarBraidingQuotientRejected(
            "one fusion parent is repeated across coverage groups")
    pairs = body["pair_bindings"]
    if [row["pair_index"] for row in pairs] != list(
            range(1, len(pairs) + 1)):
        raise ScalarBraidingQuotientRejected(
            "joint pair indices are not consecutive")
    pair_ids = [row["proposal_artifact"]["artifact_id"] for row in pairs]
    if len(pair_ids) != len(set(pair_ids)):
        raise ScalarBraidingQuotientRejected(
            "joint quotient repeats an F/R presentation")
    by_group = {row["group_index"]: row for row in groups}
    observed_members = {index: [] for index in by_group}
    for pair in pairs:
        group = by_group.get(pair["group_index"])
        if group is None:
            raise ScalarBraidingQuotientRejected(
                "joint pair names an absent coverage group")
        observed_members[pair["group_index"]].append(
            pair["proposal_artifact"]["artifact_id"])
        if pair["fusion_parent_subject"] != group[
                "fusion_parent_subject"]:
            raise ScalarBraidingQuotientRejected(
                "joint pair names the wrong fusion parent")
    for group_index, group in by_group.items():
        local = [
            pair for pair in pairs if pair["group_index"] == group_index]
        if (
                [pair["local_solver_index"] for pair in local] !=
                list(range(1, len(local) + 1)) or
                observed_members[group_index] != group["member_subject_ids"]):
            raise ScalarBraidingQuotientRejected(
                "coverage group member order differs from pair bindings")

    claim = body["quotient_claim"]
    pair_count = len(pairs)
    classes = claim["gauge_classes"]
    orbits = claim["orbits"]
    _validate_partition(classes, pair_count, "joint gauge-class partition")
    _validate_partition(orbits, pair_count, "joint orbit partition")
    orbit_of = {
        member: orbit_index
        for orbit_index, orbit in enumerate(orbits, 1)
        for member in orbit}
    if any(len({orbit_of[member] for member in row}) != 1 for row in classes):
        raise ScalarBraidingQuotientRejected(
            "one joint gauge class crosses claimed Aut(N) orbits")
    automorphisms = claim["automorphisms"]
    label_counts = {len(row) for row in automorphisms}
    if len(label_counts) != 1:
        raise ScalarBraidingQuotientRejected(
            "claimed automorphisms use different label bases")
    expected_edges = [
        (class_index, automorphism_index)
        for class_index in range(1, len(classes) + 1)
        for automorphism_index in range(1, len(automorphisms) + 1)]
    actual_edges = [
        (row["source_class"], row["automorphism"])
        for row in claim["membership_witnesses"]]
    if actual_edges != expected_edges:
        raise ScalarBraidingQuotientRejected(
            "joint membership witnesses omit or repeat a class action")
    for row in claim["membership_witnesses"]:
        source_class = row["source_class"]
        target_class = row["target_class"]
        if not 1 <= target_class <= len(classes):
            raise ScalarBraidingQuotientRejected(
                "joint membership target class is out of range")
        if (
                row["source"] != classes[source_class - 1][0] or
                row["target"] != classes[target_class - 1][0]):
            raise ScalarBraidingQuotientRejected(
                "joint membership does not name canonical class representatives")
    if claim["route"] == "trivial" and (
            pair_count != 1 or classes != [[1]] or orbits != [[1]]):
        raise ScalarBraidingQuotientRejected(
            "trivial joint quotient is not the one-pair partition")
    return document


def loads_exact_scalar_braiding_quotient_candidate(raw_bytes):
    if not isinstance(raw_bytes, bytes):
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient requires frozen bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient bytes are invalid") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise ScalarBraidingQuotientRejected(
            "persisted scalar braiding quotient is not canonical")
    return validate_scalar_braiding_quotient_candidate(document)


def candidate_reference(candidate):
    validate_scalar_braiding_quotient_candidate(candidate)
    raw = CI.canonical_bytes(candidate)
    return CONTRACT.artifact_reference(
        candidate["candidate_id"], CANDIDATE_SCHEMA, raw)


def build_scalar_braiding_quotient_candidate(
        resolved_braided_family, coverage_groups, quotient_claim):
    """Freeze one untrusted joint quotient over complete per-F R covers."""
    if not isinstance(
            resolved_braided_family, FAMILY.ResolvedFrozenParentFamily):
        raise ScalarBraidingQuotientRejected(
            "joint quotient requires a resolved positive braided family")
    if resolved_braided_family.member_proposition_profile != (
            COVERAGE.MEMBER_PROPOSITION_PROFILE):
        raise ScalarBraidingQuotientRejected(
            "joint quotient family has another object proposition")
    portable_groups, pair_bindings, _resolved = _validated_groups(
        coverage_groups)
    family_ids = set(resolved_braided_family.member_ids)
    pair_ids = {
        row["proposal_artifact"]["artifact_id"] for row in pair_bindings}
    if family_ids != pair_ids:
        raise ScalarBraidingQuotientRejected(
            "global braided family differs from the union of per-F covers")
    presentation_profiles = {
        row["proposal_artifact"]["artifact_schema"] for row in pair_bindings}
    if len(presentation_profiles) != 1:
        raise ScalarBraidingQuotientRejected(
            "joint quotient pairs use multiple presentation profiles")
    if not isinstance(quotient_claim, dict) or (
            quotient_claim.get("certified") is not True or
            quotient_claim.get("equivalence") != QUOTIENT_RULESET or
            quotient_claim.get("gauge_action_ruleset") !=
            "equivalence@v1-joint-fr-gauge@2"):
        raise ScalarBraidingQuotientRejected(
            "joint quotient producer did not assert the selected exact ruleset")
    required = {
        "route", "gauge_classes", "orbits", "automorphisms",
        "membership_witnesses",
    }
    if not required.issubset(quotient_claim):
        raise ScalarBraidingQuotientRejected(
            "joint quotient producer omitted exact partition evidence")
    core_claim = {
        key: _copy_exact(quotient_claim[key]) for key in sorted(required)}
    body = {
        "authority": CANDIDATE_AUTHORITY,
        "braided_family": resolved_braided_family.manifest_reference(),
        "presentation_profile": next(iter(presentation_profiles)),
        "member_proposition_profile": COVERAGE.MEMBER_PROPOSITION_PROFILE,
        "equivalence_profile": EQUIVALENCE_PROFILE,
        "quotient_ruleset": QUOTIENT_RULESET,
        "coverage_groups": portable_groups,
        "pair_bindings": pair_bindings,
        "quotient_claim": core_claim,
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CANDIDATE_SCHEMA,
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "candidate_id": _candidate_id(body),
        "body": body,
    }
    return validate_scalar_braiding_quotient_candidate(document)


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-scalar-braiding-quotient-component@v1",
        relative,
        _sha256(raw),
    ]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or
                relative.endswith(".schema.json"))) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    return CONTRACT.artifact_reference(
        "scalar-braiding-quotient-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
    raw_by_file = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "fresh-exact-scalar-joint-fr-global-quotient@v1"),
        "fusion_parent_receipts_consumed": True,
        "braided_child_receipts_consumed": True,
        "per_parent_coverage_receipts_consumed": True,
        "object_validity_recomputed": False,
        "per_parent_coverage_recomputed": False,
        "pairwise_object_verification_invoked": False,
        "components": rows,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "exact_global_quotient_authority": True,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "scalar-braiding-global-quotient-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-scalar-braiding-global-quotient-implementation@v1",
            body,
        ])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure, raw_by_file


def _scrubbed_environment(environment, implementation_snapshot):
    clean = dict(os.environ if environment is None else environment)
    registry_raw = implementation_snapshot[
        "prototype/theory_boundary_registry.json"]
    registry = CANDIDATE._load_json_bytes(
        registry_raw, "theory boundary registry", allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls | {
            "KB_DIR"}:
        clean.pop(key, None)
    return clean


def _implementation_failure(detail):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "checks": {"process_result_available": False},
        "quotient": None,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "fusion_validity_recomputed": False,
        "braided_child_validity_recomputed": False,
        "per_parent_coverage_recomputed": False,
        "pairwise_object_verification_invoked": False,
        "exact_equivalence_relation_replayed": False,
        "global_quotient_replayed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _run_kernel(
        candidate_raw, pair_raw_in_order, runtime_attestation, *,
        implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            "the pinned exact joint-quotient runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-scalar-braiding-quotient-") as temporary:
        candidate_path = os.path.join(temporary, "quotient-candidate.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "quotient-kernel.json")
        pair_root = os.path.join(temporary, "pairs")
        os.makedirs(pair_root)
        for path, raw in (
                (candidate_path, candidate_raw),
                (runtime_path, CI.canonical_bytes(runtime_attestation))):
            with open(path, "xb") as handle:
                handle.write(raw)
        for index, raw in enumerate(pair_raw_in_order, 1):
            with open(os.path.join(
                    pair_root, "pair-%06d.json" % index), "xb") as handle:
                handle.write(raw)
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scientific_scalar_braiding_quotient_driver.jl")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    candidate_path,
                    pair_root,
                    runtime_path,
                    output_path,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=None,
            )
        except OSError:
            return _implementation_failure(
                "the exact joint-quotient process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                "the exact joint-quotient process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                "the exact joint-quotient result was not exact JSON")


def validate_scalar_braiding_quotient_kernel(kernel):
    required = {
        "schema", "scope", "outcome", "detail", "checks", "quotient",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "fusion_validity_recomputed",
        "braided_child_validity_recomputed", "per_parent_coverage_recomputed",
        "pairwise_object_verification_invoked",
        "exact_equivalence_relation_replayed", "global_quotient_replayed",
        "category_identity_computed", "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient kernel scope changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient detail is absent")
    if (
            not isinstance(kernel["checks"], dict) or not kernel["checks"] or
            any(not isinstance(key, str) or not isinstance(value, bool)
                for key, value in kernel["checks"].items())):
        raise ScalarBraidingQuotientRejected(
            "scalar braiding quotient checks are not exact booleans")
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "fusion_validity_recomputed",
            "braided_child_validity_recomputed", "per_parent_coverage_recomputed",
            "pairwise_object_verification_invoked", "category_identity_computed",
            "writer_invoked"):
        if kernel[field] is not False:
            raise ScalarBraidingQuotientRejected(
                "scalar braiding quotient crossed authority at " + field)
    if kernel["outcome"] == "PROVED":
        if (
                kernel["quotient"] is None or
                any(value is not True for value in kernel["checks"].values()) or
                kernel["exact_equivalence_relation_replayed"] is not True or
                kernel["global_quotient_replayed"] is not True):
            raise ScalarBraidingQuotientRejected(
                "positive joint quotient lacks complete exact replay")
    elif (
            kernel["exact_equivalence_relation_replayed"] is not False or
            kernel["global_quotient_replayed"] is not False):
        raise ScalarBraidingQuotientRejected(
            "non-positive joint quotient claims exact closure")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "scalar-braiding-global-quotient-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise ScalarBraidingQuotientRejected(
            "joint-quotient artifact collision has unequal bytes")
    store[artifact_id] = raw


class ScalarBraidingQuotientExecution:
    """Process-local joint quotient receipt and exact evidence closure."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("scalar braiding quotient executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("scalar braiding quotient executions are process-local")

    def __copy__(self):
        raise TypeError("scalar braiding quotient executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("scalar braiding quotient executions cannot be copied")

    @property
    def receipt(self):
        return CONTRACT.loads_exact_document(self._receipt_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ScalarBraidingQuotientRejected(
                "artifact is outside this joint-quotient execution") from exc


def execute_scalar_braiding_global_quotient(
        resolved_braided_family, coverage_groups, quotient_candidate, *,
        environment=None):
    """Freshly replay the joint quotient without object or C8 recomputation."""
    if not isinstance(
            resolved_braided_family, FAMILY.ResolvedFrozenParentFamily):
        raise ScalarBraidingQuotientRejected(
            "joint quotient requires a resolved positive braided family")
    candidate = validate_scalar_braiding_quotient_candidate(
        quotient_candidate)
    portable_groups, pair_bindings, resolved_groups = _validated_groups(
        coverage_groups)
    body = candidate["body"]
    if (
            body["braided_family"] !=
            resolved_braided_family.manifest_reference() or
            body["coverage_groups"] != portable_groups or
            body["pair_bindings"] != pair_bindings or
            set(resolved_braided_family.member_ids) != {
                row["proposal_artifact"]["artifact_id"]
                for row in pair_bindings}):
        raise ScalarBraidingQuotientRejected(
            "joint quotient candidate differs from its resolved dependencies")
    candidate_raw = CI.canonical_bytes(candidate)
    candidate_ref = candidate_reference(candidate)
    pair_raw_in_order = []
    for row in pair_bindings:
        group_input, _execution = resolved_groups[row["group_index"] - 1]
        raw = group_input.artifact_bytes(
            row["proposal_artifact"]["artifact_id"])
        _artifact_bytes_match(
            row["proposal_artifact"], raw, "joint quotient F/R pair")
        pair_raw_in_order.append(raw)

    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "scalar_braiding_global_joint_quotient_replay_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ScalarBraidingQuotientUnavailable(
            "the pinned exact joint-quotient runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        candidate_raw, pair_raw_in_order, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_scalar_braiding_quotient_kernel(kernel)
    kernel_reference, kernel_raw = _kernel_reference(kernel)

    family_reference = resolved_braided_family.manifest_reference()
    binding_evidence = [
        family_reference, candidate_ref,
        *[group["fusion_parent_subject"] for group in portable_groups],
        *[group["fusion_parent_receipt"] for group in portable_groups],
        *[group["solution_domain_input"] for group in portable_groups],
        *[group["coverage_receipt"] for group in portable_groups],
        *[pair["proposal_artifact"] for pair in pair_bindings],
        *[pair["child_receipt"] for pair in pair_bindings],
    ]
    unique_binding = {}
    for reference in binding_evidence:
        artifact_id = reference["artifact_id"]
        prior = unique_binding.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarBraidingQuotientRejected(
                "joint quotient binding has an unequal identity collision")
        unique_binding[artifact_id] = reference
    binding_evidence = sorted(
        unique_binding.values(),
        key=lambda reference: reference["artifact_id"])
    coverage_evidence = sorted(
        [group["coverage_receipt"] for group in portable_groups],
        key=lambda reference: reference["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "covered_joint_family_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-covered-f-parent-r-family-and-pair-binding@v1"),
        },
        {
            "predicate_id": "joint_equivalence_relation",
            "cost_class": "C7_identity_equivalence",
            "depends_on": ["covered_joint_family_binding"],
            "proposition": PROPOSITION_PROFILE,
        },
        {
            "predicate_id": "global_joint_quotient",
            "cost_class": "C8_set_claims",
            "depends_on": ["joint_equivalence_relation"],
            "proposition": PROPOSITION_PROFILE,
        },
    ]
    execution_trace = [{
        "predicate_id": "covered_joint_family_binding",
        "outcome": "PROVED",
        "evidence_artifacts": binding_evidence,
    }, {
        "predicate_id": "joint_equivalence_relation",
        "outcome": kernel["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]
    if kernel["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "global_joint_quotient",
            "outcome": "PROVED",
            "evidence_artifacts": coverage_evidence,
        })
    parent_receipt_ids = set()
    for group in portable_groups:
        parent_receipt_ids.add(group["fusion_parent_receipt"]["artifact_id"])
        parent_receipt_ids.add(group["coverage_receipt"]["artifact_id"])
    parent_receipt_ids.update(
        pair["child_receipt"]["artifact_id"] for pair in pair_bindings)
    receipt = CONTRACT.build_equivalence_certificate_receipt(
        verification_scope="global_presentation_quotient",
        subject=family_reference,
        proposition_profile=PROPOSITION_PROFILE,
        verification_route_profile=VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=sorted(parent_receipt_ids),
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=kernel["outcome"],
        fresh_process=True)

    artifacts = {}
    family_raw = CI.canonical_bytes(
        resolved_braided_family.manifest_document())
    _put_artifact(artifacts, family_reference["artifact_id"], family_raw)
    for subject_id in resolved_braided_family.member_ids:
        _put_artifact(
            artifacts, subject_id,
            resolved_braided_family.subject_bytes(subject_id))
        member_receipt = resolved_braided_family.parent_receipt(subject_id)
        _put_artifact(
            artifacts, member_receipt["receipt_id"],
            CI.canonical_bytes(member_receipt))
    for _resolved_input, coverage_execution in resolved_groups:
        for artifact_id in coverage_execution.artifact_ids:
            _put_artifact(
                artifacts, artifact_id,
                coverage_execution.artifact_bytes(artifact_id))
    _put_artifact(artifacts, candidate_ref["artifact_id"], candidate_raw)
    _put_artifact(artifacts, runtime_reference["artifact_id"], runtime_raw)
    _put_artifact(
        artifacts, implementation_reference["artifact_id"],
        implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"]["artifact_id"],
            implementation_snapshot[row["logical_name"]])
    _put_artifact(artifacts, kernel_reference["artifact_id"], kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    _put_artifact(artifacts, receipt_reference["artifact_id"], receipt_raw)
    return ScalarBraidingQuotientExecution(receipt_raw, artifacts)
