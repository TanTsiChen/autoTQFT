"""Normalize category-coordinate C6 wrappers into common assurance receipts.

The independent-C6 records deliberately embed their generic verification
receipts instead of registering them as separate closure roots.  The common
lane-neutral category boundary, however, consumes the primary, independent,
and composite receipt bytes explicitly.  This module performs only that
transport: it deep-validates one scalar F/R wrapper pair, exposes the embedded
independent receipts as content-bound artifacts, and composes the already
proved primary/independent paths without rerunning category algebra.

It does not build a lane-neutral member, execute C6/C7, establish admission or
identity, persist a result, or grant scientific authority.  A downstream
category compiler must still bind these receipts to its resolved C6/C7/CR1
source closure.
"""

import builtins
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6_records as C6_RECORDS


class CategoryC6CompositeRejected(ValueError):
    """The exact F/R wrapper pair could not be normalized safely."""


def _build_public_api():
    """Capture the complete normalizer route and its own exact source bytes."""
    resolved_type = CLOSURE.ResolvedArtifactClosure
    artifact_reference_at = resolved_type.artifact_reference
    artifact_bytes_at = resolved_type.artifact_bytes
    validate_resolved_wrapper = C6_RECORDS.validate_resolved_wrapper
    validate_wrapper = C6_RECORDS.validate_wrapper
    wrapper_reference = C6_RECORDS.wrapper_reference
    validate_receipt = CONTRACT.validate_verification_receipt
    loads_receipt = CONTRACT.loads_exact_document
    receipt_reference = CONTRACT.document_reference
    build_composite = CONTRACT.build_assurance_composite_receipt
    artifact_reference = CONTRACT.artifact_reference
    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    sha256 = hashlib.sha256
    open_file = builtins.open
    source_path = __file__
    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()
    source_reference = artifact_reference(
        "category-coordinate-c6-composite-source-sha256-" + source_digest,
        "python-source@v1", source_raw, media_type="text/plain")

    guarded_callpoints = (
        (C6_RECORDS, "validate_resolved_wrapper",
         validate_resolved_wrapper),
        (C6_RECORDS, "validate_wrapper", validate_wrapper),
        (C6_RECORDS, "wrapper_reference", wrapper_reference),
        (CONTRACT, "validate_verification_receipt", validate_receipt),
        (CONTRACT, "loads_exact_document", loads_receipt),
        (CONTRACT, "document_reference", receipt_reference),
        (CONTRACT, "build_assurance_composite_receipt", build_composite),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
        (CLOSURE.ResolvedArtifactClosure, "artifact_reference",
         artifact_reference_at),
        (CLOSURE.ResolvedArtifactClosure, "artifact_bytes",
         artifact_bytes_at),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded_callpoints):
            raise CategoryC6CompositeRejected(
                "category C6 composite callpoint closure changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise CategoryC6CompositeRejected(
                "category C6 composite source is unavailable") from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise CategoryC6CompositeRejected(
                "category C6 composite source changed after import")

    def copy_exact(value):
        return loads_exact_json(canonical_bytes(value).decode("utf-8"))

    def resolved_raw(resolved, reference, label):
        try:
            if artifact_reference_at(resolved, reference["artifact_id"]) != (
                    reference):
                raise CategoryC6CompositeRejected(
                    label + " reference differs from the resolved closure")
            raw = artifact_bytes_at(resolved, reference["artifact_id"])
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            if isinstance(exc, CategoryC6CompositeRejected):
                raise
            raise CategoryC6CompositeRejected(
                label + " is outside the resolved closure") from exc
        if expected != reference:
            raise CategoryC6CompositeRejected(
                label + " differs from its exact bytes")
        return raw

    def current_primary(wrapper, level):
        rows = [
            row for row in wrapper["body"]["primary_evidence"]
            if row.get("level") == level]
        if len(rows) != 1:
            raise CategoryC6CompositeRejected(
                level + " wrapper lacks one exact primary evidence row")
        return rows[0]

    def receipt_pair(wrapper, resolved, level):
        validate_wrapper(wrapper)
        validate_resolved_wrapper(wrapper, resolved)
        primary_row = current_primary(wrapper, level)
        primary_raw = resolved_raw(
            resolved, primary_row["receipt"],
            level + " primary verification receipt")
        try:
            primary = loads_receipt(primary_raw)
            validate_receipt(primary)
        except (TypeError, ValueError) as exc:
            raise CategoryC6CompositeRejected(
                level + " primary verification receipt is invalid") from exc
        independent = copy_exact(wrapper["body"]["embedded_receipt"])
        validate_receipt(independent)
        independent_ref = receipt_reference(independent)
        if independent_ref != wrapper["body"]["embedded_receipt_reference"]:
            raise CategoryC6CompositeRejected(
                level + " embedded independent receipt reference changed")
        pbody = primary["body"]
        ibody = independent["body"]
        if (
                pbody["subject"] != ibody["subject"] or
                pbody["proposition_profile"] !=
                    ibody["proposition_profile"] or
                pbody["outcome"] != "PROVED" or
                ibody["outcome"] != "PROVED" or
                ibody["verifier_role"] != "independent_exact_replay" or
                ibody["parent_receipt_ids"] != [primary["receipt_id"]] or
                ibody["parent_implementation_ids"] != [
                    pbody["implementation"]["artifact_id"]] or
                pbody["implementation"] == ibody["implementation"]):
            raise CategoryC6CompositeRejected(
                level + " primary/independent receipt join changed")
        return {
            "primary": primary,
            "primary_reference": copy_exact(primary_row["receipt"]),
            "independent": independent,
            "independent_reference": independent_ref,
        }

    def canonical_references(values):
        by_id = {}
        for reference in values:
            prior = by_id.get(reference["artifact_id"])
            if prior is not None and prior != reference:
                raise CategoryC6CompositeRejected(
                    "category C6 component address has unequal references")
            by_id[reference["artifact_id"]] = copy_exact(reference)
        return [by_id[key] for key in sorted(by_id)]

    def composite(wrapper, pair, *, fusion_composite=None):
        level = wrapper["body"]["level"]
        wrapper_ref = wrapper_reference(wrapper)
        evidence = [
            wrapper_ref, pair["primary_reference"],
            pair["independent_reference"], source_reference]
        if fusion_composite is not None:
            evidence.append(receipt_reference(fusion_composite))
        evidence = canonical_references(evidence)
        components = canonical_references([
            source_reference,
            *wrapper["body"]["component_closure"],
            wrapper["body"]["implementation"],
            pair["primary"]["body"]["implementation"],
            pair["independent"]["body"]["implementation"],
        ])
        plan = [
            {
                "predicate_id": "exact_evidence_binding",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition":
                    "category-coordinate-c6-exact-evidence-binding@v1",
            },
            {
                "predicate_id": "two_path_local_validity_join",
                "cost_class": "C6_independent_replay",
                "depends_on": ["exact_evidence_binding"],
                "proposition": pair["primary"]["body"][
                    "proposition_profile"],
            },
        ]
        trace = [
            {
                "predicate_id": "exact_evidence_binding",
                "outcome": "PROVED",
                "evidence_artifacts": evidence,
            },
            {
                "predicate_id": "two_path_local_validity_join",
                "outcome": "PROVED",
                "evidence_artifacts": evidence,
            },
        ]
        return build_composite(
            subject=pair["primary"]["body"]["subject"],
            proposition_profile=pair["primary"]["body"][
                "proposition_profile"],
            verification_route_profile=(
                "category-coordinate-primary-independent-c6-" +
                ("fusion" if level == "F" else "braided") +
                "-assurance@v1"),
            runtime_contract=wrapper["body"]["closure_runtime_contract"],
            implementation=source_reference,
            component_closure=components,
            parent_receipt_ids=sorted([
                pair["primary"]["receipt_id"],
                pair["independent"]["receipt_id"],
            ]),
            parent_implementation_ids=sorted([
                pair["primary"]["body"]["implementation"]["artifact_id"],
                pair["independent"]["body"]["implementation"][
                    "artifact_id"],
            ]),
            predicate_plan=plan, execution_trace=trace,
            outcome="PROVED")

    def assignments(documents):
        rows = [(source_reference, source_raw)]
        for document in documents:
            reference = receipt_reference(document)
            rows.append((reference, canonical_bytes(document)))
        by_id = {}
        for reference, raw in rows:
            prior = by_id.get(reference["artifact_id"])
            value = (copy_exact(reference), raw)
            if prior is not None and prior != value:
                raise CategoryC6CompositeRejected(
                    "category C6 generated address has unequal bytes")
            by_id[reference["artifact_id"]] = value
        return tuple(by_id[key] for key in sorted(by_id))

    def compose_category_c6_assurance_receipts(
            fusion_wrapper, braided_wrapper, resolved):
        """Return explicit independent/composite F/R receipts and bytes."""
        require_callpoints()
        if type(resolved) is not resolved_type:
            raise CategoryC6CompositeRejected(
                "category C6 normalization requires an exact resolved closure")
        validate_wrapper(fusion_wrapper)
        validate_wrapper(braided_wrapper)
        fbody = fusion_wrapper["body"]
        rbody = braided_wrapper["body"]
        if (
                fbody["route"] != "scalar_category" or
                rbody["route"] != "scalar_category" or
                fbody["level"] != "F" or rbody["level"] != "R" or
                rbody["fusion_independent_receipt"] !=
                    wrapper_reference(fusion_wrapper)):
            raise CategoryC6CompositeRejected(
                "category C6 wrappers are not one scalar F-to-R chain")
        fusion_pair = receipt_pair(fusion_wrapper, resolved, "F")
        braided_pair = receipt_pair(braided_wrapper, resolved, "R")
        if braided_pair["primary"]["body"]["parent_receipt_ids"] != [
                fusion_pair["primary"]["receipt_id"]]:
            raise CategoryC6CompositeRejected(
                "category C6 primary R receipt changed its F parent")
        fusion_composite = composite(fusion_wrapper, fusion_pair)
        braided_composite = composite(
            braided_wrapper, braided_pair,
            fusion_composite=fusion_composite)
        documents = (
            fusion_pair["independent"], braided_pair["independent"],
            fusion_composite, braided_composite)
        return {
            "fusion_primary_receipt": fusion_pair["primary_reference"],
            "fusion_independent_receipt":
                fusion_pair["independent_reference"],
            "fusion_assurance_receipt": receipt_reference(fusion_composite),
            "braided_primary_receipt": braided_pair["primary_reference"],
            "braided_independent_receipt":
                braided_pair["independent_reference"],
            "braided_assurance_receipt": receipt_reference(
                braided_composite),
            "generated_assignments": assignments(documents),
            "scientific_authority": False,
            "identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }

    return compose_category_c6_assurance_receipts


compose_category_c6_assurance_receipts = _build_public_api()
del _build_public_api
