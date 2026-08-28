#!/usr/bin/env python3
"""Adapt one reopened Z5 survivor pair to the existing category-v2 layer.

The source archive must already contain two positive complete-presentation
verifications and one terminal exact matrix pair result.  This module reopens
that complete physical closure, preserves each endpoint's own positive parent
receipt as its stable local-validity evidence, and delegates a fresh persisted
pair replay to the existing matrix/category-v2 adapter. The parent kernel's
fixed provenance extension is validated by the archive route and projected
away into a separately retained mathematical-result artifact because the
unchanged generic replayer deliberately accepts no extra evidence fields.

The pair adapter decides one frozen pair only.  A thin optional assembler feeds
terminal adapted pairs into the existing selected-scope, partition, exact
closure, and root-last archive owners.  It adds no pair algorithm or schema and
grants no stable category identity, global quotient, census, novelty, release,
writer, or product authority.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path
import tempfile

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import cyclic_near_group_seed_survivor_equivalence as EQUIVALENCE
import cyclic_near_group_seed_survivor_verification as SURVIVOR
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_category_v2_profile_registry as CATEGORY_V2_REGISTRY
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_frozen_family as FAMILY
import solver_verifier_matrix_equivalence_executor as MATRIX_EXECUTOR


class SurvivorCategoryV2HandoffRejected(ValueError):
    """The reopened pair could not cross the exact category-v2 boundary."""


def _reject(message):
    raise SurvivorCategoryV2HandoffRejected(message)


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=reference)


def _proved_parent_family_occurrences(document):
    rows = []
    for index, member in enumerate(document["body"]["members"]):
        rows.extend((
            _occurrence(
                "proved_parent_subject", "subject-%08d" % index,
                member["subject"]),
            _occurrence(
                "proved_parent_receipt", "receipt-%08d" % index,
                member["parent_receipt"]),
        ))
    return tuple(rows)


def _proved_parent_pair_occurrences(document):
    rows = [
        _occurrence(
            "proved_parent_family", "family",
            document["body"]["frozen_parent_family"]),
    ]
    rows.extend(_proved_parent_family_occurrences(document))
    return tuple(rows)


Z5_CATEGORY_V2_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "70fe61c69ac49b82401b1c0982214247dd5c994f4e098306dcb7ae8377e220a6")


@lru_cache(maxsize=1)
def _compile_z5_category_v2_profile_registry_unchecked():
    """Add the proved-parent replay and narrow matrix subject/pair profiles."""
    base = (
        CATEGORY_V2_REGISTRY.compile_category_v2_profile_registry_candidate())
    subject_schema = SURVIVOR.SUBJECT_SCHEMA
    subject_original = base._profiles[subject_schema]
    if subject_original.dependency_rules:
        _reject("Z5 matrix subject profile unexpectedly gained dependencies")
    subject_replacement = CLOSURE.ArtifactProfile(
        artifact_schema=subject_schema,
        media_type="application/json",
        byte_validation_profile="duplicate-key-rejecting-json-bytes@v1",
        identity_validation_profile=(
            "z5-matrix-complete-nf-exact-byte-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=lambda raw: MATRIX_PAIR.loads_matrix_presentation_artifact(
            raw, CATEGORY_V2_REGISTRY.MATRIX_SPEC_V3_SCHEMA),
        dependency_extractor=lambda _document: (),
    )

    pair_schema = CATEGORY_V2.PAIR_SCHEMA
    pair_original = base._profiles[pair_schema]
    pair_rules = []
    terminal_rule_count = 0
    for role, schemas in pair_original.dependency_rules:
        if role == "pair_terminal_evidence":
            schemas = tuple(sorted(set(schemas) | {
                MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
                PAIR.PAIR_SCHEMA,
            }))
            terminal_rule_count += 1
        pair_rules.append((role, schemas))
    if terminal_rule_count != 1:
        _reject("Z5 matrix pair profile lost its terminal-evidence role")
    pair_replacement = CLOSURE.ArtifactProfile(
        artifact_schema=pair_original.artifact_schema,
        media_type=pair_original.media_type,
        byte_validation_profile=pair_original.byte_validation_profile,
        identity_validation_profile=(
            "z5-proved-parent-category-v2-pair-content-address@candidate-v1"),
        dependency_extraction_profile=(
            pair_original.dependency_extraction_profile),
        dependency_rules=tuple(pair_rules),
        validator=pair_original.validator,
        dependency_extractor=pair_original.dependency_extractor,
    )
    replay_profile = CLOSURE.ArtifactProfile(
        artifact_schema=MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
        media_type="application/json",
        byte_validation_profile="duplicate-key-rejecting-json-bytes@v1",
        identity_validation_profile=(
            "matrix-proved-parent-pair-replay-exact-byte-content-address@"
            "candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=MATRIX_PAIR.loads_proved_parent_replay_receipt_artifact,
        dependency_extractor=lambda _document: (),
    )
    family_profile = CLOSURE.ArtifactProfile(
        artifact_schema=FAMILY.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "z5-frozen-proved-parent-family-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "z5-proved-parent-family-occurrences@candidate-v1"),
        dependency_rules=(
            ("proved_parent_subject", (SURVIVOR.SUBJECT_SCHEMA,)),
            ("proved_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
        ),
        validator=FAMILY.loads_exact_frozen_parent_family,
        dependency_extractor=_proved_parent_family_occurrences,
    )
    proved_pair_profile = CLOSURE.ArtifactProfile(
        artifact_schema=PAIR.PAIR_SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "z5-exact-proved-parent-pair-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "z5-exact-proved-parent-pair-occurrences@candidate-v1"),
        dependency_rules=(
            ("proved_parent_family", (FAMILY.SCHEMA,)),
            ("proved_parent_subject", (SURVIVOR.SUBJECT_SCHEMA,)),
            ("proved_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
        ),
        validator=PAIR.loads_exact_presentation_pair,
        dependency_extractor=_proved_parent_pair_occurrences,
    )
    replacements = {
        subject_schema: subject_replacement,
        pair_schema: pair_replacement,
    }
    profiles = tuple(
        replacements.get(schema, base._profiles[schema])
        for schema in sorted(base._profiles)) + (
            replay_profile, family_profile, proved_pair_profile)
    registry = CLOSURE.compile_candidate_profile_registry(profiles)
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    changed = {
        schema for schema in rows
        if rows[schema] != base_rows.get(schema)}
    if (
            len(rows) != CATEGORY_V2_REGISTRY.COMBINED_PROFILE_COUNT + 3 or
            set(rows) != set(base_rows) |
                {
                    MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
                    FAMILY.SCHEMA,
                    PAIR.PAIR_SCHEMA,
                } or
            changed != {
                subject_schema, pair_schema,
                MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
                FAMILY.SCHEMA, PAIR.PAIR_SCHEMA}):
        _reject("Z5 matrix handoff enlarged its profile-registry scope")
    return registry


def _z5_category_v2_profile_registry():
    registry = _compile_z5_category_v2_profile_registry_unchecked()
    if registry.document["registry_id"] != (
            Z5_CATEGORY_V2_PROFILE_REGISTRY_ID):
        _reject("Z5 matrix handoff profile registry differs from its binding")
    return registry


def _bound_raw(path, reference, label):
    raw = SURVIVOR._read_regular(path, label)
    try:
        observed = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            label + " has an invalid exact-byte reference") from exc
    if observed != reference:
        _reject(label + " bytes differ from the reopened archive reference")
    return raw


def _put_assignment(store, reference, raw, label):
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            label + " is not one exact artifact assignment") from exc
    if expected != reference:
        _reject(label + " bytes differ from their compact reference")
    prior = store.get(reference["artifact_id"])
    assignment = (reference, raw)
    if prior is not None and prior != assignment:
        _reject(label + " collides with unequal exact bytes")
    store[reference["artifact_id"]] = assignment


def _embedded_reference_map(value):
    """Collect compact references; the registered closure owns their roles."""
    found = {}

    def visit(item):
        if (
                isinstance(item, dict) and
                item.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA):
            try:
                CONTRACT._validate_artifact_reference(item)
            except (KeyError, TypeError, ValueError) as exc:
                raise SurvivorCategoryV2HandoffRejected(
                    "positive parent contains an invalid artifact reference"
                ) from exc
            prior = found.get(item["artifact_id"])
            if prior is not None and prior != item:
                _reject(
                    "positive parent repeats an artifact identity with "
                    "unequal references")
            found[item["artifact_id"]] = item
            return
        if isinstance(item, dict):
            for key in sorted(item):
                visit(item[key])
        elif isinstance(item, list):
            for child in item:
                visit(child)

    visit(value)
    return found


def _artifact_paths(output, document):
    paths = {}
    references = {}
    for row in document["body"]["artifact_index"]:
        reference = row["reference"]
        artifact_id = reference["artifact_id"]
        if artifact_id in paths:
            _reject("survivor pair artifact index repeats an identity")
        paths[artifact_id] = output.joinpath(*row["file"].split("/"))
        references[artifact_id] = reference
    return paths, references


def _reopen_terminal_materials(output_root):
    document = EQUIVALENCE.reopen_equivalence(output_root)
    body = document["body"]
    if (
            body["terminal_pair_decision"] is not True or
            body["matrix_pair_outcome"] not in {"EQUIVALENT", "DISTINCT"}):
        _reject("survivor pair archive has no terminal matrix decision")

    output = Path(output_root).absolute().resolve(strict=True)
    paths, references = _artifact_paths(output, document)

    pair_reference = body["exact_presentation_pair"]
    kernel_reference = body["matrix_pair_kernel"]
    try:
        pair_path = paths[pair_reference["artifact_id"]]
        kernel_path = paths[kernel_reference["artifact_id"]]
    except KeyError as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "survivor pair archive omitted a direct pair dependency") from exc
    if (
            references[pair_reference["artifact_id"]] != pair_reference or
            references[kernel_reference["artifact_id"]] != kernel_reference):
        _reject("survivor pair direct dependency reference changed")

    pair_raw = _bound_raw(
        pair_path, pair_reference, "exact presentation pair")
    try:
        pair = PAIR.loads_exact_presentation_pair(pair_raw)
    except (TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "persisted exact presentation pair is invalid") from exc
    if pair["body"]["categorical_profile"] != "fusion_category":
        _reject("Z5 survivor handoff left the fusion-category profile")
    family_reference = pair["body"]["frozen_parent_family"]
    try:
        family_path = paths[family_reference["artifact_id"]]
    except KeyError as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "proved-parent pair omitted its frozen family") from exc
    if references[family_reference["artifact_id"]] != family_reference:
        _reject("proved-parent pair changed its frozen-family reference")
    family_raw = _bound_raw(
        family_path, family_reference, "frozen proved-parent family")
    try:
        family = FAMILY.loads_exact_frozen_parent_family(family_raw)
    except (TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "persisted proved-parent family is invalid") from exc
    if (
            family["body"]["member_proposition_profile"] !=
                pair["body"]["member_proposition_profile"] or
            family["body"]["members"] != pair["body"]["members"]):
        _reject("proved-parent pair differs from its exact frozen family")

    source_by_id = {
        row["subject"]["artifact_id"]: row
        for row in body["source_verifications"]
    }
    ordered_members = pair["body"]["members"]
    ordered_ids = [
        row["subject"]["artifact_id"] for row in ordered_members]
    if (
            len(source_by_id) != 2 or len(ordered_ids) != 2 or
            set(source_by_id) != set(ordered_ids)):
        _reject("survivor pair and positive source endpoints differ")

    endpoints = []
    source_assignments = {}
    _put_assignment(
        source_assignments, family_reference, family_raw,
        "frozen proved-parent family")
    for member in ordered_members:
        subject = member["subject"]
        source = source_by_id[subject["artifact_id"]]
        parent_receipt = source["parent_receipt"]
        if (
                source["subject"] != subject or
                member["parent_receipt"] != parent_receipt):
            _reject("survivor pair endpoint changed its positive parent")
        try:
            subject_path = paths[subject["artifact_id"]]
            parent_path = paths[parent_receipt["artifact_id"]]
        except KeyError as exc:
            raise SurvivorCategoryV2HandoffRejected(
                "survivor pair endpoint closure is incomplete") from exc
        if (
                references[subject["artifact_id"]] != subject or
                references[parent_receipt["artifact_id"]] != parent_receipt):
            _reject("survivor pair endpoint reference changed")
        parent_raw = _bound_raw(
            parent_path, parent_receipt,
            "survivor endpoint positive parent receipt")
        endpoints.append({
            "presentation_path": subject_path,
            "presentation_reference": subject,
            "parent_receipt_reference": parent_receipt,
            "parent_receipt_raw": parent_raw,
        })
        _put_assignment(
            source_assignments, parent_receipt, parent_raw,
            "survivor endpoint positive parent receipt")
        try:
            parent_document = CONTRACT.loads_exact_document(parent_raw)
        except (TypeError, ValueError) as exc:
            raise SurvivorCategoryV2HandoffRejected(
                "survivor endpoint positive parent receipt is invalid"
            ) from exc
        for reference in _embedded_reference_map(parent_document).values():
            artifact_id = reference["artifact_id"]
            try:
                path = paths[artifact_id]
                indexed = references[artifact_id]
            except KeyError as exc:
                raise SurvivorCategoryV2HandoffRejected(
                    "survivor endpoint positive parent closure is incomplete"
                ) from exc
            if indexed != reference:
                _reject(
                    "survivor endpoint positive parent dependency changed")
            _put_assignment(
                source_assignments, reference,
                _bound_raw(
                    path, reference,
                    "survivor endpoint positive parent dependency"),
                "survivor endpoint positive parent dependency")

    kernel_raw = _bound_raw(
        kernel_path, kernel_reference, "matrix pair kernel")
    return {
        "document": document,
        "pair": pair,
        "pair_path": pair_path,
        "pair_reference": pair_reference,
        "pair_raw": pair_raw,
        "candidate": endpoints[0],
        "reference": endpoints[1],
        "kernel_raw": kernel_raw,
        "kernel_reference": kernel_reference,
        "source_artifact_assignments": tuple(
            source_assignments[key] for key in sorted(source_assignments)),
    }


def _mathematical_kernel_projection(pair, kernel_raw):
    try:
        kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "matrix pair kernel is not exact JSON") from exc
    if CI.canonical_bytes(kernel) != kernel_raw:
        _reject("matrix pair kernel is not canonical exact JSON")
    expected_parent_evidence = MATRIX_EXECUTOR._expected_parent_evidence(pair)
    evidence = kernel["evidence"]
    if any(
            evidence.get(key) != value
            for key, value in expected_parent_evidence.items()):
        _reject("matrix pair kernel lost its exact proved-parent provenance")
    projected = CI.loads_exact_json(CI.canonical_json(kernel))
    for key in expected_parent_evidence:
        projected["evidence"].pop(key)
    projection_raw = CI.canonical_bytes(projected)
    digest = hashlib.sha256(projection_raw).hexdigest()
    projection_reference = CONTRACT.artifact_reference(
        "matrix-pair-result-sha256-" + digest,
        MATRIX_PAIR.PAIR_RESULT_SCHEMA, projection_raw)
    return projection_reference, projection_raw


def adapt_reopened_terminal_pair(
        output_root, *, julia_bin, julia_project):
    """Fresh-replay one complete survivor pair into category-v2 candidate data."""
    materials = _reopen_terminal_materials(output_root)
    candidate = materials["candidate"]
    reference = materials["reference"]
    projection_reference, projection_raw = _mathematical_kernel_projection(
        materials["pair"], materials["kernel_raw"])
    with tempfile.TemporaryDirectory(
            prefix="autotqft-z5-category-v2-handoff-") as temporary:
        projection_path = Path(temporary) / "matrix-result.json"
        with open(projection_path, "xb") as handle:
            handle.write(projection_raw)
        observation = MATRIX_PAIR.observe_fresh_proved_parent_terminal_replay(
            candidate_path=str(candidate["presentation_path"]),
            candidate_reference=candidate["presentation_reference"],
            reference_path=str(reference["presentation_path"]),
            reference_reference=reference["presentation_reference"],
            profile="fusion_category",
            result_path=str(projection_path),
            result_reference=projection_reference,
            proved_parent_pair_path=str(materials["pair_path"]),
            proved_parent_pair_reference=materials["pair_reference"],
            julia_bin=julia_bin,
            julia_project=julia_project)
    adapted = (
        MATRIX_PAIR.adapt_proved_parent_terminal_observation_with_positive_parents(
            observation,
            candidate_parent_receipt_raw=candidate["parent_receipt_raw"],
            reference_parent_receipt_raw=reference["parent_receipt_raw"]))
    pair_body = adapted["pair_disposition"]["canonical_identity"]["payload"]
    archive_body = materials["document"]["body"]
    if pair_body["disposition"] != archive_body["matrix_pair_outcome"]:
        _reject("category-v2 pair disposition differs from its source archive")
    expected_local_validity = {
        endpoint["presentation_reference"]["artifact_id"]:
            endpoint["parent_receipt_reference"]
        for endpoint in (candidate, reference)
    }
    observed_local_validity = {
        subject["presentation"]["artifact_id"]:
            subject["local_validity_evidence"]
        for subject in pair_body["subjects"]
    }
    if observed_local_validity != expected_local_validity:
        _reject("category-v2 endpoints lost their positive parent bindings")
    adapted["source_matrix_pair_kernel"] = materials["kernel_reference"]
    source_assignments = {
        item[0]["artifact_id"]: item
        for item in materials["source_artifact_assignments"]}
    _put_assignment(
        source_assignments, materials["pair_reference"],
        materials["pair_raw"], "proved-parent exact presentation pair")
    adapted["source_artifact_assignments"] = tuple(
        source_assignments[key] for key in sorted(source_assignments))
    adapted["matrix_result_projection_assignment"] = (
        projection_reference, projection_raw)
    adapted["projection_grants_additional_authority"] = False
    return adapted


def _category_v2_assignment(document, reference_builder):
    raw = CI.canonical_bytes(document)
    reference = reference_builder(document)
    return reference, raw


def build_terminal_partition_closure(adapted_pairs, classes):
    """Close terminal pair handoffs as one existing category-v2 partition."""
    try:
        adapted_values = list(adapted_pairs)
    except TypeError as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal pair handoffs are not iterable") from exc
    if not adapted_values:
        _reject("terminal partition requires at least one pair handoff")

    assignments = {}
    pair_documents = []
    subjects = {}
    for index, adapted in enumerate(adapted_values):
        if not isinstance(adapted, dict):
            _reject("terminal pair handoff changed its result envelope")
        try:
            pair = adapted["pair_disposition"]
            source_assignments = adapted["source_artifact_assignments"]
            replay_assignment = adapted["replay_receipt_assignment"]
            projection_assignment = adapted[
                "matrix_result_projection_assignment"]
        except KeyError as exc:
            raise SurvivorCategoryV2HandoffRejected(
                "terminal pair handoff lacks its exact closure assignments"
            ) from exc
        CATEGORY_V2.validate_pair_disposition(pair)
        body = pair["canonical_identity"]["payload"]
        if body["disposition"] not in {"EQUIVALENT", "DISTINCT"}:
            _reject("terminal partition received a nonterminal pair")
        pair_documents.append(pair)
        for subject in body["subjects"]:
            key = subject["subject_key"]
            prior = subjects.get(key)
            if prior is not None and prior != subject:
                _reject(
                    "one partition subject changed across terminal pairs")
            subjects[key] = subject
        for reference, raw in (
                *source_assignments, replay_assignment,
                projection_assignment):
            _put_assignment(
                assignments, reference, raw,
                "terminal pair closure artifact %d" % index)
        pair_reference, pair_raw = _category_v2_assignment(
            pair, CATEGORY_V2.pair_disposition_reference)
        _put_assignment(
            assignments, pair_reference, pair_raw,
            "terminal category-v2 pair disposition")

    pair_documents.sort(
        key=lambda row: CATEGORY_V2.pair_disposition_reference(row)[
            "artifact_id"])
    scope = CATEGORY_V2.build_selected_scope(tuple(subjects.values()))
    partition = CATEGORY_V2.build_partition(
        scope, classes, tuple(pair_documents))
    pair_by_id = {
        CATEGORY_V2.pair_disposition_reference(pair)["artifact_id"]: pair
        for pair in pair_documents}
    ordered_pairs = tuple(
        pair_by_id[row["pair_disposition"]["artifact_id"]]
        for row in partition["canonical_identity"]["payload"]["pair_proofs"])
    scope_reference, scope_raw = _category_v2_assignment(
        scope, CATEGORY_V2.selected_scope_reference)
    partition_reference, partition_raw = _category_v2_assignment(
        partition, CATEGORY_V2.partition_reference)
    _put_assignment(
        assignments, scope_reference, scope_raw,
        "terminal category-v2 selected scope")
    _put_assignment(
        assignments, partition_reference, partition_raw,
        "terminal category-v2 partition")

    registry = _z5_category_v2_profile_registry()
    try:
        resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
            (partition_reference,), tuple(assignments.values()), registry)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            registry)
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition closure did not resolve") from exc
    if (
            fresh.manifest_id != resolved.manifest_id or
            fresh.root_ids != (partition_reference["artifact_id"],) or
            fresh.artifact_ids != resolved.artifact_ids):
        _reject("fresh terminal partition closure replay changed")
    return {
        "selected_scope": scope,
        "partition": partition,
        "pair_dispositions": ordered_pairs,
        "resolved_closure": fresh,
        "profile_registry": registry,
        "scientific_authority": False,
        "category_identity_authority": False,
        "census_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _reopen_partition_closure(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("terminal partition archive did not reopen as one closure")
    if len(resolved.root_ids) != 1:
        _reject("terminal partition archive changed its root count")
    partition = CATEGORY_V2.loads_partition(
        resolved.artifact_bytes(resolved.root_ids[0]))
    partition_body = partition["canonical_identity"]["payload"]
    scope_reference = partition_body["selected_scope"]
    if resolved.artifact_reference(
            scope_reference["artifact_id"]) != scope_reference:
        _reject("terminal partition archive changed its selected scope")
    scope = CATEGORY_V2.loads_selected_scope(
        resolved.artifact_bytes(scope_reference["artifact_id"]))
    pairs = []
    for proof in partition_body["pair_proofs"]:
        reference = proof["pair_disposition"]
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            _reject("terminal partition archive changed one pair proof")
        pairs.append(CATEGORY_V2.loads_pair_disposition(
            resolved.artifact_bytes(reference["artifact_id"])))
    CATEGORY_V2.validate_partition_with_dependencies(
        partition, scope, tuple(pairs))
    return {
        "selected_scope": scope,
        "partition": partition,
        "pair_dispositions": tuple(pairs),
        "resolved_closure": resolved,
        "scientific_authority": False,
        "category_identity_authority": False,
        "census_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def archive_terminal_partition_closure(
        adapted_pairs, classes, output_directory):
    """Persist a terminal finite partition through the common archive."""
    built = build_terminal_partition_closure(adapted_pairs, classes)
    output = Path(output_directory).absolute()
    if (
            output.exists() or output.is_symlink() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("terminal partition output must be one fresh local directory")
    session = ARCHIVE.open_archive_session(built["profile_registry"])
    try:
        result = session.archive(built["resolved_closure"], str(output))
        reopened = session.load(str(output), result["manifest_id"])
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition archive failed") from exc
    replay = _reopen_partition_closure(reopened)
    if (
            replay["selected_scope"] != built["selected_scope"] or
            replay["partition"] != built["partition"] or
            replay["pair_dispositions"] != built["pair_dispositions"]):
        _reject("persisted terminal category-v2 partition changed")
    replay["archive_result"] = result
    return replay


def reopen_terminal_partition_archive(output_directory, manifest_id):
    """Publicly reopen one persisted terminal partition without category algebra."""
    registry = _z5_category_v2_profile_registry()
    session = ARCHIVE.open_archive_session(registry)
    try:
        resolved = session.load(
            str(Path(output_directory).absolute()), manifest_id)
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition archive did not reopen") from exc
    return _reopen_partition_closure(resolved)
