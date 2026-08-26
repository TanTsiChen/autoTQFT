"""Process-local typed closure for the selected A1 common-member route.

The builder accepts the exact C6, C7, and lane-neutral handoff capabilities
from one causal execution.  It proves that the C7 source bytes are precisely
the complete C6 execution, then resolves the four common members through the
combined category/A1 profile registry.  The generic closure graph must reach
every supplied source and generated artifact; no supplied artifact may remain
outside that graph.

No document, mathematical identity, or lifecycle state is minted here.  The
returned capability grants no scientific, admission, release, current-view,
writer, or product authority.
"""

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_c6_assurance as C6
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_causal_symmetry_a1_verified_category_adapter as HANDOFF
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_a1_profile_registry as REGISTRY
import solver_verifier_lane_neutral_verified_category as COMMON


class CausalA1TransitiveClosureRejected(ValueError):
    """The selected A1 capability chain did not form one exact closure."""


def _build_public_api():
    rejected = CausalA1TransitiveClosureRejected
    token = object()
    issued = {}

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    compile_registry = (
        REGISTRY.compile_lane_neutral_category_a1_profile_registry_candidate)
    build_and_resolve = CLOSURE.build_and_resolve_closure
    resolve_closure = CLOSURE.resolve_closure
    c6_type = C6.CausalA1C6AssuranceExecution
    c7_type = C7.CausalA1IndependentC7Execution
    handoff_type = HANDOFF.CausalA1VerifiedCategoryHandoffExecution
    c6_validate = C6.validate_execution
    c7_validate = C7.validate_execution
    handoff_validate = HANDOFF.validate_execution
    c6_result_reference = C6.result_reference
    c7_result_reference = C7.result_reference
    handoff_result_reference = HANDOFF.result_reference
    common_schema = COMMON.SCHEMA
    reference_schema = CONTRACT.ARTIFACT_REFERENCE_SCHEMA
    reference_keys = frozenset({
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256",
    })

    guarded = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (REGISTRY,
         "compile_lane_neutral_category_a1_profile_registry_candidate",
         compile_registry),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (CLOSURE, "resolve_closure", resolve_closure),
        (C6, "CausalA1C6AssuranceExecution", c6_type),
        (C7, "CausalA1IndependentC7Execution", c7_type),
        (HANDOFF, "CausalA1VerifiedCategoryHandoffExecution", handoff_type),
        (C6, "validate_execution", c6_validate),
        (C7, "validate_execution", c7_validate),
        (HANDOFF, "validate_execution", handoff_validate),
        (C6, "result_reference", c6_result_reference),
        (C7, "result_reference", c7_result_reference),
        (HANDOFF, "result_reference", handoff_result_reference),
        (COMMON, "SCHEMA", common_schema),
        (CONTRACT, "ARTIFACT_REFERENCE_SCHEMA", reference_schema),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("A1 transitive-closure callpoints changed")

    def walk_references(value):
        if isinstance(value, dict):
            if value.get("schema") == reference_schema:
                if frozenset(value) != reference_keys:
                    raise rejected("A1 closure contains a malformed reference")
                try:
                    validate_artifact_reference(value)
                except (KeyError, TypeError, ValueError) as exc:
                    raise rejected("A1 closure contains an invalid reference") \
                        from exc
                yield loads_exact_json(canonical_bytes(value).decode("utf-8"))
                return
            for key in sorted(value):
                yield from walk_references(value[key])
        elif isinstance(value, list):
            for item in value:
                yield from walk_references(item)

    def merge_bytes(target, execution):
        for artifact_id in execution.artifact_ids:
            raw = execution.artifact_bytes(artifact_id)
            if type(raw) is not bytes:
                raise rejected("A1 execution exposed non-byte artifact data")
            prior = target.get(artifact_id)
            if prior is not None and prior != raw:
                raise rejected("A1 execution artifacts collide by identity")
            target[artifact_id] = raw

    def parse_documents(artifacts):
        documents = []
        for artifact_id in sorted(artifacts):
            raw = artifacts[artifact_id]
            try:
                document = loads_exact_json(raw.decode("utf-8"))
            except (UnicodeError, TypeError, ValueError):
                continue
            if canonical_bytes(document) == raw:
                documents.append(document)
        return documents

    def index_references(documents):
        by_id = {}
        for document in documents:
            for reference in walk_references(document):
                encoded = canonical_bytes(reference)
                by_id.setdefault(reference["artifact_id"], {})[encoded] = (
                    reference)
        return by_id

    def reference_matches(reference, raw):
        try:
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected("A1 closure reference is invalid") from exc
        if expected != reference:
            raise rejected("A1 closure reference differs from exact bytes")

    class CausalA1TransitiveClosure:
        """Immutable no-authority wrapper around one resolved A1 graph."""

        __slots__ = ("_resolved", "_assignments", "_sealed")

        def __init__(self, resolved, assignments, *, factory_token=None):
            if factory_token is not token:
                raise rejected("A1 transitive closure lacks its exact factory")
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", tuple(
                (canonical_bytes(reference), raw)
                for reference, raw in assignments))
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved.manifest_id, resolved.root_ids,
                resolved.artifact_ids, self._assignments)

        def __setattr__(self, _name, _value):
            raise AttributeError("A1 transitive closures are immutable")

        def __reduce__(self):
            raise TypeError("A1 transitive closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("A1 transitive closures are process-local")

        @property
        def manifest(self):
            return self._resolved.manifest

        @property
        def manifest_id(self):
            return self._resolved.manifest_id

        @property
        def artifact_ids(self):
            return self._resolved.artifact_ids

        @property
        def root_ids(self):
            return self._resolved.root_ids

        @property
        def scientific_authority(self):
            return False

        @property
        def lifecycle_authority(self):
            return False

        def artifact_reference(self, artifact_id):
            return self._resolved.artifact_reference(artifact_id)

        def artifact_bytes(self, artifact_id):
            return self._resolved.artifact_bytes(artifact_id)

    def build(
            c6_execution, c7_execution, handoff_execution,
            archive_artifact_assignments):
        require_callpoints()
        if (
                type(c6_execution) is not c6_type or
                type(c7_execution) is not c7_type or
                type(handoff_execution) is not handoff_type):
            raise rejected("A1 closure requires its exact three capabilities")
        c6_result = c6_validate(c6_execution)
        c7_result = c7_validate(c7_execution)
        handoff_result = handoff_validate(handoff_execution)
        c6_reference = c6_result_reference(c6_result)
        c7_reference = c7_result_reference(c7_result)
        handoff_reference = handoff_result_reference(handoff_result)
        if (
                c7_result["body"]["source_c6_assurance"] != c6_reference or
                handoff_result["body"]["source_c7_result"] != c7_reference):
            raise rejected("A1 C6/C7/handoff result chain changed")

        c6_ids = tuple(c6_execution.artifact_ids)
        if tuple(c7_execution.source_c6_artifact_ids) != c6_ids:
            raise rejected("A1 C7 source inventory differs from C6 execution")
        for artifact_id in c6_ids:
            if (c7_execution.artifact_bytes(artifact_id) !=
                    c6_execution.artifact_bytes(artifact_id)):
                raise rejected("A1 C7 source bytes differ from C6 execution")

        artifacts = {}
        merge_bytes(artifacts, c7_execution)
        merge_bytes(artifacts, handoff_execution)
        try:
            handoff_raw = artifacts.pop(handoff_reference["artifact_id"])
        except KeyError as exc:
            raise rejected("A1 handoff result bytes are unavailable") from exc
        reference_matches(handoff_reference, handoff_raw)
        if (
                not isinstance(archive_artifact_assignments, (list, tuple)) or
                not archive_artifact_assignments):
            raise rejected(
                "A1 closure requires exact portable attempt-archive bytes")
        supplied_references = []
        supplied_ids = set()
        for assignment in archive_artifact_assignments:
            if (
                    not isinstance(assignment, (list, tuple)) or
                    len(assignment) != 2):
                raise rejected("A1 archive assignment changed shape")
            reference, raw = assignment
            if type(raw) is not bytes:
                raise rejected("A1 archive assignment is not exact bytes")
            reference_matches(reference, raw)
            artifact_id = reference["artifact_id"]
            if artifact_id in supplied_ids:
                raise rejected("A1 archive assignments repeat an artifact")
            supplied_ids.add(artifact_id)
            prior = artifacts.get(reference["artifact_id"])
            if prior is not None and prior != raw:
                raise rejected("A1 archive bytes collide with source evidence")
            artifacts[artifact_id] = raw
            supplied_references.append(reference)
        documents = parse_documents(artifacts)
        documents.append(handoff_result)
        references = index_references(documents)
        for reference in supplied_references:
            encoded = canonical_bytes(reference)
            references.setdefault(reference["artifact_id"], {})[encoded] = (
                reference)
        assignments = []
        for artifact_id in sorted(artifacts):
            candidates = references.get(artifact_id, {})
            if len(candidates) != 1:
                raise rejected(
                    "A1 artifact lacks one unambiguous typed reference")
            reference = next(iter(candidates.values()))
            raw = artifacts[artifact_id]
            reference_matches(reference, raw)
            assignments.append((reference, raw))

        roots = tuple(
            row["verified_category_member"]
            for row in handoff_result["body"]["members"])
        if (
                len(roots) != 4 or
                len({row["artifact_id"] for row in roots}) != 4 or
                any(row["artifact_schema"] != common_schema for row in roots)):
            raise rejected("A1 closure changed its four common roots")
        registry = compile_registry()
        try:
            resolved, canonical_assignments = build_and_resolve(
                roots, assignments, registry)
        except Exception as exc:
            raise rejected("A1 typed transitive closure failed") from exc
        expected_ids = set(artifacts) | {registry.reference["artifact_id"]}
        if (
                set(resolved.artifact_ids) != expected_ids or
                set(resolved.root_ids) != {
                    reference["artifact_id"] for reference in roots} or
                not set(c6_ids).issubset(resolved.artifact_ids)):
            raise rejected("A1 typed closure omitted or added artifacts")
        return CausalA1TransitiveClosure(
            resolved, canonical_assignments, factory_token=token)

    def validate(closure):
        require_callpoints()
        if type(closure) is not CausalA1TransitiveClosure:
            raise rejected("A1 closure validation requires its exact capability")
        state = issued.get(closure)
        if state != (
                closure.manifest_id, closure.root_ids,
                closure.artifact_ids, closure._assignments):
            raise rejected("A1 transitive closure capability state changed")
        registry = compile_registry()
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        try:
            reopened = resolve_closure(
                canonical_bytes(closure.manifest), assignments, registry)
        except Exception as exc:
            raise rejected("A1 transitive closure failed fresh resolution") \
                from exc
        if (
                reopened.manifest_id != closure.manifest_id or
                reopened.root_ids != closure.root_ids or
                reopened.artifact_ids != closure.artifact_ids):
            raise rejected("A1 transitive closure changed on fresh resolution")
        return closure.manifest

    return CausalA1TransitiveClosure, build, validate


(CausalA1TransitiveClosure, build_a1_transitive_closure,
 validate_a1_transitive_closure) = _build_public_api()
