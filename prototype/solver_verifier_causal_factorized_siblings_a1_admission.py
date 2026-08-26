"""Join both factorized braided siblings with the current A1 closure.

The inputs are the issued category-only factorized admission, the issued
four-member A1 transitive closure, and the separately assured previously
unselected factorized braided sibling.  This adapter deep-resolves all three
process-local inputs and selects only their common-member dependency
subgraphs.  Exact comparison establishes that the unselected sibling, not the
historically selected sibling, is the A1 level-one presentation.  The adapter
therefore emits one six-member admission with one rank-two cross-lane join and
retains the other braided sibling as a distinct category class.

No proposal, category verifier, C6/C7, SP2, release, current-view, writer, or
product operation is run.  Source admission/member-set roots are not imported
as scientific dependencies, and every exposed authority remains false.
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
import solver_verifier_lane_neutral_factorized_category_admission_profile_registry \
    as FACTORIZED_REGISTRY
import solver_verifier_lane_neutral_factorized_siblings_a1_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_resolved_artifact_subclosure as SUBCLOSURE
import theory_factorized_braided_verified_sibling_member as SIBLING


class CausalFactorizedSiblingsA1AdmissionRejected(ValueError):
    """The three issued closures did not form the exact six-member graph."""


def _build_public_api():
    rejected = CausalFactorizedSiblingsA1AdmissionRejected
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    resolved_type = CLOSURE.ResolvedArtifactClosure
    factorized_type = FACTORIZED.CausalFactorizedCategoryAdmissionClosure
    a1_type = A1.CausalA1TransitiveClosure
    sibling_type = SIBLING.FactorizedBraidedVerifiedSiblingMember

    resolved_manifest_at = resolved_type.manifest.fget
    resolved_manifest_id_at = resolved_type.manifest_id.fget
    resolved_artifact_ids_at = resolved_type.artifact_ids.fget
    resolved_root_ids_at = resolved_type.root_ids.fget
    resolved_reference_at = resolved_type.artifact_reference
    resolved_bytes_at = resolved_type.artifact_bytes
    factorized_manifest_at = factorized_type.manifest.fget
    factorized_manifest_id_at = factorized_type.manifest_id.fget
    factorized_artifact_ids_at = factorized_type.artifact_ids.fget
    factorized_root_ids_at = factorized_type.root_ids.fget
    factorized_admission_id_at = factorized_type.admission_id.fget
    factorized_reference_at = factorized_type.artifact_reference
    factorized_bytes_at = factorized_type.artifact_bytes
    a1_manifest_at = a1_type.manifest.fget
    a1_manifest_id_at = a1_type.manifest_id.fget
    a1_artifact_ids_at = a1_type.artifact_ids.fget
    a1_root_ids_at = a1_type.root_ids.fget
    a1_reference_at = a1_type.artifact_reference
    a1_bytes_at = a1_type.artifact_bytes
    sibling_document_at = sibling_type.document.fget
    sibling_member_at = sibling_type.member.fget
    sibling_assignments_at = sibling_type.artifact_assignments.fget
    sibling_member_set_id_at = sibling_type.member_set_id.fget

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_reference = CONTRACT._validate_artifact_reference
    validate_factorized = (
        FACTORIZED.validate_causal_factorized_category_admission)
    validate_a1 = A1.validate_a1_transitive_closure
    validate_sibling = SIBLING.validate_verified_unselected_sibling_member
    compile_factorized_registry = (
        FACTORIZED_REGISTRY.
        compile_lane_neutral_factorized_category_admission_profile_registry_candidate)
    compile_registry = (
        REGISTRY.
        compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate)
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
    route_name = EVIDENCE.route_name
    profile_registry_schema = CLOSURE.PROFILE_REGISTRY_SCHEMA
    member_schema = COMMON.SCHEMA
    member_set_schema = SIBLING.MEMBER_SET_SCHEMA
    category_lane = "category_coordinates"
    symmetry_lane = "symmetry_coordinates"
    selected_route = "category_factorized_v1"
    sibling_route = "category_factorized_sibling_v1"
    symmetry_route = "symmetry_a1_v1"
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
        (FACTORIZED, "CausalFactorizedCategoryAdmissionClosure",
         factorized_type),
        (FACTORIZED, "validate_causal_factorized_category_admission",
         validate_factorized),
        (A1, "CausalA1TransitiveClosure", a1_type),
        (A1, "validate_a1_transitive_closure", validate_a1),
        (SIBLING, "FactorizedBraidedVerifiedSiblingMember", sibling_type),
        (SIBLING, "validate_verified_unselected_sibling_member",
         validate_sibling),
        (FACTORIZED_REGISTRY,
         "compile_lane_neutral_factorized_category_admission_profile_"
         "registry_candidate", compile_factorized_registry),
        (REGISTRY,
         "compile_lane_neutral_factorized_siblings_a1_admission_profile_"
         "registry_candidate", compile_registry),
        (CLOSURE, "resolve_closure", resolve_closure),
        (CLOSURE, "build_and_resolve_closure", build_and_resolve),
        (SUBCLOSURE, "reachable_artifact_assignments",
         reachable_assignments),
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
        (EVIDENCE, "route_name", route_name),
        (CLOSURE, "PROFILE_REGISTRY_SCHEMA", profile_registry_schema),
        (COMMON, "SCHEMA", member_schema),
        (SIBLING, "MEMBER_SET_SCHEMA", member_set_schema),
        (CLOSURE, "ResolvedArtifactClosure", resolved_type),
        (resolved_type, "manifest", resolved_type.manifest),
        (resolved_type, "manifest_id", resolved_type.manifest_id),
        (resolved_type, "artifact_ids", resolved_type.artifact_ids),
        (resolved_type, "root_ids", resolved_type.root_ids),
        (resolved_type, "artifact_reference", resolved_reference_at),
        (resolved_type, "artifact_bytes", resolved_bytes_at),
        (factorized_type, "manifest", factorized_type.manifest),
        (factorized_type, "manifest_id", factorized_type.manifest_id),
        (factorized_type, "artifact_ids", factorized_type.artifact_ids),
        (factorized_type, "root_ids", factorized_type.root_ids),
        (factorized_type, "admission_id", factorized_type.admission_id),
        (factorized_type, "artifact_reference", factorized_reference_at),
        (factorized_type, "artifact_bytes", factorized_bytes_at),
        (a1_type, "manifest", a1_type.manifest),
        (a1_type, "manifest_id", a1_type.manifest_id),
        (a1_type, "artifact_ids", a1_type.artifact_ids),
        (a1_type, "root_ids", a1_type.root_ids),
        (a1_type, "artifact_reference", a1_reference_at),
        (a1_type, "artifact_bytes", a1_bytes_at),
        (sibling_type, "document", sibling_type.document),
        (sibling_type, "member", sibling_type.member),
        (sibling_type, "artifact_assignments",
         sibling_type.artifact_assignments),
        (sibling_type, "member_set_id", sibling_type.member_set_id),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("factorized-siblings/A1 callpoints changed")
        if (
                globals().get(
                    "CausalFactorizedSiblingsA1AdmissionClosure") is not
                    public.get("type") or
                globals().get(
                    "build_causal_factorized_siblings_a1_admission") is not
                    public.get("build") or
                globals().get(
                    "validate_causal_factorized_siblings_a1_admission") is not
                    public.get("validate")):
            raise rejected("factorized-siblings/A1 public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            raise rejected("factorized-siblings/A1 capability changed")
        if (
                CLOSURE.PROFILE_REGISTRY_SCHEMA != profile_registry_schema or
                COMMON.SCHEMA != member_schema or
                SIBLING.MEMBER_SET_SCHEMA != member_set_schema):
            raise rejected("factorized-siblings/A1 protocol changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected(
                "factorized-siblings/A1 source is unavailable") from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("factorized-siblings/A1 source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected(
                "factorized-siblings/A1 value is not exact JSON") from exc

    def exact_assignment(reference, raw, label):
        if type(raw) is not bytes:
            raise rejected(label + " does not expose exact bytes")
        try:
            validate_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " has an invalid reference") from exc
        if expected != reference:
            raise rejected(label + " reference differs from exact bytes")
        return copy_exact(reference), raw

    def merge_assignments(target, assignments, label):
        try:
            values = tuple(assignments)
        except TypeError as exc:
            raise rejected(label + " assignments are not iterable") from exc
        for ordinal, assignment in enumerate(values, 1):
            if (
                    not isinstance(assignment, (tuple, list)) or
                    len(assignment) != 2):
                raise rejected(label + " assignment changed shape")
            reference, raw = exact_assignment(
                assignment[0], assignment[1],
                label + " " + str(ordinal))
            artifact_id = reference["artifact_id"]
            value = (reference, raw)
            prior = target.get(artifact_id)
            if prior is not None and prior != value:
                raise rejected("factorized-siblings/A1 artifacts collided")
            target[artifact_id] = value

    def assignment_artifacts(assignments):
        return {
            reference["artifact_id"]: raw
            for reference, raw in assignments.values()}

    def load_member(reference, artifacts, label):
        try:
            validate_reference(reference)
            if reference["artifact_schema"] != member_schema:
                raise rejected(label + " changed schema")
            raw = artifacts[reference["artifact_id"]]
            expected, _raw = exact_assignment(reference, raw, label)
            document = loads_exact_json(raw.decode("utf-8"))
            if expected != reference or canonical_bytes(document) != raw:
                raise rejected(label + " is not canonical exact JSON")
            validate_member(document)
            if member_reference(document) != reference:
                raise rejected(label + " reference changed")
            validate_member_with_artifacts(document, artifacts)
        except (KeyError, UnicodeError, TypeError, ValueError, RuntimeError) \
                as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " is invalid") from exc
        return document

    def factorized_member(closure):
        admission = validate_factorized(closure)
        manifest = factorized_manifest_at(closure)
        registry = compile_factorized_registry()
        try:
            if (
                    factorized_manifest_id_at(closure) !=
                        manifest["manifest_id"] or
                    factorized_root_ids_at(closure) !=
                        (factorized_admission_id_at(closure),) or
                    admission["admission_id"] !=
                        factorized_admission_id_at(closure) or
                    manifest["body"]["profile_registry"] !=
                        registry.reference):
                raise rejected("factorized source closure changed roots")
            assignments = tuple(
                exact_assignment(
                    factorized_reference_at(closure, artifact_id),
                    factorized_bytes_at(closure, artifact_id),
                    "factorized source closure")
                for artifact_id in factorized_artifact_ids_at(closure))
            resolved = resolve_closure(
                canonical_bytes(manifest), assignments, registry)
            reference = admission["body"]["source_members"][0]["member"]
            selected = reachable_assignments(resolved, (reference,))
            artifacts = {
                item["artifact_id"]: raw for item, raw in selected}
            member = load_member(
                reference, artifacts, "factorized source member")
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(
                "factorized source member could not be selected") from exc
        if (
                route_name(member) != selected_route or
                member["body"]["source_lane"] != category_lane or
                member["body"]["simple_object_rank"] != 2 or
                admission["body"]["source_member_count"] != 1 or
                admission["body"]["membership_count"] != 2 or
                admission["body"]["category_class_count"] != 2 or
                admission["body"]["cross_lane_join_count"] != 0):
            raise rejected("factorized source changed accounting")
        return member, selected, admission

    def a1_members(closure):
        manifest = validate_a1(closure)
        try:
            if (
                    a1_manifest_id_at(closure) != manifest["manifest_id"] or
                    tuple(sorted(a1_root_ids_at(closure))) !=
                        a1_root_ids_at(closure)):
                raise rejected("A1 source closure changed roots")
            top_registry_id = manifest["body"]["profile_registry"][
                "artifact_id"]
            rows = []
            registry_seen = False
            for artifact_id in a1_artifact_ids_at(closure):
                reference = a1_reference_at(closure, artifact_id)
                if artifact_id == top_registry_id:
                    if reference["artifact_schema"] != profile_registry_schema:
                        raise rejected("A1 source registry changed schema")
                    registry_seen = True
                    continue
                rows.append(exact_assignment(
                    reference, a1_bytes_at(closure, artifact_id),
                    "A1 source closure"))
            if not registry_seen:
                raise rejected("A1 source registry is absent")
            assignments = tuple(rows)
            artifacts = {
                reference["artifact_id"]: raw
                for reference, raw in assignments}
            members = tuple(
                load_member(
                    a1_reference_at(closure, artifact_id), artifacts,
                    "A1 source member")
                for artifact_id in a1_root_ids_at(closure))
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("A1 source members could not be selected") from exc
        members = tuple(sorted(
            members, key=lambda row: row["body"]["simple_object_rank"]))
        if (
                len(members) != 4 or
                any(route_name(member) != symmetry_route
                    for member in members) or
                [member["body"]["simple_object_rank"]
                 for member in members] != [2, 3, 4, 5]):
            raise rejected("A1 source changed accounting")
        return members, assignments, manifest

    def sibling_member(capability, registry):
        document = validate_sibling(capability)
        raw = canonical_bytes(document)
        root = artifact_reference(
            sibling_member_set_id_at(capability), member_set_schema, raw)
        try:
            resolved, _assignments = build_and_resolve(
                (root,), sibling_assignments_at(capability), registry)
            member_ref = document["body"]["member"]
            selected = reachable_assignments(resolved, (member_ref,))
            artifacts = {
                reference["artifact_id"]: value
                for reference, value in selected}
            member = load_member(
                member_ref, artifacts, "factorized sibling source member")
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected("factorized sibling could not be selected") from exc
        if (
                sibling_member_at(capability) != member or
                route_name(member) != sibling_route or
                member["body"]["source_lane"] != category_lane or
                member["body"]["simple_object_rank"] != 2):
            raise rejected("factorized sibling changed projection")
        return member, selected

    class CausalFactorizedSiblingsA1AdmissionClosure:
        """Immutable process-local six-member admission evidence."""

        __slots__ = (
            "_resolved", "_assignments", "_admission_id",
            "_source_category_manifest_id", "_source_a1_manifest_id",
            "_source_sibling_member_set_id", "_sealed",
        )

        def __init__(
                self, resolved, assignments, admission_id,
                source_category_manifest_id, source_a1_manifest_id,
                source_sibling_member_set_id, *, factory_token=None):
            if factory_token is not token:
                raise rejected(
                    "factorized-siblings/A1 closure lacks its exact factory")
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
            object.__setattr__(
                self, "_source_sibling_member_set_id",
                source_sibling_member_set_id)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                resolved_manifest_id_at(resolved),
                resolved_root_ids_at(resolved),
                resolved_artifact_ids_at(resolved), self._assignments,
                admission_id, source_category_manifest_id,
                source_a1_manifest_id, source_sibling_member_set_id)

        def __setattr__(self, _name, _value):
            raise AttributeError(
                "factorized-siblings/A1 closures are immutable")

        def __reduce__(self):
            raise TypeError(
                "factorized-siblings/A1 closures are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError(
                "factorized-siblings/A1 closures are process-local")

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
        def source_sibling_member_set_id(self):
            return self._source_sibling_member_set_id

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
            return resolved_reference_at(self._resolved, artifact_id)

        def artifact_bytes(self, artifact_id):
            return resolved_bytes_at(self._resolved, artifact_id)

    def build(factorized_closure, a1_closure, sibling_capability):
        """Build one six-member admission from three exact issued closures."""
        require_callpoints()
        if (
                type(factorized_closure) is not factorized_type or
                type(a1_closure) is not a1_type or
                type(sibling_capability) is not sibling_type):
            raise rejected(
                "factorized-siblings/A1 build requires its exact closures")
        registry = compile_registry()
        selected_member, factorized_rows, factorized_admission = \
            factorized_member(factorized_closure)
        symmetry_members, a1_rows, a1_manifest = a1_members(a1_closure)
        added_member, sibling_rows = sibling_member(
            sibling_capability, registry)

        merged = {}
        merge_assignments(
            merged, factorized_rows, "factorized member subclosure")
        merge_assignments(merged, a1_rows, "A1 member subclosure")
        merge_assignments(merged, sibling_rows, "sibling subclosure")
        artifacts = assignment_artifacts(merged)
        all_members = (selected_member, *symmetry_members, added_member)
        for member in all_members:
            validate_member_with_artifacts(member, artifacts)

        selected_members = [
            member for member in all_members
            if route_name(member) == selected_route]
        sibling_members = [
            member for member in all_members
            if route_name(member) == sibling_route]
        symmetry_members = sorted(
            (member for member in all_members
             if route_name(member) == symmetry_route),
            key=lambda member: member["body"]["simple_object_rank"])
        if (
                len(selected_members) != 1 or
                sibling_members != [added_member] or
                [member["body"]["simple_object_rank"]
                 for member in symmetry_members] != [2, 3, 4, 5]):
            raise rejected("six-member source routes changed")
        if (
                selected_member["body"][
                    "fusion_mathematical_category_identity"] !=
                    added_member["body"][
                        "fusion_mathematical_category_identity"] or
                selected_member["body"][
                    "braided_mathematical_category_identity"] ==
                    symmetry_members[0]["body"][
                        "braided_mathematical_category_identity"]):
            raise rejected("factorized sibling identities changed")

        join, join_rows = build_join(
            added_member, artifacts, symmetry_members[0], artifacts)
        merge_assignments(merged, join_rows, "cross-lane join")
        artifacts = assignment_artifacts(merged)
        admission, admission_rows = build_admission(
            all_members, (join,), artifacts)
        merge_assignments(merged, admission_rows, "six-member admission")
        admission_ref = admission_reference(admission)
        try:
            resolved, assignments = build_and_resolve(
                (admission_ref,),
                tuple(merged[key] for key in sorted(merged)), registry)
        except Exception as exc:
            raise rejected(
                "factorized-siblings/A1 admission did not resolve") from exc

        body = admission["body"]
        expected_ids = set(merged) | {registry.reference["artifact_id"]}
        source_roots = {
            factorized_admission["admission_id"],
            sibling_member_set_id_at(sibling_capability),
        }
        if (
                resolved_root_ids_at(resolved) !=
                    (admission_ref["artifact_id"],) or
                set(resolved_artifact_ids_at(resolved)) != expected_ids or
                source_roots & expected_ids or
                body["source_member_count"] != 6 or
                body["membership_count"] != 12 or
                body["category_class_count"] != 9 or
                body["fusion_category_class_count"] != 4 or
                body["braided_category_class_count"] != 5 or
                body["cross_lane_join_count"] != 1 or
                body["source_lanes"] != [category_lane, symmetry_lane]):
            raise rejected("factorized-siblings/A1 accounting changed")
        return CausalFactorizedSiblingsA1AdmissionClosure(
            resolved, assignments, admission["admission_id"],
            factorized_manifest_id_at(factorized_closure),
            a1_manifest["manifest_id"],
            sibling_member_set_id_at(sibling_capability),
            factory_token=token)

    def validate(closure):
        """Freshly resolve one issued closure and return its admission root."""
        require_callpoints()
        if type(closure) is not CausalFactorizedSiblingsA1AdmissionClosure:
            raise rejected(
                "factorized-siblings/A1 validation requires exact type")
        state = issued.get(closure)
        if state != (
                resolved_manifest_id_at(closure._resolved),
                resolved_root_ids_at(closure._resolved),
                resolved_artifact_ids_at(closure._resolved),
                closure._assignments, closure._admission_id,
                closure._source_category_manifest_id,
                closure._source_a1_manifest_id,
                closure._source_sibling_member_set_id):
            raise rejected("factorized-siblings/A1 capability state changed")
        assignments = tuple(
            (loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in closure._assignments)
        registry = compile_registry()
        try:
            reopened = resolve_closure(
                canonical_bytes(resolved_manifest_at(closure._resolved)),
                assignments, registry)
            raw = resolved_bytes_at(reopened, closure._admission_id)
            admission = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(admission) != raw:
                raise rejected(
                    "factorized-siblings/A1 root is not canonical")
            validate_admission(admission)
            artifacts = {
                artifact_id: resolved_bytes_at(reopened, artifact_id)
                for artifact_id in resolved_artifact_ids_at(reopened)}
            validate_admission_with_artifacts(admission, artifacts)
        except Exception as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(
                "factorized-siblings/A1 fresh validation failed") from exc
        body = admission["body"]
        member_documents = [
            load_member(row["member"], artifacts, "reopened source member")
            for row in body["source_members"]]
        routes = [route_name(member) for member in member_documents]
        if (
                admission["admission_id"] != closure._admission_id or
                resolved_manifest_id_at(reopened) !=
                    resolved_manifest_id_at(closure._resolved) or
                resolved_root_ids_at(reopened) !=
                    resolved_root_ids_at(closure._resolved) or
                resolved_artifact_ids_at(reopened) !=
                    resolved_artifact_ids_at(closure._resolved) or
                routes.count(selected_route) != 1 or
                routes.count(sibling_route) != 1 or
                routes.count(symmetry_route) != 4 or
                body["source_member_count"] != 6 or
                body["membership_count"] != 12 or
                body["category_class_count"] != 9 or
                body["fusion_category_class_count"] != 4 or
                body["braided_category_class_count"] != 5 or
                body["cross_lane_join_count"] != 1):
            raise rejected("factorized-siblings/A1 closure changed")
        return admission

    def bind(capability_type, build_function, validate_function):
        if public:
            raise rejected("factorized-siblings/A1 route was bound twice")
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "manifest", "manifest_id", "artifact_ids", "root_ids",
                "admission_id", "source_category_manifest_id",
                "source_a1_manifest_id",
                "source_sibling_member_set_id", "scientific_authority",
                "admission_authority", "category_identity_authority",
                "standalone_durable_authority", "lifecycle_authority",
                "release_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "artifact_reference", "artifact_bytes"):
            capability_contract[name] = getattr(capability_type, name)

    bind(CausalFactorizedSiblingsA1AdmissionClosure, build, validate)
    return CausalFactorizedSiblingsA1AdmissionClosure, build, validate


(
    CausalFactorizedSiblingsA1AdmissionClosure,
    build_causal_factorized_siblings_a1_admission,
    validate_causal_factorized_siblings_a1_admission,
) = _build_public_api()
del _build_public_api
