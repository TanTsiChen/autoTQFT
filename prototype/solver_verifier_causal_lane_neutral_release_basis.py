"""Causal adapter from category/A1 admission to one release-basis closure.

The adapter accepts only the issued process-local category/A1 admission
capability.  It adds the authority-free release-basis assurances and exact
identity partition, then resolves the resulting root through the 145-profile
successor registry.  The already complete admission evidence graph is reused
byte for byte; its historical profile registry is replaced only at the outer
closure boundary.

This module invokes no producer, category algebra, C6, C7, qualification,
current-view, writer, or product entrypoint.
"""

import builtins
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_lane_neutral_category_a1_admission as ADMITTED
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_release_basis as BASIS
import solver_verifier_lane_neutral_release_basis_profile_registry as REGISTRY
import solver_verifier_lane_neutral_verified_category as COMMON


class CausalLaneNeutralReleaseBasisRejected(ValueError):
    """The admitted category/A1 scope did not close its release basis."""


def _build_public_api():
    rejected = CausalLaneNeutralReleaseBasisRejected
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    admission_type = ADMITTED.CausalLaneNeutralCategoryA1AdmissionClosure
    validate_admission_closure = (
        ADMITTED.validate_lane_neutral_category_a1_admission_closure)
    admission_manifest_at = admission_type.manifest.fget
    admission_manifest_id_at = admission_type.manifest_id.fget
    admission_artifact_ids_at = admission_type.artifact_ids.fget
    admission_root_ids_at = admission_type.root_ids.fget
    admission_artifact_reference_at = admission_type.artifact_reference
    admission_artifact_bytes_at = admission_type.artifact_bytes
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
    admission_reference = ADMISSION.admission_reference
    validate_member = COMMON.validate_member
    member_reference = COMMON.member_reference
    build_basis = BASIS.build_release_basis_candidate
    root_reference = BASIS.root_reference
    loads_root = BASIS.loads_root
    validate_root_with_artifacts = BASIS.validate_root_with_artifacts
    compile_registry = (
        REGISTRY.compile_lane_neutral_release_basis_profile_registry_candidate)
    build_and_resolve = CLOSURE.build_and_resolve_closure
    resolve_closure = CLOSURE.resolve_closure
    profile_registry_schema = CLOSURE.PROFILE_REGISTRY_SCHEMA
    common_schema = COMMON.SCHEMA
    sha256 = hashlib.sha256
    open_file = builtins.open
    source_path = __file__

    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()

    guarded = (
        (ADMITTED, "CausalLaneNeutralCategoryA1AdmissionClosure",
         admission_type),
        (ADMITTED,
         "validate_lane_neutral_category_a1_admission_closure",
         validate_admission_closure),
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (ADMISSION, "admission_reference", admission_reference),
        (COMMON, "validate_member", validate_member),
        (COMMON, "member_reference", member_reference),
        (BASIS, "build_release_basis_candidate", build_basis),
        (BASIS, "root_reference", root_reference),
        (BASIS, "loads_root", loads_root),
        (BASIS, "validate_root_with_artifacts",
         validate_root_with_artifacts),
        (REGISTRY,
         "compile_lane_neutral_release_basis_profile_registry_candidate",
         compile_registry),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (CLOSURE, "resolve_closure", resolve_closure),
        (CLOSURE, "PROFILE_REGISTRY_SCHEMA", profile_registry_schema),
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (COMMON, "SCHEMA", common_schema),
        (admission_type, "manifest", admission_type.manifest),
        (admission_type, "manifest_id", admission_type.manifest_id),
        (admission_type, "artifact_ids", admission_type.artifact_ids),
        (admission_type, "root_ids", admission_type.root_ids),
        (admission_type, "artifact_reference",
         admission_artifact_reference_at),
        (admission_type, "artifact_bytes", admission_artifact_bytes_at),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "manifest_id", resolved_type.manifest_id),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "root_ids", resolved_type.root_ids),
        (resolved_type, "artifact_reference",
         resolved_artifact_reference_at),
        (resolved_type, "artifact_bytes", resolved_artifact_bytes_at),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("causal release-basis callpoints changed")
        if (
                globals().get("CausalLaneNeutralReleaseBasisClosure") is not
                    public.get("type") or
                globals().get("build_causal_lane_neutral_release_basis") is
                    not public.get("build") or
                globals().get("validate_causal_lane_neutral_release_basis") is
                    not public.get("validate")):
            raise rejected("causal release-basis public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            raise rejected("causal release-basis capability contract changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected("causal release-basis source is unavailable") \
                from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("causal release-basis source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("causal release-basis value is not exact JSON") \
                from exc

    def exact_assignment(reference, raw, label):
        if type(raw) is not bytes:
            raise rejected(label + " is not exact bytes")
        try:
            validate_artifact_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " reference is invalid") from exc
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
            value = (reference, raw)
            prior = target.get(reference["artifact_id"])
            if prior is not None and prior != value:
                raise rejected("causal release-basis artifact address collided")
            target[reference["artifact_id"]] = value

    class CausalLaneNeutralReleaseBasisClosure:
        """Immutable, process-local, authority-free release-basis graph."""

        __slots__ = ("_resolved", "_assignments", "_root_id", "_sealed")

        def __init__(self, resolved, assignments, root_id, *, factory_token=None):
            if factory_token is not token:
                raise rejected("release-basis closure lacks its exact factory")
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", tuple(
                (canonical_bytes(reference), raw)
                for reference, raw in assignments))
            object.__setattr__(self, "_root_id", root_id)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved_manifest_id_at(resolved),
                resolved_root_ids_at(resolved),
                resolved_artifact_ids_at(resolved), self._assignments,
                root_id)

        def __setattr__(self, _name, _value):
            raise AttributeError("release-basis closures are immutable")

        def __reduce__(self):
            raise TypeError("release-basis closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("release-basis closures are process-local")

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
        def root_id(self):
            return self._root_id

        @property
        def scientific_authority(self):
            return False

        @property
        def release_qualification_authority(self):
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

    def build(admission_closure):
        """Build the exact authority-free release basis from issued admission."""
        require_callpoints()
        if type(admission_closure) is not admission_type:
            raise rejected("release basis requires exact admission capability")
        admission = validate_admission_closure(admission_closure)
        old_manifest = admission_manifest_at(admission_closure)
        try:
            old_registry_id = old_manifest["body"]["profile_registry"][
                "artifact_id"]
        except (KeyError, TypeError) as exc:
            raise rejected("admission closure registry binding is invalid") \
                from exc
        merged = {}
        for artifact_id in admission_artifact_ids_at(admission_closure):
            reference = admission_artifact_reference_at(
                admission_closure, artifact_id)
            raw = admission_artifact_bytes_at(admission_closure, artifact_id)
            if artifact_id == old_registry_id:
                if reference["artifact_schema"] != profile_registry_schema:
                    raise rejected("admission registry artifact changed schema")
                continue
            merge_assignments(merged, ((reference, raw),), "admission closure")
        artifacts = {
            artifact_id: raw
            for artifact_id, (_reference, raw) in merged.items()}
        if admission_reference(admission)["artifact_id"] not in artifacts:
            raise rejected("admission root is absent from its exact graph")
        members = []
        for row in admission["body"]["source_members"]:
            try:
                raw = artifacts[row["member"]["artifact_id"]]
                member = loads_exact_json(raw.decode("utf-8"))
                if canonical_bytes(member) != raw:
                    raise rejected("admitted member is not canonical")
                validate_member(member)
                if member_reference(member) != row["member"]:
                    raise rejected("admitted member reference changed")
            except (KeyError, UnicodeError, TypeError, ValueError) as exc:
                if isinstance(exc, rejected):
                    raise
                raise rejected("admitted member bytes are invalid") from exc
            members.append(member)
        basis = build_basis(admission, tuple(members), artifacts)
        merge_assignments(
            merged, basis["generated_assignments"], "release-basis claims")
        registry = compile_registry()
        root_ref = root_reference(basis["root"])
        try:
            resolved, canonical_assignments = build_and_resolve(
                (root_ref,), tuple(merged[key] for key in sorted(merged)),
                registry)
            fresh = resolve_closure(
                canonical_bytes(resolved_manifest_at(resolved)),
                canonical_assignments, registry)
            fresh_artifacts = {
                artifact_id: resolved_artifact_bytes_at(fresh, artifact_id)
                for artifact_id in resolved_artifact_ids_at(fresh)}
            validate_root_with_artifacts(basis["root"], fresh_artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("causal release-basis graph did not resolve") \
                from exc
        expected_ids = set(merged) | {registry.reference["artifact_id"]}
        if (
                resolved_root_ids_at(resolved) != (root_ref["artifact_id"],) or
                resolved_root_ids_at(fresh) != resolved_root_ids_at(resolved) or
                resolved_artifact_ids_at(fresh) !=
                    resolved_artifact_ids_at(resolved) or
                set(resolved_artifact_ids_at(resolved)) != expected_ids):
            raise rejected("causal release-basis graph changed on fresh replay")
        return CausalLaneNeutralReleaseBasisClosure(
            resolved, canonical_assignments, root_ref["artifact_id"],
            factory_token=token)

    def validate(closure):
        """Freshly replay one issued release-basis closure and return its root."""
        require_callpoints()
        if type(closure) is not CausalLaneNeutralReleaseBasisClosure:
            raise rejected("release-basis validation requires exact type")
        state = issued.get(closure)
        if state != (
                resolved_manifest_id_at(closure._resolved),
                resolved_root_ids_at(closure._resolved),
                resolved_artifact_ids_at(closure._resolved),
                closure._assignments, closure._root_id):
            raise rejected("release-basis capability state changed")
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        registry = compile_registry()
        try:
            reopened = resolve_closure(
                canonical_bytes(resolved_manifest_at(closure._resolved)),
                assignments, registry)
            raw = resolved_artifact_bytes_at(reopened, closure._root_id)
            root = loads_root(raw)
            artifacts = {
                artifact_id: resolved_artifact_bytes_at(reopened, artifact_id)
                for artifact_id in resolved_artifact_ids_at(reopened)}
            validate_root_with_artifacts(root, artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("release-basis fresh validation failed") from exc
        if (
                root_reference(root)["artifact_id"] != closure._root_id or
                resolved_manifest_id_at(reopened) !=
                    resolved_manifest_id_at(closure._resolved) or
                resolved_root_ids_at(reopened) !=
                    resolved_root_ids_at(closure._resolved) or
                resolved_artifact_ids_at(reopened) !=
                    resolved_artifact_ids_at(closure._resolved)):
            raise rejected("release-basis closure changed on fresh validation")
        return root

    def bind_public(capability_type, build_function, validate_function):
        if public:
            raise rejected("release-basis public route was bound twice")
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "manifest", "manifest_id", "artifact_ids", "root_ids",
                "root_id", "scientific_authority",
                "release_qualification_authority", "release_authority",
                "current_view_authority", "writer_authority",
                "product_authority", "artifact_reference",
                "artifact_bytes"):
            capability_contract[name] = getattr(capability_type, name)

    return CausalLaneNeutralReleaseBasisClosure, build, validate, bind_public


(
    CausalLaneNeutralReleaseBasisClosure,
    build_causal_lane_neutral_release_basis,
    validate_causal_lane_neutral_release_basis,
    _bind_public,
) = _build_public_api()
_bind_public(
    CausalLaneNeutralReleaseBasisClosure,
    build_causal_lane_neutral_release_basis,
    validate_causal_lane_neutral_release_basis)
del _bind_public
del _build_public_api
