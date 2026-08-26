"""Fresh exact verifier qualification of the six-member release basis.

The source basis already fixes six admitted braided members, twelve F/R
assurances, five braided identity classes, and eleven pair proofs.  This
successor does one additional thing: in one fresh persistent verifier worker
it checks the five distinct production F presentations and then their six R
children in five parent-bound batches.  It retains the ordinary item-scoped
receipts and exact worker evidence, but grants no release, current-view,
writer, or product authority.

The persistent worker is only an execution optimization.  Every receipt is
still subject-bound, every R receipt consumes its own fresh positive F parent,
and the complete closure can be reopened without rerunning Julia.
"""

from __future__ import annotations

import builtins
import hashlib
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import exact_runtime_attestation as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_causal_factorized_siblings_a1_release_basis as CAUSAL
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis_profile_registry \
    as BASIS_REGISTRY
import solver_verifier_lane_neutral_release_basis as SHARED_BASIS
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_object_executor as OBJECT


SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-release-qualification@"
    "v1-candidate")
BODY_SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-release-qualification-"
    "body@v1")
QUALIFICATION_PREFIX = (
    "lane-neutral-factorized-siblings-a1-release-qualification-sha256-")
QUALIFICATION_TAG = (
    "autotqft-lane-neutral-factorized-siblings-a1-release-qualification@v1")
AUTHORITY = "fresh_exact_six_member_f_r_verifier_replay_no_release"
PROFILE_COUNT = 162
PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "12e6492aa2d7d7cfa30f99873480d847b40295e2ed575657e2619deda4ca7696")
SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "scientific_lane_neutral_factorized_siblings_a1_release_qualification_"
    "v1_candidate.schema.json")

_TRUE_FIELDS = (
    "source_basis_deep_reopened",
    "all_production_specs_fresh_verified",
    "all_fresh_receipts_proved",
    "all_fresh_r_receipts_bind_fresh_f_parent",
    "retained_and_fresh_subjects_exactly_equal",
    "basis_assurance_and_pair_support_retained",
    "one_persistent_verifier_worker_used",
    "category_algebra_recomputed_only_by_fresh_verifier",
)
_FALSE_FIELDS = (
    "solver_invoked",
    "independent_replay_claimed",
    "standalone_durable_authority",
    "scientific_authority",
    "category_admission_authority",
    "release_qualification_authority",
    "release_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "current_scope_authority",
    "domain_coverage_authority",
    "census_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
)


class FactorizedSiblingsA1ReleaseQualificationRejected(ValueError):
    """The fresh six-member verifier replay failed closed."""


