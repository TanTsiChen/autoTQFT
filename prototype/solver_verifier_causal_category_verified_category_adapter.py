#!/usr/bin/env python3
"""Current category-coordinate C7 to lane-neutral member compiler.

The public route consumes one exact current independent-C7 closure rooted at
an F/R manifest.  It replays only content and parent joins: the existing
category-v2 adapter checks membership/C7 agreement, the existing C6 assurance
validator checks its resolved wrapper graph, and the category C6 normalizer
exposes explicit independent/composite receipts.  The compiler then invokes
the common lane-neutral member builder.

No producer, C4/C5 verifier, C6/C7 mathematical evaluator, quotient,
admission, reference, release, current-view, writer, or product entrypoint is
called.  The returned bundle is process-local candidate data and carries no
standalone durable or scientific authority.
"""

import builtins
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_category_v2_scalar_a1_adapter as CATEGORY_ADAPTER
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_c6_assurance as C6_ASSURANCE
import solver_verifier_cr1_category_c6_composite as C6_COMPOSITE
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_independent_c7 as C7
import solver_verifier_lane_neutral_verified_category as COMMON


class CausalCategoryVerifiedCategoryAdapterRejected(ValueError):
    """The exact current category evidence graph did not close."""


def _build_public_api():
    rejected = CausalCategoryVerifiedCategoryAdapterRejected
    resolved_type = CLOSURE.ResolvedArtifactClosure
    artifact_reference_at = resolved_type.artifact_reference
    artifact_bytes_at = resolved_type.artifact_bytes

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    document_reference = CONTRACT.document_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    c7_validate_manifest = C7.validate_manifest
    c7_manifest_reference = C7.manifest_reference
    c7_loads_replay = C7.loads_replay
    c7_replay_reference = C7.replay_reference
    membership_loads_manifest = MEMBERSHIP.loads_manifest
    membership_manifest_reference = MEMBERSHIP.manifest_reference
    adapt_membership_chain = CATEGORY_ADAPTER.adapt_membership_chain
    loads_assurance = C6_ASSURANCE.loads_assurance
    validate_resolved_assurance = C6_ASSURANCE.validate_resolved_assurance
    assurance_reference = C6_ASSURANCE.assurance_reference
    loads_wrapper = C6_RECORDS.loads_wrapper
    wrapper_reference = C6_RECORDS.wrapper_reference
    compose_receipts = C6_COMPOSITE.compose_category_c6_assurance_receipts
    validate_resolved_chain = CR1._validate_resolved_chain
    validate_spine_identity = K2.validate_spine_identity
    validate_based_ring_identity = K2.validate_based_ring_identity
    build_common_member = COMMON.build_braided_member_candidate
    validate_common_member = COMMON.validate_member
    validate_common_with_artifacts = COMMON.validate_member_with_artifacts
    common_member_reference = COMMON.member_reference
    sha256 = hashlib.sha256
    open_file = builtins.open
    source_path = __file__
    current_registry_id = C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID

    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()

    guarded_callpoints = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "document_reference", document_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (C7, "validate_manifest", c7_validate_manifest),
        (C7, "manifest_reference", c7_manifest_reference),
        (C7, "loads_replay", c7_loads_replay),
        (C7, "replay_reference", c7_replay_reference),
        (MEMBERSHIP, "loads_manifest", membership_loads_manifest),
        (MEMBERSHIP, "manifest_reference", membership_manifest_reference),
        (CATEGORY_ADAPTER, "adapt_membership_chain",
         adapt_membership_chain),
        (C6_ASSURANCE, "loads_assurance", loads_assurance),
        (C6_ASSURANCE, "validate_resolved_assurance",
         validate_resolved_assurance),
        (C6_ASSURANCE, "assurance_reference", assurance_reference),
        (C6_RECORDS, "loads_wrapper", loads_wrapper),
        (C6_RECORDS, "wrapper_reference", wrapper_reference),
        (C6_COMPOSITE, "compose_category_c6_assurance_receipts",
         compose_receipts),
        (CR1, "_validate_resolved_chain", validate_resolved_chain),
        (K2, "validate_spine_identity", validate_spine_identity),
        (K2, "validate_based_ring_identity", validate_based_ring_identity),
        (COMMON, "build_braided_member_candidate", build_common_member),
        (COMMON, "validate_member", validate_common_member),
        (COMMON, "validate_member_with_artifacts",
         validate_common_with_artifacts),
        (COMMON, "member_reference", common_member_reference),
        (CLOSURE.ResolvedArtifactClosure, "artifact_reference",
         artifact_reference_at),
        (CLOSURE.ResolvedArtifactClosure, "artifact_bytes",
         artifact_bytes_at),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded_callpoints):
            raise rejected("category compiler callpoint closure changed")
        if C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID != current_registry_id:
            raise rejected("category compiler current registry binding changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected("category compiler source is unavailable") from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("category compiler source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("category compiler value is not exact JSON") \
                from exc

    def resolved_raw(resolved, reference, label):
        try:
            validate_artifact_reference(reference)
            if artifact_reference_at(resolved, reference["artifact_id"]) != (
                    reference):
                raise rejected(label + " reference changed")
            raw = artifact_bytes_at(resolved, reference["artifact_id"])
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " is outside the exact closure") from exc
        if expected != reference:
            raise rejected(label + " differs from its exact bytes")
        return raw

    def load_document(resolved, reference, loader, label):
        raw = resolved_raw(resolved, reference, label)
        try:
            document = loader(raw)
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            raise rejected(label + " document is invalid") from exc
        if canonical_bytes(document) != raw:
            raise rejected(label + " is not canonical exact JSON")
        return document

    def loads_exact_document(raw):
        try:
            return loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("category logical document is not exact JSON") \
                from exc

    def one_level_row(rows, level, value_field, label):
        matches = [row for row in rows if row.get("level") == level]
        if len(matches) != 1:
            raise rejected(label + " did not resolve exactly once")
        return matches[0][value_field]

    def merge_assignments(*sources):
        by_id = {}
        for source in sources:
            for reference, raw in source:
                prior = by_id.get(reference["artifact_id"])
                value = (copy_exact(reference), raw)
                if prior is not None and prior != value:
                    raise rejected(
                        "category compiler generated unequal bytes at one address")
                by_id[reference["artifact_id"]] = value
        return tuple(by_id[key] for key in sorted(by_id))

    def find_cr1_root(resolved):
        references = [
            artifact_reference_at(resolved, artifact_id)
            for artifact_id in resolved.artifact_ids
            if artifact_reference_at(resolved, artifact_id)[
                "artifact_schema"] == CR1.CHAIN_SCHEMA]
        if len(references) != 1:
            raise rejected(
                "category compiler requires one exact legacy CR1 root")
        root, fusion_receipt, braided_receipt = validate_resolved_chain(
            resolved, references[0])
        return references[0], root, fusion_receipt, braided_receipt

    def compile_category_verified_member(independent_c7_manifest, resolved):
        """Compile one current scalar F/R C7 root into the common member."""
        require_callpoints()
        if type(resolved) is not resolved_type:
            raise rejected("category compiler requires an exact closure")
        registry = resolved.manifest["body"]["profile_registry"]
        if registry["artifact_id"] != current_registry_id:
            raise rejected(
                "category compiler requires the explicit current C7 registry")
        manifest = c7_validate_manifest(copy_exact(independent_c7_manifest))
        manifest_ref = c7_manifest_reference(manifest)
        resolved_raw(resolved, manifest_ref, "independent C7 manifest")
        if manifest_ref["artifact_id"] not in resolved.root_ids:
            raise rejected("independent C7 manifest is not a closure root")
        body = manifest["body"]
        if (
                body["route"] != "scalar_category" or
                body["replay_count"] != 2 or
                [row["level"] for row in body["replays"]] != ["F", "R"]):
            raise rejected("category compiler requires one scalar F/R C7 root")
        membership_manifest = load_document(
            resolved, body["category_membership_manifest"],
            membership_loads_manifest, "category membership manifest")
        if membership_manifest["body"]["route"] != "scalar_category":
            raise rejected("category membership manifest changed route")
        adapted = adapt_membership_chain(
            membership_manifest, manifest, resolved,
            expected_registry_id=current_registry_id)
        if (
                adapted["route"] != "scalar_category" or
                adapted["levels"] != ("F", "R") or
                any(adapted[field] is not False for field in (
                    "released_authority", "current_view_authority",
                    "writer_authority", "product_authority"))):
            raise rejected("existing category-v2 adaptation changed")

        replays = {}
        assurances = {}
        wrappers = {}
        for row in body["replays"]:
            level = row["level"]
            replay = load_document(
                resolved, row["replay"], c7_loads_replay,
                level + " independent C7 replay")
            if (
                    replay["body"]["route"] != "scalar_category" or
                    replay["body"]["level"] != level or
                    replay["body"]["independent_category_identity"] !=
                        row["category_identity"]):
                raise rejected(level + " independent C7 row changed")
            assurance = load_document(
                resolved, replay["body"]["c6_assurance"], loads_assurance,
                level + " C6 assurance")
            validate_resolved_assurance(assurance, resolved)
            wrapper = load_document(
                resolved, assurance["body"]["c6_wrapper"], loads_wrapper,
                level + " C6 wrapper")
            if (
                    assurance["body"]["route"] != "scalar_category" or
                    assurance["body"]["level"] != level or
                    wrapper["body"]["route"] != "scalar_category" or
                    wrapper["body"]["level"] != level):
                raise rejected(level + " C6 source route changed")
            replays[level] = replay
            assurances[level] = assurance
            wrappers[level] = wrapper
        if assurances["R"]["body"]["fusion_assurance"] != (
                assurance_reference(assurances["F"])):
            raise rejected("R C6 assurance changed its exact F parent")

        normalized = compose_receipts(
            wrappers["F"], wrappers["R"], resolved)
        if any(normalized[field] is not False for field in (
                "scientific_authority", "identity_authority",
                "admission_authority", "writer_authority",
                "product_authority")):
            raise rejected("category C6 normalization acquired authority")

        f_physical = one_level_row(
            wrappers["F"]["body"]["primary_evidence"], "F",
            "source_presentation", "physical F presentation")
        r_physical = one_level_row(
            wrappers["R"]["body"]["primary_evidence"], "R",
            "source_presentation", "physical R presentation")
        logical_references = {
            level: one_level_row(
                wrappers["R"]["body"]["logical_coordinates"], level,
                "presentation", "logical " + level)
            for level in ("N", "F", "R")}
        logical_n = load_document(
            resolved, logical_references["N"], loads_exact_document,
            "logical N")
        logical_f = load_document(
            resolved, logical_references["F"], loads_exact_document,
            "logical F")
        logical_r = load_document(
            resolved, logical_references["R"], loads_exact_document,
            "logical R")

        cr1_ref, cr1_root, cr1_f_receipt, cr1_r_receipt = find_cr1_root(
            resolved)
        cr1_body = cr1_root["body"]
        if (
                cr1_body["fusion_proposal"] != f_physical or
                cr1_body["braided_proposal"] != r_physical or
                cr1_body["fusion_receipt"] !=
                    normalized["fusion_primary_receipt"] or
                cr1_body["braided_receipt"] !=
                    normalized["braided_primary_receipt"] or
                document_reference(cr1_f_receipt) !=
                    normalized["fusion_primary_receipt"] or
                document_reference(cr1_r_receipt) !=
                    normalized["braided_primary_receipt"]):
            raise rejected("category CR1/C6 physical receipt join changed")
        origins = sorted(
            copy_exact(cr1_body["fusion_origins"] +
                       cr1_body["braiding_origins"]),
            key=lambda reference: reference["artifact_id"])
        if (
                not origins or
                len({reference["artifact_id"] for reference in origins}) !=
                    len(origins)):
            raise rejected("category proposal origins are absent or repeated")
        for index, reference in enumerate(origins):
            resolved_raw(resolved, reference, "category origin " + str(index))

        f_sp2 = copy_exact(
            replays["F"]["body"]["independent_category_identity"])
        r_sp2 = copy_exact(
            replays["R"]["body"]["independent_category_identity"])
        validate_spine_identity(f_sp2, expected_level="F")
        validate_spine_identity(r_sp2, expected_level="R")
        based_ring = f_sp2["payload"]["based_ring_identity"]
        validate_based_ring_identity(based_ring)
        rank = based_ring["payload"]["rank"]

        member, common_assignments = build_common_member(
            source_lane="category_coordinates",
            source_member_key=(
                "causal-category/" + cr1_root["chain_id"]),
            simple_object_rank=rank,
            source_execution_root=manifest_ref,
            local_validity_assurance=assurance_reference(assurances["R"]),
            identity_assurance=c7_replay_reference(replays["R"]),
            origin_evidence=cr1_ref,
            origin_support=origins,
            physical_fusion_presentation=f_physical,
            physical_braided_presentation=r_physical,
            logical_n=logical_n, logical_f=logical_f, logical_r=logical_r,
            primary_fusion_validity_receipt=
                normalized["fusion_primary_receipt"],
            independent_fusion_validity_receipt=
                normalized["fusion_independent_receipt"],
            fusion_assurance_receipt=
                normalized["fusion_assurance_receipt"],
            primary_braided_validity_receipt=
                normalized["braided_primary_receipt"],
            independent_braided_validity_receipt=
                normalized["braided_independent_receipt"],
            braided_assurance_receipt=
                normalized["braided_assurance_receipt"],
            fusion_source_sp2_identity=f_sp2,
            braided_source_sp2_identity=r_sp2)
        validate_common_member(member)
        member_ref = common_member_reference(member)
        member_raw = canonical_bytes(member)
        generated = merge_assignments(
            normalized["generated_assignments"], common_assignments,
            ((member_ref, member_raw),))
        artifacts = {
            artifact_id: artifact_bytes_at(resolved, artifact_id)
            for artifact_id in resolved.artifact_ids}
        artifacts.update({
            reference["artifact_id"]: raw
            for reference, raw in generated})
        validate_common_with_artifacts(member, artifacts)
        return {
            "verified_category_member": member,
            "verified_category_member_reference": member_ref,
            "generated_assignments": generated,
            "source_c7_manifest": manifest_ref,
            "source_category_membership_manifest":
                membership_manifest_reference(membership_manifest),
            "source_cr1_root": cr1_ref,
            "source_c6_f_assurance": assurance_reference(assurances["F"]),
            "source_c6_r_assurance": assurance_reference(assurances["R"]),
            "category_algebra_recomputed": False,
            "standalone_durable_authority": False,
            "scientific_authority": False,
            "category_admission_authority": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }

    return compile_category_verified_member


compile_category_verified_member = _build_public_api()
del _build_public_api
