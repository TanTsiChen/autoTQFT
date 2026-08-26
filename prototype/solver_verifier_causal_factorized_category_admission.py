"""Admit one current factorized lane-neutral category member.

The input is a durable factorized lane-neutral archive.  Its claim-specific
public owner reopens the archive first; this adapter then loads the same exact
manifest through the frozen 95-profile registry, adds one category-only
lane-neutral admission, and resolves the result through the 97-profile
successor registry.  The source member and every transitive dependency are
retained byte for byte, while the historical source registry is replaced only
at the new outer closure boundary.

No producer, verifier, SP2, C6, C7, external comparison, release, writer, or
product entrypoint is invoked.  The returned capability is process-local and
grants no scientific or lifecycle authority.
"""

import builtins
import hashlib
import os

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_category_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_factorized_profile_registry as SOURCE_REGISTRY
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_lane_neutral_archive as SOURCE


class CausalFactorizedCategoryAdmissionRejected(ValueError):
    """The factorized category archive did not form one exact admission."""


def _build_public_api():
    rejected = CausalFactorizedCategoryAdmissionRejected
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    resolved_type = CLOSURE.ResolvedArtifactClosure
    resolved_manifest_at = resolved_type.manifest.fget
    resolved_manifest_id_at = resolved_type.manifest_id.fget
    resolved_artifact_ids_at = resolved_type.artifact_ids.fget
    resolved_root_ids_at = resolved_type.root_ids.fget
    resolved_artifact_reference_at = resolved_type.artifact_reference
    resolved_artifact_bytes_at = resolved_type.artifact_bytes
    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    source_reopen = SOURCE.reopen
    archive_open = ARCHIVE.open_archive_session
    compile_source_registry = (
        SOURCE_REGISTRY.compile_lane_neutral_factorized_profile_registry_candidate)
    compile_registry = (
        REGISTRY.
        compile_lane_neutral_factorized_category_admission_profile_registry_candidate)
    build_admission = ADMISSION.build_admission_candidate
    validate_admission = ADMISSION.validate_admission
    validate_admission_with_artifacts = (
        ADMISSION.validate_admission_with_artifacts)
    admission_reference = ADMISSION.admission_reference
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    build_and_resolve = CLOSURE.build_and_resolve_closure
    resolve_closure = CLOSURE.resolve_closure
    profile_registry_schema = CLOSURE.PROFILE_REGISTRY_SCHEMA
    common_schema = COMMON.SCHEMA
    category_lane = "category_coordinates"
    source_route = "category_factorized_v1"
    absolute_path = os.path.abspath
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
        (SOURCE, "reopen", source_reopen),
        (ARCHIVE, "open_archive_session", archive_open),
        (SOURCE_REGISTRY,
         "compile_lane_neutral_factorized_profile_registry_candidate",
         compile_source_registry),
        (REGISTRY,
         "compile_lane_neutral_factorized_category_admission_profile_registry_"
         "candidate", compile_registry),
        (ADMISSION, "build_admission_candidate", build_admission),
        (ADMISSION, "validate_admission", validate_admission),
        (ADMISSION, "validate_admission_with_artifacts",
         validate_admission_with_artifacts),
        (ADMISSION, "admission_reference", admission_reference),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (CLOSURE, "resolve_closure", resolve_closure),
        (CLOSURE, "PROFILE_REGISTRY_SCHEMA", profile_registry_schema),
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (COMMON, "SCHEMA", common_schema),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "manifest_id", resolved_type.manifest_id),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "root_ids", resolved_type.root_ids),
        (resolved_type, "artifact_reference",
         resolved_artifact_reference_at),
        (resolved_type, "artifact_bytes", resolved_artifact_bytes_at),
        (os.path, "abspath", absolute_path),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )
    constants = (
        profile_registry_schema, common_schema, category_lane, source_route)

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("factorized admission callpoints changed")
        if (
                globals().get("CausalFactorizedCategoryAdmissionClosure") is
                    not public.get("type") or
                globals().get("build_causal_factorized_category_admission") is
                    not public.get("build") or
                globals().get(
                    "validate_causal_factorized_category_admission") is not
                    public.get("validate")):
            raise rejected("factorized admission public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            raise rejected("factorized admission capability contract changed")
        if constants != (
                CLOSURE.PROFILE_REGISTRY_SCHEMA, COMMON.SCHEMA,
                "category_coordinates", "category_factorized_v1"):
            raise rejected("factorized admission protocol constants changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected("factorized admission source is unavailable") \
                from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("factorized admission source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("factorized admission value is not exact JSON") \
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

    def merge_assignment(target, reference, raw, label):
        exact = exact_assignment(reference, raw, label)
        artifact_id = exact[0]["artifact_id"]
        prior = target.get(artifact_id)
        if prior is not None and prior != exact:
            raise rejected("factorized admission artifact address collided")
        target[artifact_id] = exact

    def load_member(resolved, summary):
        roots = resolved_root_ids_at(resolved)
        try:
            expected = summary["verified_category_member"]
            if (
                    summary["source_route"] != source_route or
                    summary["public_durable_reopen_passed"] is not True or
                    summary["category_algebra_recomputed"] is not False or
                    roots != (expected["artifact_id"],)):
                raise rejected("factorized source summary changed")
            reference = resolved_artifact_reference_at(resolved, roots[0])
            raw = resolved_artifact_bytes_at(resolved, roots[0])
            if reference != expected or reference["artifact_schema"] != common_schema:
                raise rejected("factorized source member reference changed")
            member = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(member) != raw:
                raise rejected("factorized source member is not canonical")
            validate_member(member)
            if member_reference(member) != reference:
                raise rejected("factorized source member identity changed")
            artifacts = {
                artifact_id: resolved_artifact_bytes_at(resolved, artifact_id)
                for artifact_id in resolved_artifact_ids_at(resolved)}
            validate_member_with_artifacts(member, artifacts)
            body = member["body"]
            if (
                    body["source_lane"] != category_lane or
                    type(body["simple_object_rank"]) is not int or
                    body["simple_object_rank"] < 1 or
                    body["category_algebra_not_recomputed"] is not True):
                raise rejected("factorized source member changed route")
        except (KeyError, UnicodeError, TypeError, ValueError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("factorized source member is invalid") from exc
        return member

    class CausalFactorizedCategoryAdmissionClosure:
        """Immutable process-local category-only admission evidence."""

        __slots__ = (
            "_resolved", "_assignments", "_admission_id",
            "_source_manifest_id", "_sealed")

        def __init__(
                self, resolved, assignments, admission_id,
                source_manifest_id, *, factory_token=None):
            if factory_token is not token:
                raise rejected("factorized admission lacks its exact factory")
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", tuple(
                (canonical_bytes(reference), raw)
                for reference, raw in assignments))
            object.__setattr__(self, "_admission_id", admission_id)
            object.__setattr__(self, "_source_manifest_id", source_manifest_id)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved_manifest_id_at(resolved),
                resolved_root_ids_at(resolved),
                resolved_artifact_ids_at(resolved), self._assignments,
                admission_id, source_manifest_id)

        def __setattr__(self, _name, _value):
            raise AttributeError("factorized admission closures are immutable")

        def __reduce__(self):
            raise TypeError("factorized admission closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("factorized admission closures are process-local")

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
        def source_manifest_id(self):
            return self._source_manifest_id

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

    def build(archive_directory, manifest_id):
        """Build one authority-free admission from a current durable archive."""
        require_callpoints()
        if type(manifest_id) is not str or not manifest_id:
            raise rejected("factorized admission requires one manifest ID")
        try:
            summary = source_reopen(archive_directory, manifest_id)
            if summary["manifest_id"] != manifest_id:
                raise rejected("factorized source reopen changed manifest")
            source_registry = compile_source_registry()
            source_resolved = archive_open(source_registry).load(
                absolute_path(archive_directory), manifest_id)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("factorized source archive did not reopen") from exc
        if (
                resolved_manifest_id_at(source_resolved) != manifest_id or
                resolved_manifest_at(source_resolved)["body"][
                    "profile_registry"] != source_registry.reference):
            raise rejected("factorized source registry binding changed")
        member = load_member(source_resolved, summary)

        merged = {}
        source_registry_id = source_registry.reference["artifact_id"]
        for artifact_id in resolved_artifact_ids_at(source_resolved):
            reference = resolved_artifact_reference_at(
                source_resolved, artifact_id)
            raw = resolved_artifact_bytes_at(source_resolved, artifact_id)
            if artifact_id == source_registry_id:
                if reference["artifact_schema"] != profile_registry_schema:
                    raise rejected("factorized source registry changed schema")
                continue
            merge_assignment(
                merged, reference, raw, "factorized source closure")
        artifacts = {
            artifact_id: raw
            for artifact_id, (_reference, raw) in merged.items()}
        admission, generated = build_admission((member,), (), artifacts)
        for reference, raw in generated:
            merge_assignment(merged, reference, raw, "factorized admission")

        registry = compile_registry()
        root_reference = admission_reference(admission)
        try:
            resolved, assignments = build_and_resolve(
                (root_reference,),
                tuple(merged[key] for key in sorted(merged)), registry)
            fresh = resolve_closure(
                canonical_bytes(resolved_manifest_at(resolved)),
                assignments, registry)
            fresh_artifacts = {
                artifact_id: resolved_artifact_bytes_at(fresh, artifact_id)
                for artifact_id in resolved_artifact_ids_at(fresh)}
            validate_admission_with_artifacts(admission, fresh_artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("factorized admission graph did not resolve") from exc
        body = admission["body"]
        expected_ids = set(merged) | {registry.reference["artifact_id"]}
        if (
                resolved_root_ids_at(resolved) !=
                    (root_reference["artifact_id"],) or
                resolved_root_ids_at(fresh) != resolved_root_ids_at(resolved) or
                resolved_artifact_ids_at(fresh) !=
                    resolved_artifact_ids_at(resolved) or
                set(resolved_artifact_ids_at(resolved)) != expected_ids or
                body["source_member_count"] != 1 or
                body["membership_count"] != 2 or
                body["category_class_count"] != 2 or
                body["cross_lane_join_count"] != 0 or
                body["source_lanes"] != [category_lane]):
            raise rejected("factorized admission accounting changed")
        return CausalFactorizedCategoryAdmissionClosure(
            resolved, assignments, admission["admission_id"], manifest_id,
            factory_token=token)

    def validate(closure):
        """Freshly resolve one issued capability and return its admission."""
        require_callpoints()
        if type(closure) is not CausalFactorizedCategoryAdmissionClosure:
            raise rejected("factorized admission validation requires exact type")
        state = issued.get(closure)
        if state != (
                resolved_manifest_id_at(closure._resolved),
                resolved_root_ids_at(closure._resolved),
                resolved_artifact_ids_at(closure._resolved),
                closure._assignments, closure._admission_id,
                closure._source_manifest_id):
            raise rejected("factorized admission capability state changed")
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        registry = compile_registry()
        try:
            reopened = resolve_closure(
                canonical_bytes(resolved_manifest_at(closure._resolved)),
                assignments, registry)
            raw = resolved_artifact_bytes_at(
                reopened, closure._admission_id)
            admission = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(admission) != raw:
                raise rejected("factorized admission root is not canonical")
            validate_admission(admission)
            artifacts = {
                artifact_id: resolved_artifact_bytes_at(reopened, artifact_id)
                for artifact_id in resolved_artifact_ids_at(reopened)}
            validate_admission_with_artifacts(admission, artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("factorized admission fresh validation failed") \
                from exc
        body = admission["body"]
        if (
                admission["admission_id"] != closure._admission_id or
                resolved_manifest_id_at(reopened) !=
                    resolved_manifest_id_at(closure._resolved) or
                resolved_root_ids_at(reopened) !=
                    resolved_root_ids_at(closure._resolved) or
                resolved_artifact_ids_at(reopened) !=
                    resolved_artifact_ids_at(closure._resolved) or
                body["source_member_count"] != 1 or
                body["membership_count"] != 2 or
                body["category_class_count"] != 2 or
                body["cross_lane_join_count"] != 0):
            raise rejected("factorized admission changed on fresh validation")
        return admission

    def bind_public(capability_type, build_function, validate_function):
        if public:
            raise rejected("factorized admission public route was bound twice")
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "manifest", "manifest_id", "artifact_ids", "root_ids",
                "admission_id", "source_manifest_id",
                "scientific_authority", "admission_authority",
                "category_identity_authority",
                "standalone_durable_authority", "lifecycle_authority",
                "release_authority",
                "current_view_authority", "writer_authority",
                "product_authority", "artifact_reference", "artifact_bytes"):
            capability_contract[name] = getattr(capability_type, name)

    return (
        CausalFactorizedCategoryAdmissionClosure, build, validate, bind_public)


(
    CausalFactorizedCategoryAdmissionClosure,
    build_causal_factorized_category_admission,
    validate_causal_factorized_category_admission,
    _bind_public,
) = _build_public_api()
_bind_public(
    CausalFactorizedCategoryAdmissionClosure,
    build_causal_factorized_category_admission,
    validate_causal_factorized_category_admission)
del _bind_public
del _build_public_api
