"""Read-only root selection from one already resolved artifact closure.

Several downstream adapters need one root and its exact dependencies from a
multi-root source closure.  This small shared primitive performs that graph
projection once without changing the historical closure core or copying its
validation logic.  It mints no document, identity, verdict, or authority.
"""

import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT


class ResolvedArtifactSubclosureRejected(ValueError):
    """The selected roots were not an exact subgraph of the source closure."""


def _build_public_api():
    rejected = ResolvedArtifactSubclosureRejected
    resolved_type = CLOSURE.ResolvedArtifactClosure
    manifest_at = resolved_type.manifest.fget
    artifact_ids_at = resolved_type.artifact_ids.fget
    artifact_reference_at = resolved_type.artifact_reference
    artifact_bytes_at = resolved_type.artifact_bytes
    validate_reference = CONTRACT._validate_artifact_reference

    guarded = (
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "artifact_reference", artifact_reference_at),
        (resolved_type, "artifact_bytes", artifact_bytes_at),
        (CONTRACT, "_validate_artifact_reference", validate_reference),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("resolved-subclosure callpoints changed")

    def reachable_artifact_assignments(resolved, root_references):
        """Return the complete validated dependency subgraph of exact roots."""
        require_callpoints()
        if type(resolved) is not resolved_type:
            raise rejected("resolved-subclosure requires its exact input type")
        try:
            roots = list(root_references)
        except TypeError as exc:
            raise rejected("resolved-subclosure roots are not iterable") \
                from exc
        if not roots:
            raise rejected("resolved-subclosure requires at least one root")
        root_ids = []
        for reference in roots:
            try:
                validate_reference(reference)
                artifact_id = reference["artifact_id"]
                if artifact_reference_at(resolved, artifact_id) != reference:
                    raise rejected("resolved-subclosure root changed")
            except (KeyError, TypeError, ValueError, RuntimeError) as exc:
                if isinstance(exc, rejected):
                    raise
                raise rejected("resolved-subclosure root is invalid") from exc
            root_ids.append(artifact_id)
        if len(root_ids) != len(set(root_ids)):
            raise rejected("resolved-subclosure repeats a root")

        try:
            body = manifest_at(resolved)["body"]
            registry_id = body["profile_registry"]["artifact_id"]
            outgoing = {}
            for edge in body["dependency_occurrences"]:
                outgoing.setdefault(
                    edge["dependent_artifact_id"], []).append(
                        edge["dependency_artifact_id"])
        except (KeyError, TypeError) as exc:
            raise rejected("resolved-subclosure graph is invalid") from exc
        reachable = set()
        pending = list(root_ids)
        while pending:
            artifact_id = pending.pop()
            if artifact_id in reachable:
                continue
            reachable.add(artifact_id)
            pending.extend(outgoing.get(artifact_id, ()))
        if registry_id in reachable:
            raise rejected(
                "profile registry became a scientific dependency")
        if not reachable.issubset(set(artifact_ids_at(resolved))):
            raise rejected("resolved-subclosure graph escaped its source")
        return tuple(
            (artifact_reference_at(resolved, artifact_id),
             artifact_bytes_at(resolved, artifact_id))
            for artifact_id in sorted(reachable))

    return reachable_artifact_assignments


reachable_artifact_assignments = _build_public_api()
del _build_public_api
