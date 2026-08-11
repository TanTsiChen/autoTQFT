"""Capability-bound assembly for selected-proposal origin support.

This candidate adapter consumes an already closed 83-profile assurance-
qualified partition and derives every origin support from its exact source
bytes.  It accepts no caller-selected membership, assurance, proposal,
origin, route root, profile, or Runtime reference.  Runtime-v12 is retained as
the fixed predecessor capability; a successor Runtime and independent Julia
projection replay remain explicit activation blockers.
"""

import copy

import atlas_runtime_contract_v12 as RUNTIME
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_origin_support_profile_registry as PROFILES
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_profile_registry as BASE_PROFILES


class CategoryReleaseOriginSupportAdapterRejected(ValueError):
    """The fixed selected-proposal origin-support adapter failed closed."""


class OriginSupportSession:
    """Process-local session bound to one fixed Runtime-v12 predecessor."""

    __slots__ = ("_runtime_capability", "_sealed")

    def __init__(self, runtime_capability, *, _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise CategoryReleaseOriginSupportAdapterRejected(
                "origin-support session lacks its fixed factory")
        _runtime_roots(runtime_capability)
        object.__setattr__(self, "_runtime_capability", runtime_capability)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("origin-support session is immutable")

    def __reduce__(self):
        raise TypeError("origin-support session is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("origin-support session is process-local")

    def __copy__(self):
        raise TypeError("origin-support session cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("origin-support session cannot be copied")


_SESSION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return copy.deepcopy(value)


def _runtime_roots(runtime_capability):
    try:
        return RUNTIME.root_role_assignments(runtime_capability)
    except CI.IdentityCollisionError:
        raise
    except (TypeError, ValueError, RuntimeError) as exc:
        raise CategoryReleaseOriginSupportAdapterRejected(
            "origin-support adapter lacks fixed Runtime-v12 roots") from exc


def open_origin_support_session(runtime_capability):
    return OriginSupportSession(
        runtime_capability, _factory_token=_SESSION_FACTORY_TOKEN)


def _require_session(session):
    if not isinstance(session, OriginSupportSession):
        raise CategoryReleaseOriginSupportAdapterRejected(
            "origin support requires a process-local fixed Runtime session")
    return session._runtime_capability, _runtime_roots(
        session._runtime_capability)


def _merge_assignments(*groups):
    rows = {}
    for group in groups:
        for reference, raw in group:
            prior = rows.get(reference["artifact_id"])
            if prior is not None:
                if prior != (reference, raw):
                    raise CI.IdentityCollisionError(
                        "origin-support assignment address collided")
                continue
            rows[reference["artifact_id"]] = (
                _copy_exact(reference), raw)
    return tuple(rows[key] for key in sorted(rows))


def _reachable_assignments(resolved, root_references):
    roots = []
    for reference in root_references:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryReleaseOriginSupportAdapterRejected(
                "origin-support source root reference changed")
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


def assemble_partition_origin_support_candidate(
        session, partition_qualification, *, source_resolved):
    """Derive, close, and freshly replay one complete origin-support root."""
    _runtime_capability, roots = _require_session(session)
    if not isinstance(source_resolved, CLOSURE.ResolvedArtifactClosure):
        raise CategoryReleaseOriginSupportAdapterRejected(
            "origin-support source is not a resolved exact-byte closure")
    if source_resolved.manifest["body"]["profile_registry"][
            "artifact_id"] != BASE_PROFILES.COMBINED_PROFILE_REGISTRY_ID:
        raise CategoryReleaseOriginSupportAdapterRejected(
            "origin-support source is not the fixed 83-profile predecessor")
    QUAL.validate_partition_qualification(partition_qualification)
    qualification_reference = QUAL.partition_qualification_reference(
        partition_qualification)
    try:
        if (
                source_resolved.artifact_reference(
                    qualification_reference["artifact_id"]) !=
                qualification_reference):
            raise CategoryReleaseOriginSupportAdapterRejected(
                "partition qualification reference changed")
        exact = QUAL.loads_partition_qualification(
            source_resolved.artifact_bytes(
                qualification_reference["artifact_id"]))
    except CI.IdentityCollisionError:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CategoryReleaseOriginSupportAdapterRejected(
            "partition qualification is absent from the source closure") \
            from exc
    if exact != partition_qualification:
        raise CategoryReleaseOriginSupportAdapterRejected(
            "partition qualification differs from source bytes")
    q_body = partition_qualification["canonical_identity"]["payload"]
    runtime_reference = roots["runtime_contract_root"][0]
    if q_body["runtime_contract_root"] != runtime_reference:
        raise CategoryReleaseOriginSupportAdapterRejected(
            "partition qualification differs from fixed Runtime-v12")
    QUAL.validate_qualification_closure(
        partition_qualification, source_resolved, runtime_reference)

    built = SUPPORT.build_partition_origin_support_candidate(
        partition_qualification, resolved=source_resolved)
    partition_origin_support = built[
        "partition_origin_support_qualification"]
    membership_supports = built["membership_origin_supports"]
    support_assignments = tuple((
        SUPPORT.membership_origin_support_reference(document),
        CI.canonical_bytes(document)) for document in membership_supports)
    support_assignments += ((
        SUPPORT.partition_origin_support_reference(partition_origin_support),
        CI.canonical_bytes(partition_origin_support)),)

    registry = (
        PROFILES.compile_category_v2_release_origin_support_profile_registry_candidate())
    source_assignments = _reachable_assignments(
        source_resolved, (qualification_reference,))
    final_assignments = _merge_assignments(
        source_assignments, support_assignments)
    root_reference = SUPPORT.partition_origin_support_reference(
        partition_origin_support)
    final, canonical_assignments = CLOSURE.build_and_resolve_closure(
        (root_reference,), final_assignments, registry)
    fresh = CLOSURE.resolve_closure(
        CI.canonical_bytes(final.manifest), canonical_assignments, registry)
    SUPPORT.validate_origin_support_closure(
        partition_origin_support, final)
    SUPPORT.validate_origin_support_closure(
        partition_origin_support, fresh)
    runtime_document = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)[0]
    if RUNTIME.loads_runtime(
            fresh.artifact_bytes(runtime_reference["artifact_id"])) != (
                runtime_document):
        raise CategoryReleaseOriginSupportAdapterRejected(
            "final origin-support closure Runtime differs from v12")
    if (
            final.root_ids != (root_reference["artifact_id"],) or
            fresh.root_ids != final.root_ids or
            fresh.artifact_ids != final.artifact_ids or
            final.scientific_authority is not False or
            fresh.scientific_authority is not False):
        raise CategoryReleaseOriginSupportAdapterRejected(
            "final origin-support closure crossed its candidate boundary")
    return {
        "partition_origin_support_qualification": partition_origin_support,
        "membership_origin_supports": membership_supports,
        "origin_support_reference": root_reference,
        "runtime_reference": _copy_exact(runtime_reference),
        "resolved": final,
        "fresh_resolved": fresh,
        "artifact_assignments": canonical_assignments,
        "fixed_predecessor_runtime_bound": True,
        "successor_runtime_activated": False,
        "independent_projection_replay_established": False,
        "released_authority": False,
        "scientific_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
