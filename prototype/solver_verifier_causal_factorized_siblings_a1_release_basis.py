"""Causal six-member factorized-siblings/A1 release-basis adapter.

This adapter accepts only the issued process-local six-member admission,
deep-resolves its exact 157-profile graph, replaces the historical registry at
the outer boundary, and adds the generic F/R assurances plus the exact
five-class braided partition under the 159-profile successor.  The admission
bytes and all scientific dependencies are reused exactly.

No producer, verifier, category algebra, qualification, external comparison,
release, current-view, writer, or product entrypoint is invoked.  The returned
capability and every serialized claim remain authority-free.
"""

from __future__ import annotations

import builtins
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_factorized_siblings_a1_admission as ADMITTED
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_siblings_a1_admission_profile_registry \
    as SOURCE_REGISTRY
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_verified_category as COMMON


class CausalFactorizedSiblingsA1ReleaseBasisRejected(ValueError):
    """The issued six-member admission did not close its release basis."""


def _build_public_api():
    rejected = CausalFactorizedSiblingsA1ReleaseBasisRejected
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    admission_type = ADMITTED.CausalFactorizedSiblingsA1AdmissionClosure
    resolved_type = CLOSURE.ResolvedArtifactClosure
    admission_manifest_at = admission_type.manifest.fget
    admission_manifest_id_at = admission_type.manifest_id.fget
    admission_artifact_ids_at = admission_type.artifact_ids.fget
    admission_root_ids_at = admission_type.root_ids.fget
    admission_id_at = admission_type.admission_id.fget
    admission_reference_at = admission_type.artifact_reference
    admission_bytes_at = admission_type.artifact_bytes
    resolved_manifest_at = resolved_type.manifest.fget
    resolved_manifest_id_at = resolved_type.manifest_id.fget
    resolved_artifact_ids_at = resolved_type.artifact_ids.fget
    resolved_root_ids_at = resolved_type.root_ids.fget
    resolved_reference_at = resolved_type.artifact_reference
    resolved_bytes_at = resolved_type.artifact_bytes

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_reference = CONTRACT._validate_artifact_reference
    validate_admission_closure = (
        ADMITTED.validate_causal_factorized_siblings_a1_admission)
    compile_source_registry = (
        SOURCE_REGISTRY.
        compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate)
    compile_registry = (
        REGISTRY.
        compile_factorized_siblings_a1_release_basis_profile_registry_candidate)
    resolve_closure = CLOSURE.resolve_closure
    build_and_resolve = CLOSURE.build_and_resolve_closure
    validate_admission = ADMISSION.validate_admission
    validate_admission_with_artifacts = (
        ADMISSION.validate_admission_with_artifacts)
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    build_basis = BASIS.build_factorized_siblings_a1_release_basis_candidate
    root_reference = BASIS.factorized_siblings_a1_release_basis_root_reference
    loads_root = BASIS.loads_factorized_siblings_a1_release_basis_root
    validate_root_with_artifacts = (
        BASIS.validate_factorized_siblings_a1_release_basis_root_with_artifacts)
    profile_registry_schema = CLOSURE.PROFILE_REGISTRY_SCHEMA
    member_schema = COMMON.SCHEMA
    admission_schema = ADMISSION.SCHEMA
    root_schema = BASIS.ROOT_SCHEMA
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
        (CONTRACT, "_validate_artifact_reference", validate_reference),
        (ADMITTED, "CausalFactorizedSiblingsA1AdmissionClosure",
         admission_type),
        (ADMITTED, "validate_causal_factorized_siblings_a1_admission",
         validate_admission_closure),
        (SOURCE_REGISTRY,
         "compile_lane_neutral_factorized_siblings_a1_admission_profile_"
         "registry_candidate", compile_source_registry),
        (REGISTRY,
         "compile_factorized_siblings_a1_release_basis_profile_registry_"
         "candidate", compile_registry),
        (CLOSURE, "resolve_closure", resolve_closure),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (ADMISSION, "validate_admission", validate_admission),
        (ADMISSION, "validate_admission_with_artifacts",
         validate_admission_with_artifacts),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (BASIS, "build_factorized_siblings_a1_release_basis_candidate",
         build_basis),
        (BASIS, "factorized_siblings_a1_release_basis_root_reference",
         root_reference),
        (BASIS, "loads_factorized_siblings_a1_release_basis_root",
         loads_root),
        (BASIS,
         "validate_factorized_siblings_a1_release_basis_root_with_artifacts",
         validate_root_with_artifacts),
        (CLOSURE, "PROFILE_REGISTRY_SCHEMA", profile_registry_schema),
        (COMMON, "SCHEMA", member_schema),
        (ADMISSION, "SCHEMA", admission_schema),
        (BASIS, "ROOT_SCHEMA", root_schema),
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "manifest_id", resolved_type.manifest_id),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "root_ids", resolved_type.root_ids),
        (resolved_type, "artifact_reference", resolved_reference_at),
        (resolved_type, "artifact_bytes", resolved_bytes_at),
        (admission_type, "manifest", admission_type.manifest),
        (admission_type, "manifest_id", admission_type.manifest_id),
        (admission_type, "artifact_ids", admission_type.artifact_ids),
        (admission_type, "root_ids", admission_type.root_ids),
        (admission_type, "admission_id", admission_type.admission_id),
        (admission_type, "artifact_reference", admission_reference_at),
        (admission_type, "artifact_bytes", admission_bytes_at),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected(
                "causal factorized-siblings/A1 basis callpoints changed")
        if (
                globals().get("CausalFactorizedSiblingsA1ReleaseBasisClosure")
                    is not public.get("type") or
                globals().get("build_causal_factorized_siblings_a1_release_"
                              "basis") is not public.get("build") or
                globals().get("validate_causal_factorized_siblings_a1_"
                              "release_basis") is not public.get("validate")):
            raise rejected(
                "causal factorized-siblings/A1 basis public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            raise rejected(
                "causal factorized-siblings/A1 basis capability changed")
        if (
                CLOSURE.PROFILE_REGISTRY_SCHEMA != profile_registry_schema or
                COMMON.SCHEMA != member_schema or
                ADMISSION.SCHEMA != admission_schema or
                BASIS.ROOT_SCHEMA != root_schema):
            raise rejected(
                "causal factorized-siblings/A1 basis protocol changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected(
                "causal factorized-siblings/A1 basis source unavailable") \
                from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected(
                "causal factorized-siblings/A1 basis source changed")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("causal basis value is not exact JSON") from exc

    def exact_assignment(reference, raw, label):
        if type(raw) is not bytes:
            raise rejected(label + " is not exact bytes")
        try:
            validate_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " reference is invalid") from exc
        if expected != reference:
            raise rejected(label + " differs from exact bytes")
        return copy_exact(reference), raw

    def merge(target, assignments, label):
        try:
            rows = tuple(assignments)
        except TypeError as exc:
            raise rejected(label + " assignments are not iterable") from exc
        for index, assignment in enumerate(rows, 1):
            if (
                    not isinstance(assignment, (tuple, list)) or
                    len(assignment) != 2):
                raise rejected(label + " assignment changed shape")
            reference, raw = exact_assignment(
                assignment[0], assignment[1],
                label + " " + str(index))
            value = (reference, raw)
            prior = target.get(reference["artifact_id"])
            if prior is not None and prior != value:
                raise rejected("causal basis artifact collided")
            target[reference["artifact_id"]] = value

    class CausalFactorizedSiblingsA1ReleaseBasisClosure:
        """Immutable process-local six-member release-basis graph."""

        __slots__ = (
            "_resolved", "_assignments", "_root_id",
            "_source_admission_manifest_id", "_sealed")

        def __init__(self, resolved, assignments, root_id,
                     source_admission_manifest_id, *, factory_token=None):
            if factory_token is not token:
                raise rejected("causal basis closure lacks exact factory")
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", tuple(
                (canonical_bytes(reference), raw)
                for reference, raw in assignments))
            object.__setattr__(self, "_root_id", root_id)
            object.__setattr__(
                self, "_source_admission_manifest_id",
                source_admission_manifest_id)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved_manifest_id_at(resolved),
                resolved_root_ids_at(resolved),
                resolved_artifact_ids_at(resolved), self._assignments,
                root_id, source_admission_manifest_id)

        def __setattr__(self, _name, _value):
            raise AttributeError("causal basis closures are immutable")

        def __reduce__(self):
            raise TypeError("causal basis closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("causal basis closures are process-local")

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
        def source_admission_manifest_id(self):
            return self._source_admission_manifest_id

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
            return resolved_reference_at(self._resolved, artifact_id)

        def artifact_bytes(self, artifact_id):
            return resolved_bytes_at(self._resolved, artifact_id)

    def build(admission_closure):
        require_callpoints()
        if type(admission_closure) is not admission_type:
            raise rejected("causal basis requires exact admission closure")
        admission = validate_admission_closure(admission_closure)
        manifest = admission_manifest_at(admission_closure)
        source_registry = compile_source_registry()
        if (
                admission_manifest_id_at(admission_closure) !=
                    manifest["manifest_id"] or
                admission_root_ids_at(admission_closure) !=
                    (admission_id_at(admission_closure),) or
                admission["admission_id"] !=
                    admission_id_at(admission_closure) or
                manifest["body"]["profile_registry"] !=
                    source_registry.reference):
            raise rejected("causal basis source roots changed")
        source_registry_id = source_registry.reference["artifact_id"]
        source_assignments = []
        for artifact_id in admission_artifact_ids_at(admission_closure):
            reference = admission_reference_at(
                admission_closure, artifact_id)
            if artifact_id == source_registry_id:
                if reference["artifact_schema"] != profile_registry_schema:
                    raise rejected("causal basis source registry changed")
                continue
            source_assignments.append(exact_assignment(
                reference, admission_bytes_at(admission_closure, artifact_id),
                "causal basis source"))
        try:
            original_assignments = tuple(
                exact_assignment(
                    admission_reference_at(admission_closure, artifact_id),
                    admission_bytes_at(admission_closure, artifact_id),
                    "causal basis original source")
                for artifact_id in admission_artifact_ids_at(
                    admission_closure))
            source_resolved = resolve_closure(
                canonical_bytes(manifest), original_assignments,
                source_registry)
        except Exception as exc:
            raise rejected("causal basis source did not resolve") from exc
        if (
                resolved_manifest_id_at(source_resolved) !=
                    admission_manifest_id_at(admission_closure) or
                resolved_root_ids_at(source_resolved) !=
                    admission_root_ids_at(admission_closure) or
                resolved_artifact_ids_at(source_resolved) !=
                    admission_artifact_ids_at(admission_closure)):
            raise rejected("causal basis source resolution changed")

        merged = {}
        merge(merged, source_assignments, "causal basis source")
        artifacts = {
            reference["artifact_id"]: raw
            for reference, raw in merged.values()}
        members = []
        for row in admission["body"]["source_members"]:
            reference = row["member"]
            try:
                raw = artifacts[reference["artifact_id"]]
                exact_reference, _raw = exact_assignment(
                    reference, raw, "causal basis member")
                member = loads_exact_json(raw.decode("utf-8"))
                if (
                        canonical_bytes(member) != raw or
                        member_reference(member) != exact_reference):
                    raise rejected("causal basis member changed bytes")
                validate_member(member)
                validate_member_with_artifacts(member, artifacts)
            except (KeyError, UnicodeError, TypeError, ValueError,
                    RuntimeError) as exc:
                if isinstance(exc, rejected):
                    raise
                raise rejected("causal basis member is invalid") from exc
            members.append(member)

        result = build_basis(admission, tuple(members), artifacts)
        merge(merged, result["generated_assignments"],
              "causal basis generated")
        root = result["root"]
        root_ref = root_reference(root)
        registry = compile_registry()
        try:
            resolved, assignments = build_and_resolve(
                (root_ref,), tuple(merged[key] for key in sorted(merged)),
                registry)
            fresh_artifacts = {
                artifact_id: resolved_bytes_at(resolved, artifact_id)
                for artifact_id in resolved_artifact_ids_at(resolved)}
            validate_root_with_artifacts(root, fresh_artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("causal basis graph did not resolve") from exc
        expected_ids = set(merged) | {registry.reference["artifact_id"]}
        body = root["body"]
        if (
                resolved_root_ids_at(resolved) !=
                    (root_ref["artifact_id"],) or
                set(resolved_artifact_ids_at(resolved)) != expected_ids or
                source_registry_id in expected_ids or
                body["member_count"] != 6 or
                body["assurance_count"] != 12 or
                body["class_count"] != 5 or
                body["pair_proof_count"] != 11):
            raise rejected("causal basis accounting changed")
        return CausalFactorizedSiblingsA1ReleaseBasisClosure(
            resolved, assignments, root["root_id"],
            admission_manifest_id_at(admission_closure),
            factory_token=token)

    def validate(closure):
        require_callpoints()
        if type(closure) is not CausalFactorizedSiblingsA1ReleaseBasisClosure:
            raise rejected("causal basis validation requires exact type")
        state = issued.get(closure)
        if state != (
                resolved_manifest_id_at(closure._resolved),
                resolved_root_ids_at(closure._resolved),
                resolved_artifact_ids_at(closure._resolved),
                closure._assignments, closure._root_id,
                closure._source_admission_manifest_id):
            raise rejected("causal basis capability changed")
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        registry = compile_registry()
        try:
            reopened = resolve_closure(
                canonical_bytes(resolved_manifest_at(closure._resolved)),
                assignments, registry)
            raw = resolved_bytes_at(reopened, closure._root_id)
            root = loads_root(raw)
            artifacts = {
                artifact_id: resolved_bytes_at(reopened, artifact_id)
                for artifact_id in resolved_artifact_ids_at(reopened)}
            validate_root_with_artifacts(root, artifacts)
        except Exception as exc:
            raise rejected("causal basis fresh validation failed") from exc
        if (
                root["root_id"] != closure._root_id or
                resolved_manifest_id_at(reopened) !=
                    resolved_manifest_id_at(closure._resolved) or
                resolved_root_ids_at(reopened) !=
                    resolved_root_ids_at(closure._resolved) or
                resolved_artifact_ids_at(reopened) !=
                    resolved_artifact_ids_at(closure._resolved)):
            raise rejected("causal basis reopened closure changed")
        return root

    def bind(capability_type, build_function, validate_function):
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "manifest", "manifest_id", "artifact_ids", "root_ids",
                "root_id", "source_admission_manifest_id",
                "scientific_authority", "release_qualification_authority",
                "release_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "artifact_reference", "artifact_bytes"):
            capability_contract[name] = getattr(capability_type, name)

    bind(CausalFactorizedSiblingsA1ReleaseBasisClosure, build, validate)
    return CausalFactorizedSiblingsA1ReleaseBasisClosure, build, validate


(
    CausalFactorizedSiblingsA1ReleaseBasisClosure,
    build_causal_factorized_siblings_a1_release_basis,
    validate_causal_factorized_siblings_a1_release_basis,
) = _build_public_api()
del _build_public_api
