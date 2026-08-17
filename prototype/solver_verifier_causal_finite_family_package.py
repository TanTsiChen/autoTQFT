"""Durable index for one causal scalar finite-family calculation.

The package is deliberately narrower than an Atlas category record.  It binds
the physical causal-attempt terminals, every returned presentation and owner,
the exact object-verification dispositions, finite-domain C8 receipts,
quotient receipts, and terminal-domain accounting into one content-addressed
root.  Evidence objects are published before that root.  Attempt locators are
relative to the package archive root and are reconstructed from content IDs;
no machine-local path is persisted.

This layer does not replay category algebra, establish quotient/category-
identity consistency, admit a category, select a current view, or write the
product database.  Those are separate downstream propositions.
"""

import hashlib
import os
import re

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


SCHEMA = "scientific-causal-scalar-finite-family-package@v1-candidate"
PACKAGE_TAG = "autotqft-causal-scalar-finite-family-package@v1"
PACKAGE_PREFIX = "causal-scalar-finite-family-package-sha256-"
AUTHORITY = (
    "durable_complete_causal_finite_family_evidence_index_no_independent_"
    "replay_no_identity_no_admission_no_writer")
PACKAGE_PROFILE = "scalar-multiplicity-free-declared-finite-domain@v1"

_ATTEMPT_ID = re.compile(r"^causal-category-attempt-sha256-[0-9a-f]{64}$")
_MANIFEST_ID = re.compile(
    r"^closed-artifact-closure-manifest-sha256-[0-9a-f]{64}$")
_FAMILY_KINDS = {"fusion", "braiding"}
_TERMINAL_KINDS = {"nonempty_solution_family", "empty_solution_domain"}
_OBJECT_DIRECTORY = "causal-finite-family-objects"
_PACKAGE_DIRECTORY = "causal-finite-family-packages"

_TRUE_FIELDS = (
    "all_attempt_terminals_bound",
    "every_returned_presentation_dispositioned",
    "every_positive_fusion_parent_has_one_braiding_terminal",
    "finite_domain_coverage_receipts_bound",
    "required_quotient_receipts_bound",
    "terminal_domain_accounting_receipt_bound",
    "every_package_role_object_indexed",
)
_FALSE_FIELDS = (
    "category_algebra_recomputed_during_packaging",
    "independent_package_replay_complete",
    "quotient_identity_consistency_established",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "current_view_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "unbounded_census_authority",
    "scientific_authority",
)
_BODY_FIELDS = {
    "activation", "authority", "package_profile", "source_lane",
    "families", "global_joint_quotient_receipt",
    "terminal_domain_accounting_receipt", "artifact_index",
    "artifact_index_sha256", "family_count", "fusion_presentation_count",
    "braided_presentation_count", "empty_family_count",
    *_TRUE_FIELDS, *_FALSE_FIELDS,
}
_FAMILY_FIELDS = {
    "family_kind", "parent_fusion_presentation", "attempt_id",
    "terminal_manifest_id", "attempt_terminal", "terminal_kind",
    "presentations", "coverage_receipt", "family_quotient_receipt",
}
_PRESENTATION_FIELDS = {
    "presentation", "selection_qualification", "verification_receipt",
    "origin_artifacts",
}