class FactorizedSiblingsA1ReleaseQualificationUnavailable(RuntimeError):
    """The exact persistent verifier runtime was unavailable."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _qualification_id(body):
    return QUALIFICATION_PREFIX + _sha256(CI.canonical_bytes([
        QUALIFICATION_TAG, body]))


def _load_schema_validator():
    try:
        with builtins.open(SCHEMA_PATH, "rb") as handle:
            raw = handle.read()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "release-qualification schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


_SCHEMA_VALIDATOR = _load_schema_validator()


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _SCHEMA_VALIDATOR.validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "release-qualification schema rejected the document") from exc


def _reference_matches(reference, raw, label):
    if type(raw) is not bytes:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            label + " is not exact bytes")
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            label + " reference is invalid") from exc
    if expected != reference:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            label + " differs from its exact bytes")


def _load_document(artifacts, reference, loader, label):
    try:
        raw = artifacts[reference["artifact_id"]]
        _reference_matches(reference, raw, label)
        document = loader(raw)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        if isinstance(exc, FactorizedSiblingsA1ReleaseQualificationRejected):
            raise
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            label + " is absent or invalid") from exc
    return document, raw


def _loads_json(raw):
    if type(raw) is not bytes:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "exact JSON input is not bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "artifact bytes are not canonical")
    return document


def validate_release_qualification(document):
    _schema_validate(document)
    exact = _copy_exact(document)
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            exact["qualification_id"] != _qualification_id(body) or
            body["schema"] != BODY_SCHEMA or
            body["activation"] != "qualification-candidate" or
            body["authority"] != AUTHORITY or
            body["member_count"] != 6 or
            body["support_count"] != 12 or
            body["pair_proof_count"] != 11 or
            body["worker_process_count"] != 1 or
            body["runtime_observation_count"] != 2 or
            body["batch_count"] != 6 or
            body["fusion_batch_count"] != 1 or
            body["braided_batch_count"] != 5 or
            body["distinct_fusion_presentation_count"] != 5 or
            body["distinct_braided_presentation_count"] != 6 or
            body["fresh_verification_count"] != 11 or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "release qualification crossed its finite candidate boundary")
    supports = body["supports"]
    if supports != sorted(
            supports, key=lambda row: (
                row["source_member"]["artifact_id"],
                row["category_level"])):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "release-qualification supports are not canonically ordered")
    coordinates = [(
        row["source_member"]["artifact_id"], row["category_level"])
        for row in supports]
    if len(coordinates) != len(set(coordinates)):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "release qualification repeats a member level")
    for field in (
            "pair_dispositions", "braided_batches"):
        values = body[field]
        if values != sorted(values, key=lambda ref: ref["artifact_id"]):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                field + " is not canonically ordered")
    return exact


def release_qualification_reference(document):
    exact = validate_release_qualification(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["qualification_id"], SCHEMA, raw)


def loads_release_qualification(raw):
    document = _loads_json(raw)
    return validate_release_qualification(document)


def _receipt_batch_reference(receipt, kernel_schema):
    evidence = []
    kernels = []
    for trace in receipt["body"]["execution_trace"]:
        for reference in trace["evidence_artifacts"]:
            if reference["artifact_schema"] == CAMPAIGN.CAMPAIGN_BATCH_SCHEMA:
                evidence.append(reference)
            if reference["artifact_schema"] == kernel_schema:
                kernels.append(reference)
    batch_by_id = {row["artifact_id"]: row for row in evidence}
    kernel_by_id = {row["artifact_id"]: row for row in kernels}
    if len(batch_by_id) != 1 or len(kernel_by_id) != 1:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh receipt changed its exact batch/kernel evidence")
    return next(iter(batch_by_id.values())), next(iter(kernel_by_id.values()))


def _validate_runtime(artifacts, reference, label, expected_context):
    document, raw = _load_document(artifacts, reference, _loads_json, label)
    try:
        RUNTIME.validate_recorded(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            label + " failed recorded-runtime validation") from exc
    if document["observation_context"] != expected_context:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            label + " changed its verifier observation context")
    return document, raw


def _validate_current_implementation(artifacts, reference):
    document, raw = _load_document(
        artifacts, reference, _loads_json,
        "fresh verifier implementation")
    try:
        expected, expected_raw, expected_reference, closure, sources = (
            CAMPAIGN._implementation_snapshot())
    except Exception as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh verifier implementation cannot be reconstructed") from exc
    if (
            document != expected or raw != expected_raw or
            reference != expected_reference or
            document["body"]["components"] != [
                {"logical_name": name, "artifact": next(
                    row["artifact"] for row in document["body"]["components"]
                    if row["logical_name"] == name)}
                for name in sorted(sources)] or
            closure != sorted(
                [row["artifact"] for row in document["body"]["components"]],
                key=lambda row: row["artifact_id"])):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh verifier implementation differs from current exact bytes")
    for row in document["body"]["components"]:
        source_raw = artifacts.get(row["artifact"]["artifact_id"])
        if source_raw != sources[row["logical_name"]]:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh verifier component bytes changed")
        _reference_matches(
            row["artifact"], source_raw, "fresh verifier component")
    return document


def _validate_fresh_receipt(
        artifacts, reference, *, subject, runtime, implementation,
        level, parent_receipt_id=None):
    receipt, raw = _load_document(
        artifacts, reference, CONTRACT.loads_exact_document,
        "fresh " + level + " receipt")
    if CONTRACT.document_reference(receipt) != reference:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh receipt reference changed")
    body = receipt["body"]
    expected = {
        "F": (
            "primary_exact", "fusion-category-validity@v1",
            ["C0_contract_bytes", "C4_global_coherence"],
            OBJECT.KERNEL_SCHEMA),
        "R": (
            "dependent_exact", "braided-fusion-category-validity@v1",
            ["C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"],
            CHILD.KERNEL_SCHEMA),
    }[level]
    parent_ids = [] if level == "F" else [parent_receipt_id]
    if (
            body["subject"] != subject or
            body["runtime_contract"] != runtime or
            body["implementation"] != implementation or
            body["verifier_role"] != expected[0] or
            body["verification_scope"] != "one_closed_presentation" or
            body["proposition_profile"] != expected[1] or
            [row["cost_class"] for row in body["predicate_plan"]] !=
                expected[2] or
            body["parent_receipt_ids"] != parent_ids or
            body["outcome"] != "PROVED" or
            body["solver_invoked"] is not False or
            body["fresh_process"] is not False):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh receipt changed its exact positive proposition")
    batch_reference, kernel_reference = _receipt_batch_reference(
        receipt, expected[3])
    kernel, kernel_raw = _load_document(
        artifacts, kernel_reference, _loads_json,
        "fresh " + level + " kernel")
    if level == "F":
        OBJECT.validate_closed_object_kernel(kernel, "fusion_category")
    else:
        CHILD.validate_braided_child_kernel(kernel)
    if kernel["outcome"] != "PROVED":
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh receipt retained a nonpositive kernel")
    _reference_matches(
        kernel_reference, kernel_raw, "fresh " + level + " kernel")
    return receipt, raw, batch_reference, kernel


def validate_release_qualification_with_artifacts(document, artifacts):
    exact = validate_release_qualification(document)
    if type(artifacts) is not dict or any(
            type(key) is not str or type(raw) is not bytes
            for key, raw in artifacts.items()):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification artifacts are not an exact byte map")
    body = exact["body"]
    basis, _basis_raw = _load_document(
        artifacts, body["source_basis"],
        BASIS.loads_factorized_siblings_a1_release_basis_root,
        "source release basis")
    BASIS.validate_factorized_siblings_a1_release_basis_root_with_artifacts(
        basis, artifacts)
    basis_body = basis["body"]
    if (
            BASIS.factorized_siblings_a1_release_basis_root_reference(basis)
                != body["source_basis"] or
            body["pair_dispositions"] != basis_body["pair_dispositions"]):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed its source basis or pair proofs")

    members = {}
    for reference in basis_body["source_members"]:
        member, _raw = _load_document(
            artifacts, reference, lambda raw: COMMON.validate_member(
                _loads_json(raw)), "qualified source member")
        COMMON.validate_member_with_artifacts(member, artifacts)
        members[reference["artifact_id"]] = member
    basis_supports = {
        (row["source_member"]["artifact_id"], row["category_level"]): row
        for row in basis_body["supports"]}
    if len(members) != 6 or len(basis_supports) != 12:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "source basis finite accounting changed")

    _validate_current_implementation(
        artifacts, body["verifier_implementation"])
    _validate_runtime(
        artifacts, body["fusion_runtime_contract"], "fusion runtime",
        CAMPAIGN.LOCAL.PRIMARY_CONTEXT)
    _validate_runtime(
        artifacts, body["braided_runtime_contract"], "braided runtime",
        CAMPAIGN.LOCAL.CHILD_CONTEXT)

    f_rows = [row for row in body["supports"]
              if row["category_level"] == "F"]
    r_rows = [row for row in body["supports"]
              if row["category_level"] == "R"]
    if len(f_rows) != 6 or len(r_rows) != 6:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed its six F/six R scope")
    fresh_f = {}
    fresh_r = {}
    fusion_batch_reference = None
    fusion_items = {}
    fusion_kernels = {}
    for row in body["supports"]:
        coordinate = (
            row["source_member"]["artifact_id"], row["category_level"])
        source = basis_supports.get(coordinate)
        member = members.get(coordinate[0])
        if source is None or member is None:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "qualification support is outside its source basis")
        level = row["category_level"]
        member_body = member["body"]
        expected_spec = member_body[
            "fusion_production_spec_v3" if level == "F" else
            "braided_production_spec_v3"]
        expected_retained = member_body[
            "primary_fusion_validity_receipt" if level == "F" else
            "primary_braided_validity_receipt"]
        if (
                row["source_member"] != source["source_member"] or
                row["basis_assurance"] != source["assurance"] or
                row["production_spec"] != expected_spec or
                row["retained_primary_receipt"] != expected_retained):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "qualification changed a retained member support")
        spec, spec_raw = _load_document(
            artifacts, expected_spec, _loads_json,
            "qualified production spec")
        try:
            DBS.validate_spec_v3(spec)
        except Exception as exc:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "qualified production spec is not spec@v3") from exc
        if level == "F":
            receipt, receipt_raw, batch_reference, kernel = (
                _validate_fresh_receipt(
                    artifacts, row["fresh_receipt"], subject=expected_spec,
                    runtime=body["fusion_runtime_contract"],
                    implementation=body["verifier_implementation"],
                    level="F"))
            fresh_f[coordinate[0]] = (receipt, receipt_raw)
            prior_item = fusion_items.get(expected_spec["artifact_id"])
            value = (expected_spec, spec_raw)
            if prior_item is not None and prior_item != value:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "equal fresh F subject has unequal bytes")
            fusion_items[expected_spec["artifact_id"]] = value
            prior_kernel = fusion_kernels.get(expected_spec["artifact_id"])
            if prior_kernel is not None and prior_kernel != kernel:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "equal fresh F subject has unequal kernels")
            fusion_kernels[expected_spec["artifact_id"]] = kernel
            if fusion_batch_reference is None:
                fusion_batch_reference = batch_reference
            elif fusion_batch_reference != batch_reference:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh F receipts do not share one exact batch")
        else:
            fresh_r[coordinate[0]] = (row, expected_spec, spec_raw)

    if fusion_batch_reference != body["fusion_batch"]:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed the fresh F batch")
    if len(fusion_items) != 5:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed its five distinct F presentations")
    fusion_batch, _raw = _load_document(
        artifacts, body["fusion_batch"], _loads_json,
        "fresh fusion batch")
    try:
        ordered_fusion_items = tuple(
            fusion_items[artifact_id]
            for artifact_id in fusion_batch["item_ids"])
        validated_fusion_batch = CAMPAIGN._validate_campaign_batch(
            fusion_batch, "primary", ordered_fusion_items,
            "fusion_category")
    except Exception as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh fusion batch failed exact replay") from exc
    if [row["kernel"] for row in validated_fusion_batch["results"]] != [
            fusion_kernels[artifact_id]
            for artifact_id in fusion_batch["item_ids"]]:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh fusion receipt kernels differ from their batch")

    braided_batches = {}
    for member_id in sorted(fresh_r):
        row, expected_spec, spec_raw = fresh_r[member_id]
        parent = fresh_f.get(member_id)
        if parent is None:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh R receipt lacks its fresh F parent")
        receipt, _receipt_raw, batch_reference, kernel = (
            _validate_fresh_receipt(
                artifacts, row["fresh_receipt"], subject=expected_spec,
                runtime=body["braided_runtime_contract"],
                implementation=body["verifier_implementation"], level="R",
                parent_receipt_id=parent[0]["receipt_id"]))
        parent_spec_reference = next(
            frow["production_spec"] for frow in f_rows
            if frow["source_member"]["artifact_id"] == member_id)
        parent_raw = artifacts[parent_spec_reference["artifact_id"]]
        group = braided_batches.setdefault(batch_reference["artifact_id"], {
            "reference": batch_reference,
            "parent_spec": parent_spec_reference,
            "parent_raw": parent_raw,
            "parent_receipt": parent[0],
            "parent_receipt_raw": parent[1],
            "items": {},
            "kernels": {},
        })
        if (
                group["reference"] != batch_reference or
                group["parent_spec"] != parent_spec_reference or
                group["parent_receipt"] != parent[0]):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh braided batch crossed two F parents")
        item_value = (expected_spec, spec_raw)
        prior_item = group["items"].get(expected_spec["artifact_id"])
        prior_kernel = group["kernels"].get(expected_spec["artifact_id"])
        if (
                (prior_item is not None and prior_item != item_value) or
                (prior_kernel is not None and prior_kernel != kernel)):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "equal fresh R subject has unequal batch evidence")
        group["items"][expected_spec["artifact_id"]] = item_value
        group["kernels"][expected_spec["artifact_id"]] = kernel
    for group in braided_batches.values():
        batch, _batch_raw = _load_document(
            artifacts, group["reference"], _loads_json,
            "fresh braided batch")
        try:
            items = tuple(
                group["items"][artifact_id]
                for artifact_id in batch["item_ids"])
            validated = CAMPAIGN._validate_campaign_batch(
                batch, "braided_child", items,
                "fusion_category", parent_raw=group["parent_raw"],
                parent_receipt_raw=group["parent_receipt_raw"])
        except Exception as exc:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh braided batch failed exact replay") from exc
        if [row["kernel"] for row in validated["results"]] != [
                group["kernels"][artifact_id]
                for artifact_id in batch["item_ids"]]:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh R receipt kernels differ from their batch")
    braided_batch_references = sorted(
        (group["reference"] for group in braided_batches.values()),
        key=lambda ref: ref["artifact_id"])
    if len(braided_batches) != 5:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed its five fresh braided batches")
    if braided_batch_references != body["braided_batches"]:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed the five fresh braided batches")
    fresh_receipt_ids = {
        row["fresh_receipt"]["artifact_id"] for row in body["supports"]}
    if len(fresh_receipt_ids) != 11:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification changed its eleven distinct fresh receipts")
    return exact


def release_qualification_occurrences(document):
    body = validate_release_qualification(document)["body"]
    rows = [
        CLOSURE.DependencyOccurrence(
            "source_basis", "source-basis", body["source_basis"]),
        CLOSURE.DependencyOccurrence(
            "runtime_contract", "runtime-fusion",
            body["fusion_runtime_contract"]),
        CLOSURE.DependencyOccurrence(
            "runtime_contract", "runtime-braided",
            body["braided_runtime_contract"]),
        CLOSURE.DependencyOccurrence(
            "verifier_implementation", "verifier-implementation",
            body["verifier_implementation"]),
        CLOSURE.DependencyOccurrence(
            "verifier_batch", "batch-fusion", body["fusion_batch"]),
    ]
    for index, row in enumerate(body["supports"], 1):
        for role, field in (
                ("source_member", "source_member"),
                ("production_spec", "production_spec"),
                ("basis_assurance", "basis_assurance"),
                ("retained_receipt", "retained_primary_receipt"),
                ("fresh_receipt", "fresh_receipt")):
            rows.append(CLOSURE.DependencyOccurrence(
                role, "support-%08d-%s" % (
                    index, role.replace("_", "-")), row[field]))
    rows.extend(CLOSURE.DependencyOccurrence(
        "pair_disposition", "pair-%08d" % index, reference)
        for index, reference in enumerate(body["pair_dispositions"], 1))
    rows.extend(CLOSURE.DependencyOccurrence(
        "verifier_batch", "batch-braided-%08d" % index, reference)
        for index, reference in enumerate(body["braided_batches"], 1))
    return tuple(rows)


def release_qualification_profile():
    return CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "lane-neutral-factorized-siblings-a1-release-qualification-"
            "content-address@v1"),
        dependency_extraction_profile=(
            "lane-neutral-factorized-siblings-a1-release-qualification-"
            "occurrences@v1"),
        dependency_rules=(
            ("basis_assurance", (SHARED_BASIS.ASSURANCE_SCHEMA,)),
            ("fresh_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ("pair_disposition", (RELEASE.PAIR_SCHEMA,)),
            ("production_spec", (
                "complete-exact-nf-presentation@v1",
                "complete-exact-nfr-presentation@v1", "spec@v3")),
            ("retained_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ("runtime_contract", (RUNTIME.SCHEMA,)),
            ("source_basis", (BASIS.ROOT_SCHEMA,)),
            ("source_member", (COMMON.SCHEMA,)),
            ("verifier_batch", (CAMPAIGN.CAMPAIGN_BATCH_SCHEMA,)),
            ("verifier_implementation", (CAMPAIGN.IMPLEMENTATION_SCHEMA,)),
        ),
        validator=loads_release_qualification,
        dependency_extractor=release_qualification_occurrences)


def _fresh_receipt_occurrences(document):
    body = document["body"]
    rows = [
        CLOSURE.DependencyOccurrence(
            "verified_subject", "subject", body["subject"]),
        CLOSURE.DependencyOccurrence(
            "runtime_contract", "runtime", body["runtime_contract"]),
        CLOSURE.DependencyOccurrence(
            "verifier_implementation", "implementation",
            body["implementation"]),
    ]
    rows.extend(CLOSURE.DependencyOccurrence(
        "validator_component", "component-%08d" % index, reference)
        for index, reference in enumerate(body["component_closure"], 1))
    rows.extend(CLOSURE.DependencyOccurrence(
        "predicate_evidence", "trace-%08d-evidence-%08d" % (
            trace_index, evidence_index), reference)
        for trace_index, trace in enumerate(body["execution_trace"], 1)
        for evidence_index, reference in enumerate(
            trace["evidence_artifacts"], 1))
    return tuple(rows)


def _validate_campaign_implementation_artifact(raw):
    document = _loads_json(raw)
    expected = CAMPAIGN._implementation_snapshot()[0]
    if document != expected:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "persistent verifier implementation artifact changed")
    return document


def _validate_campaign_batch_artifact(raw):
    document = _loads_json(raw)
    if (
            document.get("schema") != CAMPAIGN.CAMPAIGN_BATCH_SCHEMA or
            document.get("scope") != CAMPAIGN.CAMPAIGN_BATCH_SCOPE):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "persistent verifier batch artifact changed")
    return document


def _no_occurrences(_document):
    return ()


def _implementation_occurrences(document):
    return tuple(CLOSURE.DependencyOccurrence(
        "validator_component", "%08d" % index, row["artifact"])
        for index, row in enumerate(document["body"]["components"], 1))


def compile_release_qualification_profile_registry_candidate():
    base = (
        BASIS_REGISTRY.
        compile_factorized_siblings_a1_release_basis_profile_registry_candidate())
    profiles = dict(base._profiles)
    receipt = profiles[CONTRACT.RECEIPT_SCHEMA]
    rules = dict(receipt.dependency_rules)
    rules["predicate_evidence"] = tuple(sorted(set(
        rules["predicate_evidence"]) | {
            CAMPAIGN.CAMPAIGN_BATCH_SCHEMA, "spec@v3"}))
    rules["verifier_implementation"] = tuple(sorted(set(
        rules["verifier_implementation"]) | {CAMPAIGN.IMPLEMENTATION_SCHEMA}))
    rules["verified_subject"] = tuple(sorted(set(
        rules["verified_subject"]) | {"spec@v3"}))
    base_receipt_extractor = receipt.dependency_extractor

    def receipt_extractor(document):
        body = document["body"]
        evidence_schemas = {
            reference["artifact_schema"]
            for trace in body["execution_trace"]
            for reference in trace["evidence_artifacts"]}
        has_batch = CAMPAIGN.CAMPAIGN_BATCH_SCHEMA in evidence_schemas
        has_implementation = (
            body["implementation"]["artifact_schema"] ==
            CAMPAIGN.IMPLEMENTATION_SCHEMA)
        if has_batch or has_implementation:
            if (
                    not has_batch or not has_implementation or
                    body["verifier_role"] not in {
                        "primary_exact", "dependent_exact"}):
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh receipt markers are incomplete")
            return _fresh_receipt_occurrences(document)
        return base_receipt_extractor(document)

    profiles[CONTRACT.RECEIPT_SCHEMA] = CLOSURE.ArtifactProfile(
        artifact_schema=receipt.artifact_schema,
        media_type=receipt.media_type,
        byte_validation_profile=receipt.byte_validation_profile,
        identity_validation_profile=(
            "factorized-siblings-a1-fresh-qualified-receipt-content-address@"
            "v1"),
        dependency_extraction_profile=(
            "factorized-siblings-a1-fresh-or-historical-receipt-"
            "occurrences@v1"),
        dependency_rules=tuple((role, rules[role]) for role in sorted(rules)),
        validator=receipt.validator,
        dependency_extractor=receipt_extractor)
    profiles[CAMPAIGN.IMPLEMENTATION_SCHEMA] = CLOSURE.ArtifactProfile(
        artifact_schema=CAMPAIGN.IMPLEMENTATION_SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "fresh-persistent-verifier-implementation-content-address@v1"),
        dependency_extraction_profile=(
            "fresh-persistent-verifier-component-occurrences@v1"),
        dependency_rules=(("validator_component", (
            "implementation-source@v1", "json-document-source@v1",
            "json-schema-source@v1", "julia-source@v1",
            "python-source@v1")),),
        validator=_validate_campaign_implementation_artifact,
        dependency_extractor=_implementation_occurrences)
    profiles[CAMPAIGN.CAMPAIGN_BATCH_SCHEMA] = CLOSURE.ArtifactProfile(
        artifact_schema=CAMPAIGN.CAMPAIGN_BATCH_SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "fresh-persistent-verifier-batch-content-address@v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_validate_campaign_batch_artifact,
        dependency_extractor=_no_occurrences)
    profiles[SCHEMA] = release_qualification_profile()
    registry = CLOSURE.compile_candidate_profile_registry(
        tuple(profiles[key] for key in sorted(profiles)))
    if (
            len(registry._profiles) != PROFILE_COUNT or
            registry.document["registry_id"] != PROFILE_REGISTRY_ID):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "release-qualification profile registry changed")
    return registry


def _reference_map(value):
    references = {}

    def visit(item):
        if (
                type(item) is dict and
                set(item) == {
                    "schema", "artifact_id", "artifact_schema",
                    "media_type", "byte_count", "sha256"} and
                item.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA):
            CONTRACT._validate_artifact_reference(item)
            prior = references.get(item["artifact_id"])
            if prior is not None and prior != item:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "execution contains unequal compact references")
            references[item["artifact_id"]] = _copy_exact(item)
            return
        if type(item) is dict:
            for key in sorted(item):
                visit(item[key])
        elif type(item) is list:
            for child in item:
                visit(child)

    visit(value)
    return references


def _execution_assignments(execution):
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    references = _reference_map(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    references[receipt_reference["artifact_id"]] = receipt_reference
    for parent_id in receipt["body"]["parent_receipt_ids"]:
        try:
            parent_raw = execution.artifact_bytes(parent_id)
            parent = CONTRACT.loads_exact_document(parent_raw)
            parent_reference = CONTRACT.document_reference(parent)
        except (KeyError, TypeError, ValueError) as exc:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh execution parent receipt is unavailable") from exc
        if parent_reference["artifact_id"] != parent_id:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh execution parent receipt identity changed")
        references[parent_id] = parent_reference
    pending = list(sorted(references))
    visited = set()
    while pending:
        artifact_id = pending.pop()
        if artifact_id in visited:
            continue
        visited.add(artifact_id)
        raw = execution.artifact_bytes(artifact_id)
        _reference_matches(
            references[artifact_id], raw, "fresh execution artifact")
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
            if CI.canonical_bytes(document) != raw:
                continue
        except (UnicodeError, TypeError, ValueError):
            continue
        for nested_id, nested in _reference_map(document).items():
            prior = references.get(nested_id)
            if prior is not None and prior != nested:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "execution transitive reference changed")
            if prior is None:
                references[nested_id] = nested
                pending.append(nested_id)
    assignments = []
    if set(references) != set(execution.artifact_ids):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh execution artifact/reference closure changed")
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        reference = references[artifact_id]
        _reference_matches(reference, raw, "fresh execution artifact")
        assignments.append((reference, raw))
    return receipt, tuple(assignments)


def _merge(store, assignments, label):
    for reference, raw in assignments:
        _reference_matches(reference, raw, label)
        value = (_copy_exact(reference), raw)
        prior = store.get(reference["artifact_id"])
        if prior is not None and prior != value:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                label + " collided with unequal exact bytes")
        store[reference["artifact_id"]] = value


def _member_item_groups(members, artifacts):
    """Return the fixed six-member scope as five F and five F-parent groups."""
    fusion_items = {}
    braided_groups = {}
    member_count = 0
    for member in members:
        member_count += 1
        body = member["body"]
        fusion_reference = body["fusion_production_spec_v3"]
        braided_reference = body["braided_production_spec_v3"]
        try:
            fusion_raw = artifacts[fusion_reference["artifact_id"]]
            braided_raw = artifacts[braided_reference["artifact_id"]]
        except KeyError as exc:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "one member production presentation is absent") from exc
        _reference_matches(
            fusion_reference, fusion_raw, "member fusion presentation")
        _reference_matches(
            braided_reference, braided_raw, "member braided presentation")
        fusion_value = (fusion_reference, fusion_raw)
        prior_fusion = fusion_items.get(fusion_reference["artifact_id"])
        if prior_fusion is not None and prior_fusion != fusion_value:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "equal member F identities have unequal bytes")
        fusion_items[fusion_reference["artifact_id"]] = fusion_value
        group = braided_groups.setdefault(
            fusion_reference["artifact_id"], {
                "parent": fusion_value,
                "children": {},
            })
        if group["parent"] != fusion_value:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "one F parent identity changed within its member group")
        braided_value = (braided_reference, braided_raw)
        prior_braided = group["children"].get(
            braided_reference["artifact_id"])
        if prior_braided is not None and prior_braided != braided_value:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "equal member R identities have unequal bytes")
        group["children"][braided_reference["artifact_id"]] = braided_value
    if (
            member_count != 6 or len(fusion_items) != 5 or
            len(braided_groups) != 5 or
            sum(len(group["children"])
                for group in braided_groups.values()) != 6):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "six-member scope changed its five-F/six-R denominator")
    ordered_fusion = tuple(
        fusion_items[artifact_id] for artifact_id in sorted(fusion_items))
    ordered_groups = tuple((
        artifact_id,
        braided_groups[artifact_id]["parent"],
        tuple(
            braided_groups[artifact_id]["children"][child_id]
            for child_id in sorted(braided_groups[artifact_id]["children"])),
    ) for artifact_id in sorted(braided_groups))
    return ordered_fusion, ordered_groups


def _build_qualification(
        basis, artifacts, f_executions, r_executions, telemetry):
    basis_body = basis["body"]
    members = {}
    for reference in basis_body["source_members"]:
        member = COMMON.validate_member(_loads_json(
            artifacts[reference["artifact_id"]]))
        members[reference["artifact_id"]] = member
    f_by_subject = {}
    r_by_subject = {}
    for execution, target in (
            *((row, f_by_subject) for row in f_executions),
            *((row, r_by_subject) for row in r_executions)):
        receipt = execution.receipt
        if receipt["body"]["outcome"] != "PROVED":
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh verifier returned a nonpositive receipt")
        subject_id = receipt["body"]["subject"]["artifact_id"]
        if subject_id in target:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh verifier repeated one distinct subject")
        target[subject_id] = receipt
    if len(f_by_subject) != 5 or len(r_by_subject) != 6:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh verifier changed the five F/six R subject scope")

    supports = []
    fusion_batch = None
    braided_batches = {}
    implementation = None
    fusion_runtime = None
    braided_runtime = None
    for source in basis_body["supports"]:
        member = members[source["source_member"]["artifact_id"]]
        level = source["category_level"]
        member_body = member["body"]
        spec = member_body[
            "fusion_production_spec_v3" if level == "F" else
            "braided_production_spec_v3"]
        retained = member_body[
            "primary_fusion_validity_receipt" if level == "F" else
            "primary_braided_validity_receipt"]
        receipt = (f_by_subject if level == "F" else r_by_subject).get(
            spec["artifact_id"])
        if receipt is None:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh receipt does not cover one production spec")
        body = receipt["body"]
        if level == "R":
            parent_spec = member_body["fusion_production_spec_v3"]
            parent_receipt = f_by_subject.get(parent_spec["artifact_id"])
            if (
                    parent_receipt is None or
                    body["parent_receipt_ids"] != [
                        parent_receipt["receipt_id"]]):
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh R receipt changed its member's fresh F parent")
        if implementation is None:
            implementation = body["implementation"]
        elif implementation != body["implementation"]:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh receipts used more than one implementation")
        batch, _kernel = _receipt_batch_reference(
            receipt, OBJECT.KERNEL_SCHEMA if level == "F" else
            CHILD.KERNEL_SCHEMA)
        if level == "F":
            fusion_runtime = fusion_runtime or body["runtime_contract"]
            if fusion_runtime != body["runtime_contract"]:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh F receipts used more than one runtime")
            fusion_batch = fusion_batch or batch
            if fusion_batch != batch:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh F receipts used more than one batch")
        else:
            braided_runtime = braided_runtime or body["runtime_contract"]
            if braided_runtime != body["runtime_contract"]:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh R receipts used more than one runtime")
            braided_batches[batch["artifact_id"]] = batch
        supports.append({
            "source_member": source["source_member"],
            "category_level": level,
            "production_spec": spec,
            "basis_assurance": source["assurance"],
            "retained_primary_receipt": retained,
            "fresh_receipt": CONTRACT.document_reference(receipt),
        })
    supports.sort(key=lambda row: (
        row["source_member"]["artifact_id"], row["category_level"]))
    if (
            fusion_runtime is None or braided_runtime is None or
            implementation is None or fusion_batch is None or
            len(braided_batches) != 5):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh verifier topology did not close")
    expected_telemetry = {
        "runtime_observation_count": 2,
        "worker_process_started_count": 1,
        "worker_restart_count": 0,
        "batch_request_count": 6,
        "sealed_batch_count": 6,
        "item_request_count": 11,
        "primary_batch_count": 1,
        "braided_child_batch_count": 5,
    }
    if any(telemetry.get(key) != value
           for key, value in expected_telemetry.items()):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh verifier operational topology changed")
    outcomes = telemetry.get("result_outcome_counts")
    if (
            type(outcomes) is not dict or outcomes.get("PROVED") != 11 or
            sum(outcomes.values()) != 11):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh verifier outcome accounting changed")
    body = {
        "schema": BODY_SCHEMA,
        "activation": "qualification-candidate",
        "authority": AUTHORITY,
        "source_basis": BASIS.
            factorized_siblings_a1_release_basis_root_reference(basis),
        "supports": supports,
        "pair_dispositions": basis_body["pair_dispositions"],
        "fusion_runtime_contract": fusion_runtime,
        "braided_runtime_contract": braided_runtime,
        "verifier_implementation": implementation,
        "fusion_batch": fusion_batch,
        "braided_batches": sorted(
            braided_batches.values(), key=lambda ref: ref["artifact_id"]),
        "member_count": 6,
        "support_count": 12,
        "pair_proof_count": 11,
        "worker_process_count": 1,
        "runtime_observation_count": 2,
        "batch_count": 6,
        "fusion_batch_count": 1,
        "braided_batch_count": 5,
        "distinct_fusion_presentation_count": 5,
        "distinct_braided_presentation_count": 6,
        "fresh_verification_count": 11,
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "qualification_id": _qualification_id(body),
        "body": body,
    }
    validate_release_qualification(document)
    return document


def _qualify_causal_factorized_siblings_a1_release_basis_impl(
        basis_closure, *, environment=None):
    """Freshly verify the eleven distinct six-member presentations."""
    if type(basis_closure) is not CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh qualification requires the exact causal basis capability")
    basis = CAUSAL.validate_causal_factorized_siblings_a1_release_basis(
        basis_closure)
    source_registry = (
        BASIS_REGISTRY.
        compile_factorized_siblings_a1_release_basis_profile_registry_candidate())
    merged = {}
    for artifact_id in basis_closure.artifact_ids:
        reference = basis_closure.artifact_reference(artifact_id)
        if artifact_id == source_registry.reference["artifact_id"]:
            continue
        _merge(merged, ((
            reference, basis_closure.artifact_bytes(artifact_id)),),
            "source basis artifact")
    artifacts = {key: value[1] for key, value in merged.items()}
    BASIS.validate_factorized_siblings_a1_release_basis_root_with_artifacts(
        basis, artifacts)
    members = []
    for reference in basis["body"]["source_members"]:
        members.append(COMMON.validate_member(
            _loads_json(artifacts[reference["artifact_id"]])))
    members.sort(key=lambda member: COMMON.member_reference(member)[
        "artifact_id"])
    f_items, braided_groups = _member_item_groups(members, artifacts)
    try:
        with CAMPAIGN.LocalVerificationCampaignSession(
                environment=environment) as session:
            f_executions = session.execute_primary_batch(
                f_items, "fusion_category")
            f_by_subject = {
                execution.receipt["body"]["subject"]["artifact_id"]:
                execution for execution in f_executions}
            if len(f_by_subject) != 5:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh primary batch changed its distinct F scope")
            r_executions = []
            for fusion_id, _parent_item, child_items in braided_groups:
                parent = f_by_subject.get(fusion_id)
                if parent is None:
                    raise FactorizedSiblingsA1ReleaseQualificationRejected(
                        "one R group lacks its freshly verified F parent")
                r_executions.extend(
                    session.execute_braided_child_batch(parent, child_items))
            telemetry = session.telemetry
    except (CAMPAIGN.LocalVerificationCampaignRejected,
            CAMPAIGN.LocalVerificationCampaignUnavailable, OSError) as exc:
        raise FactorizedSiblingsA1ReleaseQualificationUnavailable(
            "fresh six-member verifier campaign did not close") from exc
    for execution in (*f_executions, *r_executions):
        _receipt, assignments = _execution_assignments(execution)
        _merge(merged, assignments, "fresh verifier execution")
    artifacts = {key: value[1] for key, value in merged.items()}
    qualification = _build_qualification(
        basis, artifacts, f_executions, tuple(r_executions), telemetry)
    reference = release_qualification_reference(qualification)
    raw = CI.canonical_bytes(qualification)
    _merge(merged, ((reference, raw),), "fresh qualification root")
    registry = compile_release_qualification_profile_registry_candidate()
    try:
        resolved, _assignments = CLOSURE.build_and_resolve_closure(
            (reference,), tuple(merged[key] for key in sorted(merged)),
            registry)
        reopened_artifacts = {
            artifact_id: resolved.artifact_bytes(artifact_id)
            for artifact_id in resolved.artifact_ids}
        validate_release_qualification_with_artifacts(
            qualification, reopened_artifacts)
    except Exception as exc:
        if isinstance(exc, (
                FactorizedSiblingsA1ReleaseQualificationRejected,
                FactorizedSiblingsA1ReleaseQualificationUnavailable)):
            raise
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh qualification closure did not resolve") from exc
    if (
            resolved.root_ids != (qualification["qualification_id"],) or
            resolved.scientific_authority is not False):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "fresh qualification closure crossed its candidate boundary")
    return resolved, _assignments


def _validate_resolved_qualification(resolved, assignments):
    """Reopen one issued closure without rerunning Julia."""
    if type(resolved) is not CLOSURE.ResolvedArtifactClosure:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification validation requires an exact resolved closure")
    registry = compile_release_qualification_profile_registry_candidate()
    try:
        reopened = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), assignments, registry)
        if len(reopened.root_ids) != 1:
            raise ValueError("root count changed")
        root_raw = reopened.artifact_bytes(reopened.root_ids[0])
        root = loads_release_qualification(root_raw)
        artifacts = {
            artifact_id: reopened.artifact_bytes(artifact_id)
            for artifact_id in reopened.artifact_ids}
        validate_release_qualification_with_artifacts(root, artifacts)
    except Exception as exc:
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification fresh reopen failed") from exc
    if (
            reopened.manifest_id != resolved.manifest_id or
            reopened.root_ids != resolved.root_ids or
            reopened.artifact_ids != resolved.artifact_ids):
        raise FactorizedSiblingsA1ReleaseQualificationRejected(
            "qualification closure changed during reopen")
    return root


def _build_causal_qualification_api():
    token = object()
    issued = {}
    bound_guard = None
    resolved_type = CLOSURE.ResolvedArtifactClosure
    manifest_at = resolved_type.manifest.fget
    manifest_id_at = resolved_type.manifest_id.fget
    artifact_ids_at = resolved_type.artifact_ids.fget
    root_ids_at = resolved_type.root_ids.fget
    reference_at = resolved_type.artifact_reference
    bytes_at = resolved_type.artifact_bytes
    getpid_at = os.getpid

    class CausalFactorizedSiblingsA1ReleaseQualificationExecution:
        """Process-local proof that the fresh persistent worker was used."""

        __slots__ = ("_resolved", "_assignments", "_root_id", "_sealed")

        def __init__(self, resolved, assignments, *, factory_token=None):
            if factory_token is not token:
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "fresh qualification execution lacks its exact factory")
            encoded = tuple(
                (CI.canonical_bytes(reference), raw)
                for reference, raw in assignments)
            object.__setattr__(self, "_resolved", resolved)
            object.__setattr__(self, "_assignments", encoded)
            object.__setattr__(self, "_root_id", root_ids_at(resolved)[0])
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                getpid_at(), manifest_id_at(resolved), root_ids_at(resolved),
                artifact_ids_at(resolved), encoded, self._root_id)

        def __setattr__(self, _name, _value):
            raise AttributeError(
                "fresh qualification executions are immutable")

        def __reduce__(self):
            raise TypeError(
                "fresh qualification executions are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError(
                "fresh qualification executions are process-local")

        @property
        def manifest(self):
            return manifest_at(self._resolved)

        @property
        def manifest_id(self):
            return manifest_id_at(self._resolved)

        @property
        def artifact_ids(self):
            return artifact_ids_at(self._resolved)

        @property
        def root_ids(self):
            return root_ids_at(self._resolved)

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
        def writer_authority(self):
            return False

        @property
        def product_authority(self):
            return False

        def artifact_reference(self, artifact_id):
            return reference_at(self._resolved, artifact_id)

        def artifact_bytes(self, artifact_id):
            return bytes_at(self._resolved, artifact_id)

    def qualify(basis_closure, *, environment=None):
        if bound_guard is None:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh qualification guard is not bound")
        bound_guard()
        resolved, assignments = (
            _qualify_causal_factorized_siblings_a1_release_basis_impl(
                basis_closure, environment=environment))
        return CausalFactorizedSiblingsA1ReleaseQualificationExecution(
            resolved, assignments, factory_token=token)

    def validate(execution):
        if bound_guard is None:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh qualification guard is not bound")
        bound_guard()
        if type(execution) is not \
                CausalFactorizedSiblingsA1ReleaseQualificationExecution:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh qualification validation requires exact execution")
        state = issued.get(execution)
        current = (
            getpid_at(), manifest_id_at(execution._resolved),
            root_ids_at(execution._resolved),
            artifact_ids_at(execution._resolved),
            execution._assignments, execution._root_id)
        if state != current or execution._sealed is not True:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh qualification execution changed")
        try:
            assignments = tuple((
                CI.loads_exact_json(reference.decode("utf-8")), raw)
                for reference, raw in execution._assignments)
        except (UnicodeError, TypeError, ValueError) as exc:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh qualification assignments changed") from exc
        return _validate_resolved_qualification(
            execution._resolved, assignments)

    def bind_guard(guard):
        nonlocal bound_guard
        if bound_guard is not None or not callable(guard):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "fresh qualification guard binding changed")
        bound_guard = guard

    return (
        CausalFactorizedSiblingsA1ReleaseQualificationExecution,
        qualify, validate, bind_guard)


(
    CausalFactorizedSiblingsA1ReleaseQualificationExecution,
    qualify_causal_factorized_siblings_a1_release_basis,
    validate_causal_factorized_siblings_a1_release_qualification,
    _bind_causal_qualification_guard,
) = _build_causal_qualification_api()
del _build_causal_qualification_api


def _seal_callpoints():
    source_path = __file__
    with builtins.open(source_path, "rb") as handle:
        source_raw = handle.read()
    with builtins.open(SCHEMA_PATH, "rb") as handle:
        schema_raw = handle.read()
    source_sha = _sha256(source_raw)
    functions = {
        name: value for name, value in globals().items()
        if name.startswith("_") and callable(value) and name not in {
            "_seal_callpoints", "_require_callpoints",
            "_bind_causal_qualification_guard"}}
    publics = {
        name: globals()[name] for name in (
            "CausalFactorizedSiblingsA1ReleaseQualificationExecution",
            "validate_release_qualification",
            "release_qualification_reference",
            "loads_release_qualification",
            "validate_release_qualification_with_artifacts",
            "release_qualification_occurrences",
            "release_qualification_profile",
            "compile_release_qualification_profile_registry_candidate",
            "qualify_causal_factorized_siblings_a1_release_basis",
            "validate_causal_factorized_siblings_a1_release_qualification",
        )}
    function_contracts = {
        name: (
            value.__code__, value.__defaults__,
            None if value.__kwdefaults__ is None else
            dict(value.__kwdefaults__))
        for name, value in {**functions, **publics}.items()
        if hasattr(value, "__code__")}
    externals = (
        (CI, "canonical_bytes", CI.canonical_bytes),
        (CI, "loads_exact_json", CI.loads_exact_json),
        (CONTRACT, "_validate_artifact_reference",
         CONTRACT._validate_artifact_reference),
        (CONTRACT, "artifact_reference", CONTRACT.artifact_reference),
        (CONTRACT, "document_reference", CONTRACT.document_reference),
        (CONTRACT, "loads_exact_document", CONTRACT.loads_exact_document),
        (CONTRACT, "validate_verification_receipt",
         CONTRACT.validate_verification_receipt),
        (DBS, "validate_spec_v3", DBS.validate_spec_v3),
        (CAUSAL, "CausalFactorizedSiblingsA1ReleaseBasisClosure",
         CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure),
        (CAUSAL, "validate_causal_factorized_siblings_a1_release_basis",
         CAUSAL.validate_causal_factorized_siblings_a1_release_basis),
        (BASIS, "validate_factorized_siblings_a1_release_basis_root_with_artifacts",
         BASIS.validate_factorized_siblings_a1_release_basis_root_with_artifacts),
        (BASIS, "loads_factorized_siblings_a1_release_basis_root",
         BASIS.loads_factorized_siblings_a1_release_basis_root),
        (BASIS, "factorized_siblings_a1_release_basis_root_reference",
         BASIS.factorized_siblings_a1_release_basis_root_reference),
        (BASIS_REGISTRY,
         "compile_factorized_siblings_a1_release_basis_profile_registry_candidate",
         BASIS_REGISTRY.
         compile_factorized_siblings_a1_release_basis_profile_registry_candidate),
        (COMMON, "validate_member_with_artifacts",
         COMMON.validate_member_with_artifacts),
        (COMMON, "validate_member", COMMON.validate_member),
        (COMMON, "member_reference", COMMON.member_reference),
        (CAMPAIGN, "LocalVerificationCampaignSession",
         CAMPAIGN.LocalVerificationCampaignSession),
        (CAMPAIGN, "_validate_campaign_batch",
         CAMPAIGN._validate_campaign_batch),
        (CAMPAIGN, "_implementation_snapshot",
         CAMPAIGN._implementation_snapshot),
        (CLOSURE, "compile_candidate_profile_registry",
         CLOSURE.compile_candidate_profile_registry),
        (CLOSURE, "ArtifactProfile", CLOSURE.ArtifactProfile),
        (CLOSURE, "DependencyOccurrence", CLOSURE.DependencyOccurrence),
        (CLOSURE, "ResolvedArtifactClosure",
         CLOSURE.ResolvedArtifactClosure),
        (CLOSURE, "build_and_resolve_closure",
         CLOSURE.build_and_resolve_closure),
        (CLOSURE, "resolve_closure", CLOSURE.resolve_closure),
        (RUNTIME, "validate_recorded", RUNTIME.validate_recorded),
        (OBJECT, "validate_closed_object_kernel",
         OBJECT.validate_closed_object_kernel),
        (CHILD, "validate_braided_child_kernel",
         CHILD.validate_braided_child_kernel),
        (CAMPAIGN.LocalVerificationCampaignSession,
         "execute_primary_batch",
         CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch),
        (CAMPAIGN.LocalVerificationCampaignSession,
         "execute_braided_child_batch",
         CAMPAIGN.LocalVerificationCampaignSession.
         execute_braided_child_batch),
        (CAMPAIGN.LocalVerificationCampaignSession, "__enter__",
         CAMPAIGN.LocalVerificationCampaignSession.__enter__),
        (CAMPAIGN.LocalVerificationCampaignSession, "__exit__",
         CAMPAIGN.LocalVerificationCampaignSession.__exit__),
        (CAMPAIGN.LocalVerificationCampaignSession, "telemetry",
         CAMPAIGN.LocalVerificationCampaignSession.telemetry),
        (CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure,
         "artifact_ids",
         CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure.artifact_ids),
        (CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure,
         "artifact_reference",
         CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure.
         artifact_reference),
        (CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure,
         "artifact_bytes",
         CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure.artifact_bytes),
        (CLOSURE.ResolvedArtifactClosure, "artifact_ids",
         CLOSURE.ResolvedArtifactClosure.artifact_ids),
        (CLOSURE.ResolvedArtifactClosure, "manifest",
         CLOSURE.ResolvedArtifactClosure.manifest),
        (CLOSURE.ResolvedArtifactClosure, "manifest_id",
         CLOSURE.ResolvedArtifactClosure.manifest_id),
        (CLOSURE.ResolvedArtifactClosure, "root_ids",
         CLOSURE.ResolvedArtifactClosure.root_ids),
        (CLOSURE.ResolvedArtifactClosure, "artifact_reference",
         CLOSURE.ResolvedArtifactClosure.artifact_reference),
        (CLOSURE.ResolvedArtifactClosure, "artifact_bytes",
         CLOSURE.ResolvedArtifactClosure.artifact_bytes),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "__init__",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.__init__),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "__setattr__",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.__setattr__),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "__reduce__",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.__reduce__),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "__reduce_ex__",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         __reduce_ex__),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "manifest",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.manifest),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "manifest_id",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.manifest_id),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "artifact_ids",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.artifact_ids),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "root_ids",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.root_ids),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "root_id",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.root_id),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "scientific_authority",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         scientific_authority),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "release_qualification_authority",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         release_qualification_authority),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "release_authority",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         release_authority),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "writer_authority",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         writer_authority),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "product_authority",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         product_authority),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "artifact_reference",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         artifact_reference),
        (CausalFactorizedSiblingsA1ReleaseQualificationExecution,
         "artifact_bytes",
         CausalFactorizedSiblingsA1ReleaseQualificationExecution.
         artifact_bytes),
        (jsonschema.Draft202012Validator, "validate",
         jsonschema.Draft202012Validator.validate),
        (os, "getpid", os.getpid),
        (hashlib, "sha256", hashlib.sha256),
        (builtins, "open", builtins.open),
    )
    session_attribute_names = (
        "__init__", "__reduce__", "__reduce_ex__", "mode", "telemetry",
        "_read_marker", "_abort", "_poison", "_require_live",
        "_write_request", "_state", "execute_primary_batch",
        "execute_braided_child_batch", "close", "__enter__", "__exit__",
    )
    session_attributes = tuple(
        (CAMPAIGN.LocalVerificationCampaignSession, name,
         vars(CAMPAIGN.LocalVerificationCampaignSession)[name])
        for name in session_attribute_names)
    campaign_helpers = tuple(
        (CAMPAIGN, name, value)
        for name, value in sorted(vars(CAMPAIGN).items())
        if (
            name.startswith("_") and callable(value) and
            getattr(value, "__module__", None) == CAMPAIGN.__name__))
    externals = externals + tuple(
        row for row in (*session_attributes, *campaign_helpers)
        if row not in externals)

    def callable_contract(value):
        targets = (
            (value.fget, value.fset, value.fdel)
            if type(value) is property else (value,))
        return tuple(
            None if target is None else (
                target,
                getattr(target, "__code__", None),
                repr(getattr(target, "__defaults__", None)),
                repr(getattr(target, "__kwdefaults__", None)),
            )
            for target in targets)

    external_contracts = tuple(
        callable_contract(value) for _owner, _name, value in externals)
    schema_validator = _SCHEMA_VALIDATOR
    schema_validator_raw = CI.canonical_bytes(_SCHEMA_VALIDATOR.schema)
    constants = (
        SCHEMA, BODY_SCHEMA, QUALIFICATION_PREFIX, QUALIFICATION_TAG,
        AUTHORITY, PROFILE_COUNT, PROFILE_REGISTRY_ID, SCHEMA_PATH,
        _TRUE_FIELDS, _FALSE_FIELDS, RELEASE.PAIR_SCHEMA,
        CAMPAIGN.CAMPAIGN_BATCH_SCHEMA, CAMPAIGN.CAMPAIGN_BATCH_SCOPE,
        CAMPAIGN.IMPLEMENTATION_SCHEMA, CAMPAIGN.LOCAL.PRIMARY_CONTEXT,
        CAMPAIGN.LOCAL.CHILD_CONTEXT, CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        CONTRACT.CANONICALIZER, CONTRACT.DIGEST_ALGORITHM,
        CONTRACT.RECEIPT_SCHEMA, RUNTIME.SCHEMA, OBJECT.KERNEL_SCHEMA,
        CHILD.KERNEL_SCHEMA, BASIS.ROOT_SCHEMA, COMMON.SCHEMA,
        SHARED_BASIS.ASSURANCE_SCHEMA)

    def require():
        if any(globals().get(name) is not value
               for name, value in functions.items()):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification internal callpoints changed")
        if any(globals().get(name) is not value
               for name, value in publics.items()):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification public routes changed")
        for name, value in {**functions, **publics}.items():
            contract = function_contracts.get(name)
            if contract is None:
                continue
            if (
                    value.__code__ is not contract[0] or
                    value.__defaults__ != contract[1] or
                    (None if value.__kwdefaults__ is None else
                     dict(value.__kwdefaults__)) != contract[2]):
                raise FactorizedSiblingsA1ReleaseQualificationRejected(
                    "release-qualification function contract changed")
        if any(getattr(owner, name, None) is not value
               for owner, name, value in externals):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification dependency callpoints changed")
        if tuple(
                callable_contract(getattr(owner, name, None))
                for owner, name, _value in externals) != external_contracts:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification dependency contracts changed")
        if (
                globals().get("_SCHEMA_VALIDATOR") is not schema_validator or
                CI.canonical_bytes(_SCHEMA_VALIDATOR.schema) !=
                schema_validator_raw):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification schema validator changed")
        if (
                (SCHEMA, BODY_SCHEMA, QUALIFICATION_PREFIX,
                 QUALIFICATION_TAG, AUTHORITY, PROFILE_COUNT,
                 PROFILE_REGISTRY_ID, SCHEMA_PATH,
                 _TRUE_FIELDS, _FALSE_FIELDS, RELEASE.PAIR_SCHEMA,
                 CAMPAIGN.CAMPAIGN_BATCH_SCHEMA,
                 CAMPAIGN.CAMPAIGN_BATCH_SCOPE,
                 CAMPAIGN.IMPLEMENTATION_SCHEMA,
                 CAMPAIGN.LOCAL.PRIMARY_CONTEXT,
                 CAMPAIGN.LOCAL.CHILD_CONTEXT,
                 CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
                 CONTRACT.CANONICALIZER, CONTRACT.DIGEST_ALGORITHM,
                 CONTRACT.RECEIPT_SCHEMA, RUNTIME.SCHEMA,
                 OBJECT.KERNEL_SCHEMA, CHILD.KERNEL_SCHEMA,
                 BASIS.ROOT_SCHEMA, COMMON.SCHEMA,
                 SHARED_BASIS.ASSURANCE_SCHEMA) != constants):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification protocol constants changed")
        try:
            with builtins.open(source_path, "rb") as handle:
                current = handle.read()
            with builtins.open(SCHEMA_PATH, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification source is unavailable") from exc
        if (
                current != source_raw or _sha256(current) != source_sha or
                current_schema != schema_raw):
            raise FactorizedSiblingsA1ReleaseQualificationRejected(
                "release-qualification source changed after import")

    return require


_require_callpoints = _seal_callpoints()
_bind_causal_qualification_guard(_require_callpoints)
del _bind_causal_qualification_guard
del _seal_callpoints
