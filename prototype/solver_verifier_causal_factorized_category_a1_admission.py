"""Join one current factorized rank-two category with the A1 closure.

The category input is the issued process-local closure produced by
``solver_verifier_causal_factorized_category_admission``.  This adapter first
revalidates that closure, selects only the exact dependency subgraph of its
single common member, and combines it with the existing four-member A1
transitive closure.  The existing level-one cross-lane comparison and generic
lane-neutral admission builders then produce one five-member admission root.

The historical category-only admission and both source profile registries are
not scientific dependencies of the successor root.  No category algebra,
solver, verifier, release, current-view, writer, or product operation is run,
and every exposed authority remains false.
"""

from __future__ import annotations

import builtins
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_factorized_category_admission as FACTORIZED
import solver_verifier_causal_symmetry_a1_transitive_closure as A1
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_category_a1_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_factorized_category_admission_profile_registry \
    as FACTORIZED_REGISTRY
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_resolved_artifact_subclosure as SUBCLOSURE


class CausalFactorizedCategoryA1AdmissionRejected(ValueError):
    """The two issued closures did not form one exact admission graph."""


def _build_public_api():
    rejected = CausalFactorizedCategoryA1AdmissionRejected
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    resolved_type = CLOSURE.ResolvedArtifactClosure
    factorized_type = FACTORIZED.CausalFactorizedCategoryAdmissionClosure
    a1_type = A1.CausalA1TransitiveClosure
    resolved_manifest_id_at = resolved_type.manifest_id.fget
    resolved_manifest_at = resolved_type.manifest.fget
    resolved_artifact_ids_at = resolved_type.artifact_ids.fget
    resolved_root_ids_at = resolved_type.root_ids.fget
    resolved_artifact_reference_at = resolved_type.artifact_reference
    resolved_artifact_bytes_at = resolved_type.artifact_bytes
    factorized_manifest_at = factorized_type.manifest.fget
    factorized_manifest_id_at = factorized_type.manifest_id.fget
    factorized_artifact_ids_at = factorized_type.artifact_ids.fget
    factorized_root_ids_at = factorized_type.root_ids.fget
    factorized_admission_id_at = factorized_type.admission_id.fget
    factorized_artifact_reference_at = factorized_type.artifact_reference
    factorized_artifact_bytes_at = factorized_type.artifact_bytes
    a1_manifest_at = a1_type.manifest.fget
    a1_manifest_id_at = a1_type.manifest_id.fget
    a1_artifact_ids_at = a1_type.artifact_ids.fget
    a1_root_ids_at = a1_type.root_ids.fget
    a1_artifact_reference_at = a1_type.artifact_reference
    a1_artifact_bytes_at = a1_type.artifact_bytes

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    validate_factorized = (
        FACTORIZED.validate_causal_factorized_category_admission)
    validate_a1 = A1.validate_a1_transitive_closure
    compile_source_registry = (
        FACTORIZED_REGISTRY.
        compile_lane_neutral_factorized_category_admission_profile_registry_candidate)
    compile_registry = (
        REGISTRY.
        compile_lane_neutral_factorized_category_a1_admission_profile_registry_candidate)
    resolve_closure = CLOSURE.resolve_closure
    build_and_resolve = CLOSURE.build_and_resolve_closure
    reachable_assignments = SUBCLOSURE.reachable_artifact_assignments
    build_join = CROSS_LANE.build_level_one_cross_lane_join
    build_admission = ADMISSION.build_admission_candidate
    validate_admission = ADMISSION.validate_admission
    validate_admission_with_artifacts = (
        ADMISSION.validate_admission_with_artifacts)
    admission_reference = ADMISSION.admission_reference
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    profile_registry_schema = CLOSURE.PROFILE_REGISTRY_SCHEMA
    common_schema = COMMON.SCHEMA
    category_lane = "category_coordinates"
    symmetry_lane = "symmetry_coordinates"
    sha256 = hashlib.sha256
    open_file = builtins.open
    source_path = __file__

    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()

    guarded = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (FACTORIZED, "CausalFactorizedCategoryAdmissionClosure",
         factorized_type),
        (FACTORIZED, "validate_causal_factorized_category_admission",
         validate_factorized),
        (A1, "CausalA1TransitiveClosure", a1_type),
        (A1, "validate_a1_transitive_closure", validate_a1),
        (FACTORIZED_REGISTRY,
         "compile_lane_neutral_factorized_category_admission_profile_registry_"
         "candidate", compile_source_registry),
        (REGISTRY,
         "compile_lane_neutral_factorized_category_a1_admission_profile_"
         "registry_candidate", compile_registry),
        (CLOSURE, "resolve_closure", resolve_closure),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (SUBCLOSURE, "reachable_artifact_assignments", reachable_assignments),
        (CROSS_LANE, "build_level_one_cross_lane_join", build_join),
        (ADMISSION, "build_admission_candidate", build_admission),
        (ADMISSION, "validate_admission", validate_admission),
        (ADMISSION, "validate_admission_with_artifacts",
         validate_admission_with_artifacts),
        (ADMISSION, "admission_reference", admission_reference),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (CLOSURE, "PROFILE_REGISTRY_SCHEMA", profile_registry_schema),
        (COMMON, "SCHEMA", common_schema),
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "manifest_id", resolved_type.manifest_id),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "root_ids", resolved_type.root_ids),
        (resolved_type, "artifact_reference",
         resolved_artifact_reference_at),
        (resolved_type, "artifact_bytes", resolved_artifact_bytes_at),
        (factorized_type, "manifest", factorized_type.manifest),
        (factorized_type, "manifest_id", factorized_type.manifest_id),
        (factorized_type, "artifact_ids", factorized_type.artifact_ids),
        (factorized_type, "root_ids", factorized_type.root_ids),
        (factorized_type, "admission_id", factorized_type.admission_id),
        (factorized_type, "artifact_reference",
         factorized_artifact_reference_at),
        (factorized_type, "artifact_bytes", factorized_artifact_bytes_at),
        (a1_type, "manifest", a1_type.manifest),
        (a1_type, "manifest_id", a1_type.manifest_id),
        (a1_type, "artifact_ids", a1_type.artifact_ids),
        (a1_type, "root_ids", a1_type.root_ids),
        (a1_type, "artifact_reference", a1_artifact_reference_at),
        (a1_type, "artifact_bytes", a1_artifact_bytes_at),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("factorized category/A1 callpoints changed")
        if (
                globals().get(
                    "CausalFactorizedCategoryA1AdmissionClosure") is not
                    public.get("type") or
                globals().get(
                    "build_causal_factorized_category_a1_admission") is not
                    public.get("build") or
                globals().get(
                    "validate_causal_factorized_category_a1_admission") is not
                    public.get("validate")):
            raise rejected("factorized category/A1 public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            raise rejected("factorized category/A1 capability changed")
        if (
                CLOSURE.PROFILE_REGISTRY_SCHEMA != profile_registry_schema or
                COMMON.SCHEMA != common_schema):
            raise rejected("factorized category/A1 protocol changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected("factorized category/A1 source is unavailable") \
                from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("factorized category/A1 source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("factorized category/A1 value is not exact JSON") \
                from exc

    def exact_assignment(reference, raw, label):
        if type(raw) is not bytes:
            raise rejected(label + " does not expose exact bytes")
        try:
            validate_artifact_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " has an invalid artifact reference") \
                from exc
        if expected != reference:
            raise rejected(label + " reference differs from exact bytes")
        return copy_exact(reference), raw

    def merge_assignments(target, assignments, label):
        for index, assignment in enumerate(assignments):
            if (
                    not isinstance(assignment, (tuple, list)) or
                    len(assignment) != 2):
                raise rejected(label + " assignment changed shape")
            reference, raw = exact_assignment(
                assignment[0], assignment[1], label + " " + str(index))
            artifact_id = reference["artifact_id"]
            value = (reference, raw)
            prior = target.get(artifact_id)
            if prior is not None and prior != value:
                raise rejected(
                    "factorized category/A1 exact artifacts collided")
            target[artifact_id] = value

    def assignment_artifacts(assignments):
        return {
            reference["artifact_id"]: raw
            for reference, raw in assignments.values()}

    def factorized_source(closure, admission):
        manifest = factorized_manifest_at(closure)
        source_registry = compile_source_registry()
        try:
            if (
                    factorized_manifest_id_at(closure) !=
                        manifest["manifest_id"] or
                    manifest["body"]["profile_registry"] !=
                        source_registry.reference or
                    factorized_root_ids_at(closure) !=
                        (factorized_admission_id_at(closure),)):
                raise rejected("factorized source closure changed roots")
            assignments = tuple(
                exact_assignment(
                    factorized_artifact_reference_at(closure, artifact_id),
                    factorized_artifact_bytes_at(closure, artifact_id),
                    "factorized source closure")
                for artifact_id in factorized_artifact_ids_at(closure))
            resolved = resolve_closure(
                canonical_bytes(manifest), assignments, source_registry)
            row = admission["body"]["source_members"][0]
            reference = row["member"]
            selected = reachable_assignments(resolved, (reference,))
            raw = resolved_artifact_bytes_at(
                resolved, reference["artifact_id"])
            member = loads_exact_json(raw.decode("utf-8"))
            validate_member(member)
            if (
                    canonical_bytes(member) != raw or
                    member_reference(member) != reference or
                    member["body"]["source_lane"] != category_lane or
                    member["body"]["simple_object_rank"] != 2 or
                    row["source_lane"] != category_lane or
                    row["simple_object_rank"] != 2 or
                    admission["body"]["source_member_count"] != 1 or
                    admission["body"]["membership_count"] != 2 or
                    admission["body"]["category_class_count"] != 2 or
                    admission["body"]["cross_lane_join_count"] != 0):
                raise rejected("factorized source member changed projection")
        except (KeyError, UnicodeError, TypeError, ValueError, RuntimeError) \
                as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("factorized source member could not be selected") \
                from exc
        return member, selected

    def a1_assignments(closure, top_registry_id):
        rows = []
        for artifact_id in a1_artifact_ids_at(closure):
            reference = a1_artifact_reference_at(closure, artifact_id)
            raw = a1_artifact_bytes_at(closure, artifact_id)
            if artifact_id == top_registry_id:
                if reference["artifact_schema"] != profile_registry_schema:
                    raise rejected("A1 top registry changed schema")
                continue
            rows.append(exact_assignment(reference, raw, "A1 closure"))
        return tuple(rows)

    def load_a1_member(closure, artifact_id, artifacts, label):
        try:
            reference = a1_artifact_reference_at(closure, artifact_id)
            raw = a1_artifact_bytes_at(closure, artifact_id)
            if reference["artifact_schema"] != common_schema:
                raise rejected(label + " changed schema")
            member = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(member) != raw:
                raise rejected(label + " is not canonical exact JSON")
            validate_member(member)
            if member_reference(member) != reference:
                raise rejected(label + " reference changed")
            validate_member_with_artifacts(member, artifacts)
        except (KeyError, UnicodeError, TypeError, ValueError, RuntimeError) \
                as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " is invalid") from exc
        return member

    class CausalFactorizedCategoryA1AdmissionClosure:
        """Immutable process-local authority-free cross-lane evidence."""

        __slots__ = (
            "_resolved", "_assignments", "_admission_id",
            "_source_category_manifest_id", "_source_a1_manifest_id",
            "_sealed",
        )

        def __init__(
                self, resolved, assignments, admission_id,
                source_category_manifest_id, source_a1_manifest_id, *,
                factory_token=None):
            if factory_token is not token:
                raise rejected(
                    "factorized category/A1 closure lacks its exact factory")
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", tuple(
                (canonical_bytes(reference), raw)
                for reference, raw in assignments))
            object.__setattr__(self, "_admission_id", admission_id)
            object.__setattr__(
                self, "_source_category_manifest_id",
                source_category_manifest_id)
            object.__setattr__(
                self, "_source_a1_manifest_id", source_a1_manifest_id)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved_manifest_id_at(resolved),
                resolved_root_ids_at(resolved),
                resolved_artifact_ids_at(resolved), self._assignments,
                admission_id, source_category_manifest_id,
                source_a1_manifest_id)

        def __setattr__(self, _name, _value):
            raise AttributeError(
                "factorized category/A1 closures are immutable")

        def __reduce__(self):
            raise TypeError(
                "factorized category/A1 closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError(
                "factorized category/A1 closures are process-local")

        @property
        def manifest(self):
            return resolved_manifest_at(self._resolved)

        @property
        def manifest_id(self):
            return resolved_manifest_id_at(self._resolved)

        @property
        def artifact_ids(self):
            return resolved_artifact_ids_at(self._resolved)

        @property
        def root_ids(self):
            return resolved_root_ids_at(self._resolved)

        @property
        def admission_id(self):
            return self._admission_id

        @property
        def source_category_manifest_id(self):
            return self._source_category_manifest_id

        @property
        def source_a1_manifest_id(self):
            return self._source_a1_manifest_id

        @property
        def scientific_authority(self):
            return False

        @property
        def admission_authority(self):
            return False

        @property
        def category_identity_authority(self):
            return False

        @property
        def standalone_durable_authority(self):
            return False

        @property
        def lifecycle_authority(self):
            return False

        @property
        def release_authority(self):
            return False

        @property
        def current_view_authority(self):
            return False

        @property
        def writer_authority(self):
            return False

        @property
        def product_authority(self):
            return False

        def artifact_reference(self, artifact_id):
            return resolved_artifact_reference_at(self._resolved, artifact_id)

        def artifact_bytes(self, artifact_id):
            return resolved_artifact_bytes_at(self._resolved, artifact_id)

    def build(factorized_closure, a1_closure):
        """Build one five-member admission from two exact issued closures."""
        require_callpoints()
        if (
                type(factorized_closure) is not factorized_type or
                type(a1_closure) is not a1_type):
            raise rejected(
                "factorized category/A1 build requires its exact closures")
        factorized_admission = validate_factorized(factorized_closure)
        a1_manifest = validate_a1(a1_closure)
        category_member, category_rows = factorized_source(
            factorized_closure, factorized_admission)

        try:
            a1_registry_id = a1_manifest["body"]["profile_registry"][
                "artifact_id"]
        except (KeyError, TypeError) as exc:
            raise rejected("A1 source registry binding is invalid") from exc
        merged = {}
        merge_assignments(merged, category_rows, "factorized member closure")
        merge_assignments(
            merged, a1_assignments(a1_closure, a1_registry_id), "A1 closure")
        artifacts = assignment_artifacts(merged)
        validate_member_with_artifacts(category_member, artifacts)

        a1_members = [
            load_a1_member(
                a1_closure, artifact_id, artifacts,
                "A1 common member " + str(index))
            for index, artifact_id in enumerate(
                a1_root_ids_at(a1_closure), start=1)]
        a1_members.sort(key=lambda row: row["body"]["simple_object_rank"])
        if (
                [row["body"]["simple_object_rank"] for row in a1_members] !=
                    [2, 3, 4, 5] or
                any(row["body"]["source_lane"] != symmetry_lane
                    for row in a1_members)):
            raise rejected("A1 closure changed its selected members")

        join, join_rows = build_join(
            category_member, artifacts, a1_members[0], artifacts)
        merge_assignments(merged, join_rows, "cross-lane join")
        artifacts = assignment_artifacts(merged)
        admission, admission_rows = build_admission(
            (category_member, *a1_members), (join,), artifacts)
        merge_assignments(merged, admission_rows, "admission root")
        admission_ref = admission_reference(admission)
        registry = compile_registry()
        try:
            resolved, assignments = build_and_resolve(
                (admission_ref,),
                tuple(merged[key] for key in sorted(merged)), registry)
        except Exception as exc:
            raise rejected(
                "factorized category/A1 admission did not resolve") from exc
        body = admission["body"]
        expected_ids = set(merged) | {registry.reference["artifact_id"]}
        if (
                resolved_root_ids_at(resolved) !=
                    (admission_ref["artifact_id"],) or
                set(resolved_artifact_ids_at(resolved)) != expected_ids or
                factorized_admission_id_at(factorized_closure) in expected_ids or
                body["source_member_count"] != 5 or
                body["membership_count"] != 10 or
                body["category_class_count"] != 8 or
                body["cross_lane_join_count"] != 1 or
                body["source_lanes"] != [category_lane, symmetry_lane]):
            raise rejected("factorized category/A1 accounting changed")
        return CausalFactorizedCategoryA1AdmissionClosure(
            resolved, assignments, admission["admission_id"],
            factorized_manifest_id_at(factorized_closure),
            a1_manifest_id_at(a1_closure), factory_token=token)

    def validate(closure):
        """Freshly resolve one issued closure and return its admission root."""
        require_callpoints()
        if type(closure) is not CausalFactorizedCategoryA1AdmissionClosure:
            raise rejected(
                "factorized category/A1 validation requires exact type")
        state = issued.get(closure)
        if state != (
                resolved_manifest_id_at(closure._resolved),
                resolved_root_ids_at(closure._resolved),
                resolved_artifact_ids_at(closure._resolved),
                closure._assignments, closure._admission_id,
                closure._source_category_manifest_id,
                closure._source_a1_manifest_id):
            raise rejected("factorized category/A1 capability state changed")
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        registry = compile_registry()
        try:
            reopened = resolve_closure(
                canonical_bytes(resolved_manifest_at(closure._resolved)),
                assignments, registry)
            raw = resolved_artifact_bytes_at(reopened, closure._admission_id)
            admission = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(admission) != raw:
                raise rejected("factorized category/A1 root is not canonical")
            validate_admission(admission)
            artifacts = {
                artifact_id: resolved_artifact_bytes_at(reopened, artifact_id)
                for artifact_id in resolved_artifact_ids_at(reopened)}
            validate_admission_with_artifacts(admission, artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(
                "factorized category/A1 fresh validation failed") from exc
        body = admission["body"]
        if (
                admission["admission_id"] != closure._admission_id or
                resolved_manifest_id_at(reopened) !=
                    resolved_manifest_id_at(closure._resolved) or
                resolved_root_ids_at(reopened) !=
                    resolved_root_ids_at(closure._resolved) or
                resolved_artifact_ids_at(reopened) !=
                    resolved_artifact_ids_at(closure._resolved) or
                body["source_member_count"] != 5 or
                body["membership_count"] != 10 or
                body["category_class_count"] != 8 or
                body["cross_lane_join_count"] != 1):
            raise rejected("factorized category/A1 closure changed")
        return admission

    def bind(capability_type, build_function, validate_function):
        if public:
            raise rejected("factorized category/A1 route was bound twice")
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "manifest", "manifest_id", "artifact_ids", "root_ids",
                "admission_id", "source_category_manifest_id",
                "source_a1_manifest_id", "scientific_authority",
                "admission_authority", "category_identity_authority",
                "standalone_durable_authority", "lifecycle_authority",
                "release_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "artifact_reference", "artifact_bytes"):
            capability_contract[name] = getattr(capability_type, name)

    bind(CausalFactorizedCategoryA1AdmissionClosure, build, validate)
    return (
        CausalFactorizedCategoryA1AdmissionClosure,
        build,
        validate,
    )


(
    CausalFactorizedCategoryA1AdmissionClosure,
    build_causal_factorized_category_a1_admission,
    validate_causal_factorized_category_a1_admission,
) = _build_public_api()
del _build_public_api