class CausalFiniteFamilyPackageRejected(ValueError):
    """The package document, object store, or causal binding failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _package_id(body):
    return PACKAGE_PREFIX + _sha256(CI.canonical_bytes([
        PACKAGE_TAG, SCHEMA, body]))


def _reference(reference, *, schema=None, label="artifact"):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFiniteFamilyPackageRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise CausalFiniteFamilyPackageRejected(
            label + " has the wrong artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _reference(reference, label=label)
    if not isinstance(raw, bytes):
        raise CausalFiniteFamilyPackageRejected(
            label + " is not exact bytes")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFiniteFamilyPackageRejected(
            label + " cannot be reconstructed") from exc
    if expected != reference:
        raise CausalFiniteFamilyPackageRejected(
            label + " bytes differ from their exact reference")


def _canonical_reference_list(values, label):
    if not isinstance(values, list):
        raise CausalFiniteFamilyPackageRejected(label + " is not a list")
    for reference in values:
        _reference(reference, label=label)
    expected = sorted(values, key=lambda row: row["artifact_id"])
    if values != expected or len(values) != len({
            row["artifact_id"] for row in values}):
        raise CausalFiniteFamilyPackageRejected(
            label + " is not a sorted unique reference set")
    return values


def _validate_presentation_row(row, family_kind):
    if not isinstance(row, dict) or set(row) != _PRESENTATION_FIELDS:
        raise CausalFiniteFamilyPackageRejected(
            "finite-family presentation row changed fields")
    expected_schema = (
        ADAPTER.FUSION_PRESENTATION_PROFILE
        if family_kind == "fusion" else
        ADAPTER.BRAIDED_PRESENTATION_PROFILE)
    _reference(
        row["presentation"], schema=expected_schema,
        label="family presentation")
    _reference(
        row["selection_qualification"], schema=BATCH_ARCHIVE.SELECTION_SCHEMA,
        label="archive selection qualification")
    _reference(
        row["verification_receipt"], schema=CONTRACT.RECEIPT_SCHEMA,
        label="object verification receipt")
    origins = _canonical_reference_list(
        row["origin_artifacts"], "presentation origins")
    if not origins or any(
            origin["artifact_schema"] != ADAPTER.ORIGIN_SCHEMA
            for origin in origins):
        raise CausalFiniteFamilyPackageRejected(
            "one returned presentation lacks its exact origin owner set")
    return row


def _validate_family(row):
    if not isinstance(row, dict) or set(row) != _FAMILY_FIELDS:
        raise CausalFiniteFamilyPackageRejected(
            "causal family row changed fields")
    kind = row["family_kind"]
    if kind not in _FAMILY_KINDS:
        raise CausalFiniteFamilyPackageRejected(
            "causal family has an unsupported kind")
    parent = row["parent_fusion_presentation"]
    if kind == "fusion":
        if parent is not None:
            raise CausalFiniteFamilyPackageRejected(
                "fusion family unexpectedly acquired a parent presentation")
    else:
        _reference(
            parent, schema=ADAPTER.FUSION_PRESENTATION_PROFILE,
            label="braiding-family fusion parent")
    if (
            not isinstance(row["attempt_id"], str) or
            _ATTEMPT_ID.fullmatch(row["attempt_id"]) is None or
            not isinstance(row["terminal_manifest_id"], str) or
            _MANIFEST_ID.fullmatch(row["terminal_manifest_id"]) is None):
        raise CausalFiniteFamilyPackageRejected(
            "family attempt locator is not a portable content identity")
    _reference(
        row["attempt_terminal"], schema=ATTEMPT.TERMINAL_SCHEMA,
        label="causal attempt terminal")
    terminal_kind = row["terminal_kind"]
    if terminal_kind not in _TERMINAL_KINDS:
        raise CausalFiniteFamilyPackageRejected(
            "family terminal has an unsupported disposition")
    presentations = row["presentations"]
    if not isinstance(presentations, list):
        raise CausalFiniteFamilyPackageRejected(
            "family presentations are not a complete list")
    for presentation in presentations:
        _validate_presentation_row(presentation, kind)
    if presentations != sorted(
            presentations,
            key=lambda value: value["presentation"]["artifact_id"]):
        raise CausalFiniteFamilyPackageRejected(
            "family presentations are not in canonical identity order")
    presentation_ids = [
        value["presentation"]["artifact_id"] for value in presentations]
    if len(presentation_ids) != len(set(presentation_ids)):
        raise CausalFiniteFamilyPackageRejected(
            "family repeats one returned presentation")
    if (terminal_kind == "nonempty_solution_family") != bool(presentations):
        raise CausalFiniteFamilyPackageRejected(
            "family terminal kind differs from its complete presentation set")
    _reference(
        row["coverage_receipt"], schema=CONTRACT.RECEIPT_SCHEMA,
        label="finite-domain coverage receipt")
    quotient = row["family_quotient_receipt"]
    if kind == "fusion" and presentations:
        _reference(
            quotient, schema=CONTRACT.RECEIPT_SCHEMA,
            label="fusion-family quotient receipt")
    elif quotient is not None:
        raise CausalFiniteFamilyPackageRejected(
            "family acquired a quotient receipt outside the reviewed role")
    return row


def _artifact_index_digest(index):
    return _sha256(CI.canonical_bytes([
        "autotqft-causal-finite-family-artifact-index@v1", index]))


def validate_package(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "package_id", "body"} or
            exact["schema"] != SCHEMA or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _BODY_FIELDS or
            exact["package_id"] != _package_id(exact["body"])):
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package identity or fields changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["package_profile"] != PACKAGE_PROFILE or
            body["source_lane"] not in {
                "category_coordinates", "symmetry_coordinates"} or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package changed its claim boundary")

    families = body["families"]
    if not isinstance(families, list) or not families:
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package has no fusion-domain family")
    for family in families:
        _validate_family(family)
    expected_families = sorted(families, key=lambda row: (
        0 if row["family_kind"] == "fusion" else 1,
        "" if row["parent_fusion_presentation"] is None else
        row["parent_fusion_presentation"]["artifact_id"],
        row["attempt_id"],
    ))
    if families != expected_families:
        raise CausalFiniteFamilyPackageRejected(
            "causal families are not in canonical parent order")
    fusion_families = [
        family for family in families if family["family_kind"] == "fusion"]
    if len(fusion_families) != 1:
        raise CausalFiniteFamilyPackageRejected(
            "package must bind exactly one declared fusion solution domain")
    fusion_presentations = fusion_families[0]["presentations"]
    fusion_by_id = {
        row["presentation"]["artifact_id"]: row["presentation"]
        for row in fusion_presentations}
    braiding_families = [
        family for family in families if family["family_kind"] == "braiding"]
    braiding_parents = [
        family["parent_fusion_presentation"] for family in braiding_families]
    if (
            len(braiding_parents) != len({
                reference["artifact_id"] for reference in braiding_parents}) or
            {reference["artifact_id"] for reference in braiding_parents} !=
                set(fusion_by_id) or
            any(fusion_by_id[parent["artifact_id"]] != parent
                for parent in braiding_parents)):
        raise CausalFiniteFamilyPackageRejected(
            "braiding terminal families do not partition the positive F parents")

    all_presentations = [
        presentation
        for family in families for presentation in family["presentations"]]
    all_presentation_ids = [
        row["presentation"]["artifact_id"] for row in all_presentations]
    if len(all_presentation_ids) != len(set(all_presentation_ids)):
        raise CausalFiniteFamilyPackageRejected(
            "one presentation occurs in more than one family")
    attempt_ids = [family["attempt_id"] for family in families]
    if len(attempt_ids) != len(set(attempt_ids)):
        raise CausalFiniteFamilyPackageRejected(
            "one causal attempt was assigned to more than one family")

    braided_count = sum(
        len(family["presentations"]) for family in braiding_families)
    global_quotient = body["global_joint_quotient_receipt"]
    if braided_count:
        _reference(
            global_quotient, schema=CONTRACT.RECEIPT_SCHEMA,
            label="global joint F/R quotient receipt")
    elif global_quotient is not None:
        raise CausalFiniteFamilyPackageRejected(
            "empty braided union acquired a global quotient receipt")
    _reference(
        body["terminal_domain_accounting_receipt"],
        schema=CONTRACT.RECEIPT_SCHEMA,
        label="terminal-domain accounting receipt")

    index = _canonical_reference_list(
        body["artifact_index"], "finite-family artifact index")
    index_by_id = {row["artifact_id"]: row for row in index}
    required = []
    for family in families:
        required.extend((family["attempt_terminal"], family["coverage_receipt"]))
        if family["family_quotient_receipt"] is not None:
            required.append(family["family_quotient_receipt"])
        if family["parent_fusion_presentation"] is not None:
            required.append(family["parent_fusion_presentation"])
        for row in family["presentations"]:
            required.extend((
                row["presentation"], row["selection_qualification"],
                row["verification_receipt"], *row["origin_artifacts"]))
    if global_quotient is not None:
        required.append(global_quotient)
    required.append(body["terminal_domain_accounting_receipt"])
    for reference in required:
        if index_by_id.get(reference["artifact_id"]) != reference:
            raise CausalFiniteFamilyPackageRejected(
                "a package role is absent from the complete artifact index")
    if (
            body["artifact_index_sha256"] != _artifact_index_digest(index) or
            body["family_count"] != len(families) or
            body["fusion_presentation_count"] != len(fusion_presentations) or
            body["braided_presentation_count"] != braided_count or
            body["empty_family_count"] != sum(
                family["terminal_kind"] == "empty_solution_domain"
                for family in families)):
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package accounting changed")
    return exact


def build_package(
        *, source_lane, families, global_joint_quotient_receipt,
        terminal_domain_accounting_receipt, artifact_references):
    """Build an authority-free exact package index from reviewed role rows."""
    families = _copy_exact(list(families))
    artifact_index = sorted(
        _copy_exact(list(artifact_references)),
        key=lambda row: row["artifact_id"])
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "package_profile": PACKAGE_PROFILE,
        "source_lane": source_lane,
        "families": families,
        "global_joint_quotient_receipt": _copy_exact(
            global_joint_quotient_receipt),
        "terminal_domain_accounting_receipt": _copy_exact(
            terminal_domain_accounting_receipt),
        "artifact_index": artifact_index,
        "artifact_index_sha256": _artifact_index_digest(artifact_index),
        "family_count": len(families),
        "fusion_presentation_count": sum(
            len(family["presentations"])
            for family in families if family["family_kind"] == "fusion"),
        "braided_presentation_count": sum(
            len(family["presentations"])
            for family in families if family["family_kind"] == "braiding"),
        "empty_family_count": sum(
            family["terminal_kind"] == "empty_solution_domain"
            for family in families),
        "all_attempt_terminals_bound": True,
        "every_returned_presentation_dispositioned": True,
        "every_positive_fusion_parent_has_one_braiding_terminal": True,
        "finite_domain_coverage_receipts_bound": True,
        "required_quotient_receipts_bound": True,
        "terminal_domain_accounting_receipt_bound": True,
        "every_package_role_object_indexed": True,
        "category_algebra_recomputed_during_packaging": False,
        "independent_package_replay_complete": False,
        "quotient_identity_consistency_established": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "external_union_authority": False,
        "genesis_authority": False,
        "unbounded_census_authority": False,
        "scientific_authority": False,
    }
    return validate_package({
        "schema": SCHEMA,
        "package_id": _package_id(body),
        "body": body,
    })


def _object_path(archive_directory, artifact_id):
    return os.path.join(
        archive_directory, _OBJECT_DIRECTORY,
        ARCHIVE._layout_name("causal-family-artifact", artifact_id, ".bin"))


def _package_path(archive_directory, package_id):
    return os.path.join(
        archive_directory, _PACKAGE_DIRECTORY,
        ARCHIVE._layout_name("causal-family-package", package_id, ".json"))


def _validated_assignments(document, assignments):
    document = validate_package(document)
    if not isinstance(assignments, (list, tuple)):
        raise CausalFiniteFamilyPackageRejected(
            "package object assignments are not an exact sequence")
    expected = {
        row["artifact_id"]: row for row in document["body"]["artifact_index"]}
    resolved = {}
    for assignment in assignments:
        if not isinstance(assignment, (list, tuple)) or len(assignment) != 2:
            raise CausalFiniteFamilyPackageRejected(
                "one package object assignment changed shape")
        reference, raw = assignment
        _reference_matches_raw(reference, raw, "package evidence object")
        artifact_id = reference["artifact_id"]
        if expected.get(artifact_id) != reference:
            raise CausalFiniteFamilyPackageRejected(
                "package object assignment is outside its exact index")
        prior = resolved.get(artifact_id)
        if prior is not None and prior != raw:
            raise CausalFiniteFamilyPackageRejected(
                "equal package object identity has unequal exact bytes")
        if prior is not None:
            raise CausalFiniteFamilyPackageRejected(
                "package object assignments repeat one exact identity")
        resolved[artifact_id] = raw
    if set(resolved) != set(expected):
        raise CausalFiniteFamilyPackageRejected(
            "package object assignments do not cover the complete index")
    return document, expected, resolved


def _positive_receipt(reference, resolver, label):
    try:
        raw = resolver[reference["artifact_id"]]
        receipt = CONTRACT.loads_exact_document(raw)
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFiniteFamilyPackageRejected(
            label + " is not one exact verification receipt") from exc
    if (
            CONTRACT.document_reference(receipt) != reference or
            receipt["body"]["outcome"] != "PROVED"):
        raise CausalFiniteFamilyPackageRejected(
            label + " is not the bound positive receipt")
    return receipt


def _validate_attempt_archives(document, archive_directory, resolver):
    """Reopen every causal attempt and bind its terminal and returned batch."""
    for family in document["body"]["families"]:
        try:
            state = ATTEMPT._open_completed_attempt_state(
                archive_directory, family["attempt_id"],
                family["terminal_manifest_id"])
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise CausalFiniteFamilyPackageRejected(
                "one package causal attempt could not be freshly reopened") \
                from exc
        terminal_reference = ATTEMPT.terminal_reference(state["terminal"])
        if (
                terminal_reference != family["attempt_terminal"] or
                resolver[terminal_reference["artifact_id"]] !=
                    state["terminal_raw"]):
            raise CausalFiniteFamilyPackageRejected(
                "package terminal differs from its physical causal archive")
        expected_mode = "fusion_atlas" if family["family_kind"] == "fusion" \
            else "braiding"
        if state["terminal"]["body"]["mode"] != expected_mode:
            raise CausalFiniteFamilyPackageRejected(
                "package family kind differs from the causal attempt mode")
        batch = state["batch_state"]
        index_by_id = {
            reference["artifact_id"]: reference
            for reference in batch["root"]["body"]["artifact_index"]}
        proposal_rows = batch["v2_bundle"]["body"]["proposals"]
        proposals = {
            row["proposal_artifact"]["artifact_id"]: row
            for row in proposal_rows}
        packaged = {
            row["presentation"]["artifact_id"]: row
            for row in family["presentations"]}
        if set(proposals) != set(packaged):
            raise CausalFiniteFamilyPackageRejected(
                "package dispositions differ from the complete returned batch")
        for proposal_id, proposal in proposals.items():
            row = packaged[proposal_id]
            expected_origins = sorted(
                [index_by_id[origin_id] for origin_id in proposal["origin_ids"]],
                key=lambda reference: reference["artifact_id"])
            if (
                    row["presentation"] != proposal["proposal_artifact"] or
                    row["origin_artifacts"] != expected_origins):
                raise CausalFiniteFamilyPackageRejected(
                    "package presentation or origin owner set changed")
            for origin_reference in expected_origins:
                try:
                    origin = CI.loads_exact_json(
                        batch["resolver"][origin_reference["artifact_id"]]
                        .decode("utf-8"))
                except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
                    raise CausalFiniteFamilyPackageRejected(
                        "one package origin could not be reopened exactly") \
                        from exc
                if (
                        CI.canonical_bytes(origin) !=
                            batch["resolver"][origin_reference["artifact_id"]] or
                        origin.get("schema") != ADAPTER.ORIGIN_SCHEMA or
                        origin.get("body", {}).get("lane") !=
                            document["body"]["source_lane"] or
                        origin.get("body", {}).get("proposal_artifact") !=
                            row["presentation"]):
                    raise CausalFiniteFamilyPackageRejected(
                        "package source lane differs from its archived exact "
                        "origin provenance")
            expected_qualification = BATCH_ARCHIVE._qualification_from_state(
                batch, proposal_id)
            qualification_raw = CI.canonical_bytes(expected_qualification)
            if (
                    CONTRACT.artifact_reference(
                        expected_qualification["qualification_id"],
                        BATCH_ARCHIVE.SELECTION_SCHEMA,
                        qualification_raw) != row["selection_qualification"] or
                    resolver[row["selection_qualification"]["artifact_id"]] !=
                        qualification_raw or
                    resolver[row["presentation"]["artifact_id"]] !=
                        batch["resolver"][proposal_id]):
                raise CausalFiniteFamilyPackageRejected(
                    "package selection differs from its archived owner projection")
            receipt = _positive_receipt(
                row["verification_receipt"], resolver,
                "package object-verification disposition")
            if (
                    receipt["body"]["subject"] != row["presentation"] or
                    receipt["body"]["verification_scope"] !=
                        "one_closed_presentation"):
                raise CausalFiniteFamilyPackageRejected(
                    "package object receipt changed its exact presentation")
        _positive_receipt(
            family["coverage_receipt"], resolver,
            "package finite-domain coverage")
        if family["family_quotient_receipt"] is not None:
            _positive_receipt(
                family["family_quotient_receipt"], resolver,
                "package fusion quotient")

    global_quotient = document["body"]["global_joint_quotient_receipt"]
    if global_quotient is not None:
        _positive_receipt(
            global_quotient, resolver, "package global joint quotient")
    _positive_receipt(
        document["body"]["terminal_domain_accounting_receipt"], resolver,
        "package terminal-domain accounting")


class ResolvedCausalFiniteFamilyPackage:
    """Process-local immutable view of one freshly reopened exact package."""

    __slots__ = ("_document_raw", "_artifact_bytes", "_sealed")

    def __init__(self, document, artifact_bytes):
        object.__setattr__(self, "_document_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_artifact_bytes", dict(artifact_bytes))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("resolved causal family packages are immutable")

    def __reduce__(self):
        raise TypeError("resolved causal family packages are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved causal family packages are process-local")

    def __copy__(self):
        raise TypeError("resolved causal family packages cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved causal family packages cannot be copied")

    @property
    def document(self):
        return validate_package(CI.loads_exact_json(
            self._document_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalFiniteFamilyPackageRejected(
                "artifact is outside the resolved finite-family package") from exc


def publish_package(
        document, assignments, archive_directory,
        quarantine_directory=None):
    """Publish all evidence objects first, then one exact package root."""
    document, references, resolver = _validated_assignments(
        document, assignments)
    archive_directory = ARCHIVE._ensure_directory(archive_directory)
    object_directory = ARCHIVE._ensure_directory(os.path.join(
        archive_directory, _OBJECT_DIRECTORY))
    package_directory = ARCHIVE._ensure_directory(os.path.join(
        archive_directory, _PACKAGE_DIRECTORY))
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(archive_directory),
            os.path.basename(archive_directory) + "-quarantine")

    _validate_attempt_archives(document, archive_directory, resolver)
    published = 0
    idempotent = 0
    for artifact_id in sorted(resolver):
        created = ARCHIVE._publish_exact(
            _object_path(archive_directory, artifact_id), resolver[artifact_id],
            kind="causal-family-artifact", address=artifact_id,
            quarantine_directory=os.path.abspath(quarantine_directory))
        if created:
            published += 1
        else:
            idempotent += 1
    ARCHIVE._fsync_directory(object_directory)

    raw = CI.canonical_bytes(document)
    created = ARCHIVE._publish_exact(
        _package_path(archive_directory, document["package_id"]), raw,
        kind="causal-family-package", address=document["package_id"],
        quarantine_directory=os.path.abspath(quarantine_directory))
    ARCHIVE._fsync_directory(package_directory)
    ARCHIVE._fsync_directory(archive_directory)
    resolved = load_package(archive_directory, document["package_id"])
    if resolved.document != document:
        raise CausalFiniteFamilyPackageRejected(
            "published package differs from its fresh physical replay")
    return {
        "package_id": document["package_id"],
        "artifact_count": len(references),
        "objects_published": published,
        "objects_idempotent": idempotent,
        "root_publication": "PUBLISHED" if created else "IDEMPOTENT",
        "physical_package_replayed": True,
        "category_algebra_recomputed": False,
        "independent_package_replay_complete": False,
        "scientific_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def load_package(archive_directory, package_id):
    """Freshly load exact package objects and every physical attempt archive."""
    if (
            not isinstance(package_id, str) or
            not package_id.startswith(PACKAGE_PREFIX)):
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package address is invalid")
    archive_directory = os.path.abspath(archive_directory)
    try:
        raw = ARCHIVE._read_regular(
            _package_path(archive_directory, package_id),
            "causal finite-family package")
        document = validate_package(CI.loads_exact_json(raw.decode("utf-8")))
    except CausalFiniteFamilyPackageRejected:
        raise
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package root is unavailable or invalid") \
            from exc
    if CI.canonical_bytes(document) != raw or document["package_id"] != package_id:
        raise CausalFiniteFamilyPackageRejected(
            "causal finite-family package root changed exact bytes")
    resolver = {}
    for reference in document["body"]["artifact_index"]:
        try:
            object_raw = ARCHIVE._read_regular(
                _object_path(archive_directory, reference["artifact_id"]),
                "causal finite-family evidence object")
        except OSError as exc:
            raise CausalFiniteFamilyPackageRejected(
                "causal finite-family package object is absent") from exc
        _reference_matches_raw(
            reference, object_raw, "causal finite-family evidence object")
        resolver[reference["artifact_id"]] = object_raw
    _validate_attempt_archives(document, archive_directory, resolver)
    return ResolvedCausalFiniteFamilyPackage(document, resolver)
