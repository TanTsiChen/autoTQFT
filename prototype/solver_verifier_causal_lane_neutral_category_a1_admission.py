"""Join one current category closure to the selected A1 typed closure.

The public builder accepts two already established, process-local inputs: one
current scalar F/R independent-C7 closure from the category lane and the exact
four-member A1 transitive closure.  It compiles the category lane into the
common member shape, constructs the unique rank-two cross-lane join, builds
one five-member admission candidate, and resolves that root through the
combined category/A1 admission profile registry.

This is an exact-byte connection layer only.  It invokes no producer,
mathematical evaluator, quotient, release, current-view, writer, or product
entrypoint, and its returned capability grants none of those authorities.
"""

import builtins
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_category_verified_category_adapter as CATEGORY
import solver_verifier_causal_symmetry_a1_transitive_closure as A1
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_a1_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_resolved_artifact_subclosure as SUBCLOSURE


class CausalLaneNeutralCategoryA1AdmissionRejected(ValueError):
    """The category and A1 evidence did not form one exact admission root."""


def _build_public_api():
    rejected = CausalLaneNeutralCategoryA1AdmissionRejected
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    resolved_type = CLOSURE.ResolvedArtifactClosure
    a1_type = A1.CausalA1TransitiveClosure
    resolved_manifest_id_at = resolved_type.manifest_id.fget
    resolved_manifest_at = resolved_type.manifest.fget
    resolved_artifact_ids_at = resolved_type.artifact_ids.fget
    resolved_root_ids_at = resolved_type.root_ids.fget
    resolved_artifact_reference_at = resolved_type.artifact_reference
    resolved_artifact_bytes_at = resolved_type.artifact_bytes
    a1_manifest_at = a1_type.manifest.fget
    a1_artifact_ids_at = a1_type.artifact_ids.fget
    a1_root_ids_at = a1_type.root_ids.fget
    a1_artifact_reference_at = a1_type.artifact_reference
    a1_artifact_bytes_at = a1_type.artifact_bytes
    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    compile_category_member = CATEGORY.compile_category_verified_member
    validate_a1_closure = A1.validate_a1_transitive_closure
    compile_registry = (
        REGISTRY.
        compile_lane_neutral_category_a1_admission_profile_registry_candidate)
    build_and_resolve = CLOSURE.build_and_resolve_closure
    resolve_closure = CLOSURE.resolve_closure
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
        (CATEGORY, "compile_category_verified_member",
         compile_category_member),
        (A1, "CausalA1TransitiveClosure", a1_type),
        (A1, "validate_a1_transitive_closure", validate_a1_closure),
        (REGISTRY,
         "compile_lane_neutral_category_a1_admission_profile_registry_"
         "candidate", compile_registry),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (CLOSURE, "resolve_closure", resolve_closure),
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
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (COMMON, "SCHEMA", common_schema),
        (resolved_type, "manifest_id", resolved_type.manifest_id),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "root_ids", resolved_type.root_ids),
        (resolved_type, "artifact_reference",
         resolved_artifact_reference_at),
        (resolved_type, "artifact_bytes", resolved_artifact_bytes_at),
        (a1_type, "manifest", a1_type.manifest),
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
            raise rejected("category/A1 admission callpoints changed")
        if (
                globals().get(
                    "CausalLaneNeutralCategoryA1AdmissionClosure") is not
                    public.get("type") or
                globals().get(
                    "build_lane_neutral_category_a1_admission_closure") is
                    not public.get("build") or
                globals().get(
                    "validate_lane_neutral_category_a1_admission_closure") is
                    not public.get("validate")):
            raise rejected("category/A1 admission public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            raise rejected("category/A1 admission capability contract changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected("category/A1 admission source is unavailable") \
                from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("category/A1 admission source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("category/A1 value is not exact JSON") from exc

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
                    "category/A1 sources collide with unequal exact bytes")
            target[artifact_id] = value

    def all_a1_assignments(closure, top_registry_id):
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

    def assignment_artifacts(assignments):
        return {
            reference["artifact_id"]: raw
            for reference, raw in assignments.values()}

    def load_common_member(closure, artifact_id, artifacts, label):
        try:
            reference = a1_artifact_reference_at(closure, artifact_id)
            raw = a1_artifact_bytes_at(closure, artifact_id)
            if reference["artifact_schema"] != common_schema:
                raise rejected(label + " root changed schema")
            member = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(member) != raw:
                raise rejected(label + " root is not canonical exact JSON")
            validate_member(member)
            if member_reference(member) != reference:
                raise rejected(label + " root reference changed")
            validate_member_with_artifacts(member, artifacts)
        except (KeyError, UnicodeError, TypeError, ValueError, RuntimeError) \
                as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " root is invalid") from exc
        return member

    class CausalLaneNeutralCategoryA1AdmissionClosure:
        """Immutable, process-local, no-authority admission evidence graph."""

        __slots__ = ("_resolved", "_assignments", "_admission_id", "_sealed")

        def __init__(
                self, resolved, assignments, admission_id, *,
                factory_token=None):
            if factory_token is not token:
                raise rejected("category/A1 admission lacks its exact factory")
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", tuple(
                (canonical_bytes(reference), raw)
                for reference, raw in assignments))
            object.__setattr__(self, "_admission_id", admission_id)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved_manifest_id_at(resolved),
                resolved_root_ids_at(resolved),
                resolved_artifact_ids_at(resolved), self._assignments,
                admission_id)

        def __setattr__(self, _name, _value):
            raise AttributeError("category/A1 admission closures are immutable")

        def __reduce__(self):
            raise TypeError("category/A1 admission closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("category/A1 admission closures are process-local")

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

    def build(independent_c7_manifest, category_resolved, a1_closure):
        """Build one exact five-member category/A1 admission closure."""
        require_callpoints()
        if (
                type(category_resolved) is not resolved_type or
                type(a1_closure) is not a1_type):
            raise rejected(
                "category/A1 admission requires its exact two closures")
        a1_manifest = validate_a1_closure(a1_closure)
        category_bundle = compile_category_member(
            independent_c7_manifest, category_resolved)
        category_member = validate_member(
            copy_exact(category_bundle["verified_category_member"]))
        if (
                category_member["body"]["source_lane"] != category_lane or
                category_member["body"]["simple_object_rank"] != 2 or
                category_bundle["verified_category_member_reference"] !=
                    member_reference(category_member)):
            raise rejected("category compiler changed its rank-two member")

        try:
            category_registry_id = resolved_manifest_at(category_resolved)[
                "body"]["profile_registry"]["artifact_id"]
            a1_registry_id = a1_manifest[
                "body"]["profile_registry"]["artifact_id"]
        except (KeyError, TypeError) as exc:
            raise rejected("source closure registry binding is invalid") \
                from exc
        merged = {}
        category_source_roots = tuple(
            category_bundle[field]
            for field in (
                "source_c7_manifest",
                "source_category_membership_manifest",
                "source_cr1_root",
                "source_c6_f_assurance",
                "source_c6_r_assurance",
            ))
        merge_assignments(
            merged,
            reachable_assignments(category_resolved, category_source_roots),
            "category closure")
        merge_assignments(
            merged, category_bundle["generated_assignments"],
            "category member")
        merge_assignments(
            merged,
            all_a1_assignments(a1_closure, a1_registry_id),
            "A1 closure")
        if category_registry_id in merged or a1_registry_id in merged:
            raise rejected("source top registry entered the admission graph")
        expected_a1_ids = set(a1_artifact_ids_at(a1_closure)) - {
            a1_registry_id}
        if not expected_a1_ids.issubset(merged):
            raise rejected("A1 four-root dependency closure was incomplete")

        artifacts = assignment_artifacts(merged)
        validate_member_with_artifacts(category_member, artifacts)
        a1_members = [
            load_common_member(
                a1_closure, artifact_id, artifacts,
                "A1 common member " + str(index))
            for index, artifact_id in enumerate(a1_root_ids_at(a1_closure))]
        a1_members.sort(key=lambda member: member["body"]["simple_object_rank"])
        if (
                [member["body"]["simple_object_rank"]
                 for member in a1_members] != [2, 3, 4, 5] or
                any(member["body"]["source_lane"] != symmetry_lane
                    for member in a1_members)):
            raise rejected("A1 closure changed its four selected members")

        join, join_assignments = build_join(
            category_member, artifacts, a1_members[0], artifacts)
        merge_assignments(merged, join_assignments, "cross-lane join")
        artifacts = assignment_artifacts(merged)
        admission, admission_assignments = build_admission(
            (category_member, *a1_members), (join,), artifacts)
        merge_assignments(merged, admission_assignments, "admission root")
        admission_ref = admission_reference(admission)
        registry = compile_registry()
        try:
            resolved, canonical_assignments = build_and_resolve(
                (admission_ref,), tuple(merged[key] for key in sorted(merged)),
                registry)
        except Exception as exc:
            raise rejected("category/A1 admission closure did not resolve") \
                from exc
        expected_ids = set(merged) | {registry.reference["artifact_id"]}
        if (
                resolved_root_ids_at(resolved) !=
                    (admission_ref["artifact_id"],) or
                set(resolved_artifact_ids_at(resolved)) != expected_ids):
            raise rejected("category/A1 admission closure changed its graph")
        return CausalLaneNeutralCategoryA1AdmissionClosure(
            resolved, canonical_assignments, admission_ref["artifact_id"],
            factory_token=token)

    def validate(closure):
        """Freshly resolve one issued admission closure and return its root."""
        require_callpoints()
        if type(closure) is not CausalLaneNeutralCategoryA1AdmissionClosure:
            raise rejected("admission closure validation requires exact type")
        state = issued.get(closure)
        if state != (
                resolved_manifest_id_at(closure._resolved),
                resolved_root_ids_at(closure._resolved),
                resolved_artifact_ids_at(closure._resolved),
                closure._assignments,
                closure._admission_id):
            raise rejected("category/A1 admission capability state changed")
        registry = compile_registry()
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        try:
            reopened = resolve_closure(
                canonical_bytes(resolved_manifest_at(closure._resolved)),
                assignments, registry)
            raw = resolved_artifact_bytes_at(reopened, closure._admission_id)
            admission = loads_exact_json(raw.decode("utf-8"))
            validate_admission(admission)
            if (
                    canonical_bytes(admission) != raw or
                    admission_reference(admission)["artifact_id"] !=
                        closure._admission_id):
                raise rejected("category/A1 admission root bytes changed")
            artifacts = {
                artifact_id: resolved_artifact_bytes_at(reopened, artifact_id)
                for artifact_id in resolved_artifact_ids_at(reopened)}
            validate_admission_with_artifacts(admission, artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("category/A1 admission fresh resolution failed") \
                from exc
        if (
                resolved_manifest_id_at(reopened) !=
                    resolved_manifest_id_at(closure._resolved) or
                resolved_root_ids_at(reopened) !=
                    resolved_root_ids_at(closure._resolved) or
                resolved_artifact_ids_at(reopened) !=
                    resolved_artifact_ids_at(closure._resolved)):
            raise rejected("category/A1 admission changed on fresh resolution")
        return admission

    def bind_public(capability_type, build_function, validate_function):
        if public:
            raise rejected("category/A1 public route was bound twice")
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "manifest", "manifest_id", "artifact_ids", "root_ids",
                "admission_id", "scientific_authority",
                "admission_authority", "category_identity_authority",
                "standalone_durable_authority", "lifecycle_authority",
                "release_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "artifact_reference", "artifact_bytes"):
            capability_contract[name] = getattr(capability_type, name)

    return (
        CausalLaneNeutralCategoryA1AdmissionClosure,
        build,
        validate,
        bind_public,
    )


(
    CausalLaneNeutralCategoryA1AdmissionClosure,
    build_lane_neutral_category_a1_admission_closure,
    validate_lane_neutral_category_a1_admission_closure,
    _bind_public,
) = _build_public_api()
_bind_public(
    CausalLaneNeutralCategoryA1AdmissionClosure,
    build_lane_neutral_category_a1_admission_closure,
    validate_lane_neutral_category_a1_admission_closure)
del _bind_public
del _build_public_api
