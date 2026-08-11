"""Direct-Runtime adapter for ADR-0043 assurance qualification.

The adapter performs no category algebra and accepts no caller-selected
component, identity, profile, or Runtime root.  It consumes an already closed
scalar/A1 release candidate partition plus its assurances, selects the exact
assurances relevant to each retained pair proof, constructs all pair support
records, and publishes one partition-qualification closure root.  A fresh
resolver replay and the full fixed Runtime validator run before return.

Every output remains candidate-only and non-authoritative.
"""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_direct_profile_subregistries as PROFILES
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as RUNTIME


class CategoryReleaseQualificationAdapterRejected(ValueError):
    """The fixed assurance-qualification adapter failed closed."""


class QualificationSession:
    """Session bound to one fixed direct qualification Runtime capability."""

    __slots__ = ("_runtime_capability", "_sealed")

    def __init__(self, runtime_capability, *, _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise CategoryReleaseQualificationAdapterRejected(
                "qualification session lacks its fixed factory")
        _runtime_roots(runtime_capability)
        object.__setattr__(self, "_runtime_capability", runtime_capability)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("qualification session is immutable")

    def __reduce__(self):
        raise TypeError("qualification session is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("qualification session is process-local")

    def __copy__(self):
        raise TypeError("qualification session cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("qualification session cannot be copied")


_SESSION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return copy.deepcopy(value)


def _runtime_roots(runtime_capability):
    try:
        return RUNTIME.root_role_assignments(runtime_capability)
    except CI.IdentityCollisionError:
        raise
    except (TypeError, ValueError, RuntimeError) as exc:
        raise CategoryReleaseQualificationAdapterRejected(
            "qualification adapter lacks fixed direct qualification Runtime roots") from exc


def open_qualification_session(runtime_capability):
    return QualificationSession(
        runtime_capability, _factory_token=_SESSION_FACTORY_TOKEN)


def _require_session(session):
    if not isinstance(session, QualificationSession):
        raise CategoryReleaseQualificationAdapterRejected(
            "qualification requires a process-local fixed Runtime session")
    roots = _runtime_roots(session._runtime_capability)
    return session._runtime_capability, roots


def _merge_assignments(*groups):
    rows = {}
    for group in groups:
        for reference, raw in group:
            prior = rows.get(reference["artifact_id"])
            if prior is not None:
                if prior != (reference, raw):
                    raise CI.IdentityCollisionError(
                        "qualification assignment address collided")
                continue
            rows[reference["artifact_id"]] = (
                _copy_exact(reference), raw)
    return tuple(rows[key] for key in sorted(rows))


def _resolved_document(resolved, reference, loader, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryReleaseQualificationAdapterRejected(
                label + " reference differs from source closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = loader(raw)
    except CI.IdentityCollisionError:
        raise
    except CategoryReleaseQualificationAdapterRejected:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CategoryReleaseQualificationAdapterRejected(
            label + " is not exact in the source closure") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryReleaseQualificationAdapterRejected(
            label + " changed after source resolution")
    return document


def _reachable_assignments(resolved, root_references):
    """Extract exactly the source subgraph reachable from named roots."""
    roots = []
    for reference in root_references:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryReleaseQualificationAdapterRejected(
                "source root reference changed")
        roots.append(reference["artifact_id"])
    outgoing = {}
    for edge in resolved.manifest["body"]["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(
            edge["dependency_artifact_id"])
    reachable = set()
    stack = list(roots)
    while stack:
        artifact_id = stack.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        stack.extend(outgoing.get(artifact_id, ()))
    return tuple((
        resolved.artifact_reference(artifact_id),
        resolved.artifact_bytes(artifact_id))
        for artifact_id in sorted(reachable))


def _runtime_closure_assignments(runtime_document, all_assignments):
    """Select only dependencies emitted by the typed Runtime profile."""
    required_ids = {
        RUNTIME.runtime_reference(runtime_document)["artifact_id"],
        *(row["artifact"]["artifact_id"]
          for row in runtime_document["body"]["components"]),
    }
    by_id = {
        reference["artifact_id"]: (reference, raw)
        for reference, raw in all_assignments}
    if not required_ids.issubset(by_id):
        raise CategoryReleaseQualificationAdapterRejected(
            "direct qualification Runtime assignment closure is incomplete")
    return tuple(by_id[key] for key in sorted(required_ids))


def _assurances_for_pair(pair, assurances):
    subjects = pair["canonical_identity"]["payload"]["subjects"]
    membership_ids = {
        subject["membership"]["artifact_id"] for subject in subjects}
    selected = tuple(
        assurance for assurance in assurances
        if assurance["canonical_identity"]["payload"][
            "membership_claim"]["artifact_id"] in membership_ids)
    if {
            assurance["canonical_identity"]["payload"][
                "membership_claim"]["artifact_id"]
            for assurance in selected} != membership_ids:
        raise CategoryReleaseQualificationAdapterRejected(
            "a retained pair lacks exact assurance coverage")
    return selected


def qualify_partition_candidate(
        session, partition, selected_scope, assurances, *, source_resolved):
    """Build and freshly replay one final qualification closure root."""
    _runtime_capability, roots = _require_session(session)
    RELEASE.validate_partition(partition)
    RELEASE.validate_selected_scope(selected_scope)
    if not isinstance(assurances, (tuple, list)) or not assurances:
        raise CategoryReleaseQualificationAdapterRejected(
            "qualification adapter received no release assurances")
    for assurance in assurances:
        RELEASE.validate_assurance(assurance)

    partition_reference = RELEASE.partition_reference(partition)
    exact_partition = _resolved_document(
        source_resolved, partition_reference, RELEASE.loads_partition,
        "candidate partition")
    scope_reference = RELEASE.selected_scope_reference(selected_scope)
    exact_scope = _resolved_document(
        source_resolved, scope_reference, RELEASE.loads_selected_scope,
        "candidate selected scope")
    if exact_partition != partition or exact_scope != selected_scope:
        raise CategoryReleaseQualificationAdapterRejected(
            "candidate partition inputs differ from source bytes")
    pair_dispositions = tuple(_resolved_document(
        source_resolved, proof["pair_disposition"],
        RELEASE.loads_pair_disposition, "candidate partition pair proof")
        for proof in partition["canonical_identity"]["payload"]["proofs"])
    RELEASE.validate_partition_with_dependencies(
        partition, selected_scope, pair_dispositions)
    assurance_references = tuple(
        RELEASE.assurance_reference(assurance) for assurance in assurances)
    for assurance, reference in zip(assurances, assurance_references):
        if _resolved_document(
                source_resolved, reference, RELEASE.loads_assurance,
                "candidate release assurance") != assurance:
            raise CategoryReleaseQualificationAdapterRejected(
                "candidate assurance differs from source bytes")

    registry = (
        PROFILES.compile_direct_qualification_profile_registry_candidate())
    runtime_document = RUNTIME.load_registry()[0]
    runtime_reference = roots["runtime_contract_root"][0]
    if runtime_reference != RUNTIME.runtime_reference(runtime_document):
        raise CategoryReleaseQualificationAdapterRejected(
            "session Runtime root differs from fixed direct qualification Runtime")
    source_assignments = _reachable_assignments(
        source_resolved, (partition_reference, *assurance_references))
    runtime_assignments = _runtime_closure_assignments(
        runtime_document, RUNTIME.artifact_assignments(runtime_document))
    initial_assignments = _merge_assignments(
        source_assignments, runtime_assignments)
    initial_roots = (
        partition_reference, *assurance_references, runtime_reference)
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        initial_roots, initial_assignments, registry)

    pair_qualifications = tuple(
        QUAL.build_pair_qualification_candidate(
            pair, _assurances_for_pair(pair, assurances), resolved=resolved,
            runtime_contract_root=runtime_reference)
        for pair in pair_dispositions)
    partition_qualification = QUAL.build_partition_qualification_candidate(
        partition, selected_scope, assurances, pair_qualifications,
        resolved=resolved, runtime_contract_root=runtime_reference)
    qualification_assignments = tuple((
        QUAL.pair_qualification_reference(document),
        CI.canonical_bytes(document)) for document in pair_qualifications)
    qualification_assignments += ((
        QUAL.partition_qualification_reference(partition_qualification),
        CI.canonical_bytes(partition_qualification)),)
    registry_id = registry.reference["artifact_id"]
    base_assignments = tuple(
        row for row in canonical_assignments
        if row[0]["artifact_id"] != registry_id)
    final_assignments = _merge_assignments(
        base_assignments, qualification_assignments)
    qualification_reference = QUAL.partition_qualification_reference(
        partition_qualification)
    final, final_canonical_assignments = CLOSURE.build_and_resolve_closure(
        (qualification_reference,), final_assignments, registry)
    fresh = CLOSURE.resolve_closure(
        CI.canonical_bytes(final.manifest), final_canonical_assignments,
        registry)
    QUAL.validate_qualification_closure(
        partition_qualification, final, runtime_reference)
    QUAL.validate_qualification_closure(
        partition_qualification, fresh, runtime_reference)
    exact_runtime_raw = fresh.artifact_bytes(runtime_reference["artifact_id"])
    if RUNTIME.loads_runtime(exact_runtime_raw) != runtime_document:
        raise CategoryReleaseQualificationAdapterRejected(
            "final closure Runtime differs from fixed direct qualification Runtime")
    if (
            final.root_ids != (qualification_reference["artifact_id"],) or
            fresh.root_ids != final.root_ids or
            final.artifact_ids != fresh.artifact_ids or
            final.scientific_authority is not False or
            fresh.scientific_authority is not False):
        raise CategoryReleaseQualificationAdapterRejected(
            "final qualification closure crossed its candidate boundary")
    return {
        "partition_qualification": partition_qualification,
        "pair_qualifications": pair_qualifications,
        "qualification_reference": qualification_reference,
        "runtime_reference": _copy_exact(runtime_reference),
        "resolved": final,
        "fresh_resolved": fresh,
        "artifact_assignments": final_canonical_assignments,
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "scientific_authority": False,
    }
