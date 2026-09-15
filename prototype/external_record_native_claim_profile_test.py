"""Focused adversarial controls for the ADR 0031 D2 proposal surface."""

import copy

import jsonschema

from autotqft.evidence import exact_json as CI
import external_record_native_claim_profile as NATIVE


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid native claim profile accepted: " + label)


def _artifact(label, schema="synthetic-external-evidence@v1"):
    raw = CI.canonical_bytes({"schema": schema, "label": label})
    return NATIVE.artifact_reference(schema, raw), raw


def _source_field_occurrence_union(items):
    return sorted({
        key
        for item in items
        for key in item["source_field_occurrence_keys"]
    })


def _fixture():
    bytes_by_id = {}

    def add(label, schema):
        reference, raw = _artifact(label, schema)
        bytes_by_id[reference["artifact_id"]] = raw
        return reference

    source_snapshot = add(
        "pinned AnyonWiki tree", "external-source-snapshot@v1")
    source_record = add(
        "source-local record FR_control", "source-local-record@v1")
    source_occurrence = NATIVE.build_source_occurrence(
        "anyonwiki", "anyonwiki:record:FR_control",
        NATIVE.build_source_locator(
            "SOURCE_RELATIVE_POSIX_PATH", "data/FR_control"),
        source_snapshot, source_record)
    bindings = {
        "parse_envelope": add(
            "lossless parsed field envelope", "source-parse-envelope@v1"),
        "source_schema": add(
            "source schema rules", "source-schema-profile@v1"),
        "source_adapter": add(
            "adapter declaring deterministic operation",
            "source-adapter-implementation@v1"),
        "semantic_profile": add(
            "source semantic interpretation", "source-semantic-profile@v1"),
    }

    raw_payloads = {}
    for key, label in (
            ("rank", "raw rank token"),
            ("central_charge", "raw central-charge token"),
            ("weights", "raw malformed weights token"),
            ("title", "raw descriptive title")):
        reference = add(label, "source-raw-field@v1")
        raw_payloads[key] = reference

    raw_fields = [
        NATIVE.build_raw_field(
            source_occurrence, bindings, "field:central_charge",
            "raw-item:record",
            NATIVE.build_field_locator(
                "json-pointer@v1", "/central_charge"),
            raw_payloads["central_charge"]),
        NATIVE.build_raw_field(
            source_occurrence, bindings, "field:rank", "raw-item:record",
            NATIVE.build_field_locator("json-pointer@v1", "/rank"),
            raw_payloads["rank"]),
        NATIVE.build_raw_field(
            source_occurrence, bindings, "field:title", "raw-item:listing",
            NATIVE.build_field_locator(
                "source-specific-logical-key@v1", "listing/title"),
            raw_payloads["title"]),
        NATIVE.build_raw_field(
            source_occurrence, bindings, "field:weights", "raw-item:record",
            NATIVE.build_field_locator("json-pointer@v1", "/weights"),
            raw_payloads["weights"]),
    ]
    raw_by_key = {
        row["source_field_occurrence_key"]: row for row in raw_fields}

    exact_rank_payload = add(
        "parsed exact rank assertion", "source-assertion-payload@v1")
    finite_charge_payload = add(
        "finite precision central charge assertion",
        "source-assertion-payload@v1")

    declared_convention = NATIVE.explicit_profiles(
        "DECLARED", ["source-native-convention@v1"])
    not_applicable = NATIVE.explicit_profiles("NOT_APPLICABLE")
    items = [
        NATIVE.build_assertion_item(
            source_occurrence, bindings, "assertion:central_charge",
            ["field:central_charge"],
            [raw_by_key["field:central_charge"]["raw_field_id"]],
            assertion_profile="central-charge-mod-8-assertion@v1",
            assertion_payload=finite_charge_payload,
            subject_level="modular-data-record@v1",
            source_subject_key="anyonwiki:FR_control",
            epistemic_qualifier="source-explicit-assertion@v1",
            conventions=declared_convention,
            units=NATIVE.explicit_profiles(
                "DECLARED", ["central-charge-mod-8@v1"]),
            coordinate_ordering=not_applicable,
            comparison_mode="PRECISION_CERTIFIED_AGREEMENT_REQUIRED"),
        NATIVE.build_assertion_item(
            source_occurrence, bindings, "assertion:rank", ["field:rank"],
            [raw_by_key["field:rank"]["raw_field_id"]],
            assertion_profile="rank-assertion@v1",
            assertion_payload=exact_rank_payload,
            subject_level="based-ring@v1",
            source_subject_key="anyonwiki:FR_control",
            epistemic_qualifier="source-explicit-assertion@v1",
            conventions=declared_convention,
            units=not_applicable,
            coordinate_ordering=not_applicable,
            comparison_mode="EXACT_EQUALITY_REQUIRED"),
        NATIVE.build_non_assertion_item(
            source_occurrence, bindings, "absence:s_matrix",
            "SOURCE_FIELD_ABSENT",
            ["field:s_matrix"], [],
            detail_profile="authenticated-source-field-absence@v1"),
        NATIVE.build_non_assertion_item(
            source_occurrence, bindings,
            "integrity:central_charge-documentation",
            "SOURCE_INTEGRITY_RESIDUAL",
            ["field:central_charge-documentation"], [],
            detail_profile="numeric-semantics-integrity-residual@v1",
            evidence_artifacts=[bindings["parse_envelope"]]),
        NATIVE.build_non_assertion_item(
            source_occurrence, bindings, "locator:detail_page",
            "SOURCE_LOCATOR_UNAVAILABLE",
            ["locator:detail_page"], [],
            detail_profile="authenticated-source-locator-unavailable@v1",
            evidence_artifacts=[source_occurrence["source_snapshot"]]),
        NATIVE.build_non_assertion_item(
            source_occurrence, bindings, "metadata:title",
            "SOURCE_METADATA_NONASSERTION",
            ["field:title"],
            [raw_by_key["field:title"]["raw_field_id"]],
            detail_profile="descriptive-metadata-not-scientific-assertion@v1"),
        NATIVE.build_non_assertion_item(
            source_occurrence, bindings, "parse:weights",
            "SOURCE_PARSE_UNRESOLVED",
            ["field:weights"],
            [raw_by_key["field:weights"]["raw_field_id"]],
            detail_profile="exact-source-parse-unresolved@v1",
            evidence_artifacts=[bindings["parse_envelope"]]),
    ]
    profile = NATIVE.build_profile(
        source_occurrence=source_occurrence,
        bindings=bindings,
        raw_fields=raw_fields,
        items=items,
        adapter_declared_native_item_keys=sorted(
            item["native_item_key"] for item in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            field["source_field_occurrence_key"] for field in raw_fields),
        adapter_declared_source_field_occurrence_keys=(
            _source_field_occurrence_union(items)))
    return (
        profile, source_occurrence, bindings, raw_fields, items, bytes_by_id)


def _remint_profile(document):
    document["profile_id"] = (
        "external-record-native-claim-profile-sha256-" +
        NATIVE._domain_digest(
            NATIVE._PROFILE_PROTOCOL, document["body"]))
    return document


def _remint_item(item):
    fields = set(item) - {"item_id"}
    body = {key: item[key] for key in fields}
    item["item_id"] = "external-native-profile-item-sha256-" + (
        NATIVE._domain_digest(NATIVE._ITEM_PROTOCOL, body))
    return item


def _remint_source_occurrence(occurrence):
    fields = set(occurrence) - {"source_occurrence_id"}
    body = {key: occurrence[key] for key in fields}
    occurrence["source_occurrence_id"] = (
        "external-source-occurrence-sha256-" + NATIVE._domain_digest(
            NATIVE._SOURCE_OCCURRENCE_PROTOCOL, body))
    return occurrence


def _remint_entire_binding_closure(document):
    """Adversarially remint every ID without calling occurrence validation."""
    body = document["body"]
    occurrence = body["source_occurrence"]
    exact_bindings = {
        role: copy.deepcopy(body["bindings"][role])
        for role in NATIVE._BINDING_ROLES
    }
    closure = NATIVE._domain_digest(NATIVE._BINDING_PROTOCOL, {
        "source_occurrence": copy.deepcopy(occurrence),
        "interpretation_bindings": exact_bindings,
    })
    reminted_raw_ids = {}
    for raw_field in body["raw_fields"]:
        prior_id = raw_field["raw_field_id"]
        raw_field["binding_digest"] = closure
        fields = set(raw_field) - {"raw_field_id"}
        raw_field["raw_field_id"] = (
            "external-native-raw-field-sha256-" + NATIVE._domain_digest(
                NATIVE._RAW_FIELD_PROTOCOL,
                {key: raw_field[key] for key in fields}))
        reminted_raw_ids[prior_id] = raw_field["raw_field_id"]
    for item in body["items"]:
        item["binding_digest"] = closure
        item["raw_field_ids"] = sorted(
            reminted_raw_ids[raw_field_id]
            for raw_field_id in item["raw_field_ids"])
        _remint_item(item)
    prior = body["item_accounting"]
    body["item_accounting"] = NATIVE._accounting(
        closure, body["raw_fields"], body["items"],
        prior["adapter_declared_native_item_keys"],
        prior["adapter_declared_raw_field_occurrence_keys"],
        prior["adapter_declared_source_field_occurrence_keys"])
    return _remint_profile(document)


def _refresh_accounting(document):
    body = document["body"]
    prior = body["item_accounting"]
    body["item_accounting"] = NATIVE._accounting(
        NATIVE.binding_digest(body["source_occurrence"], body["bindings"]),
        body["raw_fields"], body["items"],
        prior["adapter_declared_native_item_keys"],
        prior["adapter_declared_raw_field_occurrence_keys"],
        prior["adapter_declared_source_field_occurrence_keys"])
    return document


def _mutated_profile(profile, mutation, *, refresh_accounting=False):
    changed = copy.deepcopy(profile)
    mutation(changed)
    if refresh_accounting:
        _refresh_accounting(changed)
    return _remint_profile(changed)


def main():
    (
        profile, source_occurrence, bindings, raw_fields, items,
        bytes_by_id,
    ) = _fixture()
    NATIVE.validate_profile(profile)
    NATIVE.validate_artifact_closure(profile, bytes_by_id)

    raw = CI.canonical_bytes(profile)
    assert NATIVE.loads_exact_profile(raw) == profile
    assert NATIVE.loads_exact_profile(raw)["profile_id"] == profile["profile_id"]
    body = profile["body"]
    assert body["adapter_declarations"] == {
        "declaration_state": (
            "ADAPTER_DECLARED_PENDING_INDEPENDENT_SOURCE_REPLAY"),
        "deterministic_operation_declared": True,
        "source_derived_only_declared": True,
        "product_blind_operation_declared": True,
        "product_artifacts_observed_declared": False,
        "candidate_matches_observed_declared": False,
        "post_product_profile_selection_declared": False,
        "validation_derived_values_relabelled_as_source_declared": False,
    }
    assert all(value is False for value in body["claim_boundaries"].values())
    assert body["item_accounting"]["expected_item_count"] == 7
    assert body["item_accounting"]["assertion_item_count"] == 2
    assert body["item_accounting"]["non_assertion_item_count"] == 5
    assert body["item_accounting"]["raw_field_count"] == 4
    assert body["item_accounting"][
        "adapter_declared_source_field_occurrence_keys"] == (
            _source_field_occurrence_union(body["items"]))
    assert body["item_accounting"]["declaration_state"] == (
        "ADAPTER_DECLARED_PENDING_INDEPENDENT_SOURCE_REPLAY")
    assert body["source_occurrence"] == source_occurrence
    assert body["source_occurrence"]["locator"] == {
        "locator_kind": "SOURCE_RELATIVE_POSIX_PATH",
        "value": "data/FR_control",
    }

    # All three portable source-locator forms and both registered field
    # locator profiles are explicit; machine paths, traversal, embedded
    # credentials, backslashes, and profile/value mismatches fail closed.
    assert NATIVE.build_source_locator(
        "PUBLIC_HTTPS_URL", "https://example.org/records/FR_control")
    assert NATIVE.build_source_locator(
        "SOURCE_LOCAL_LOGICAL_KEY", "record/FR_control")
    assert NATIVE.build_field_locator("json-pointer@v1", "/rank")
    assert NATIVE.build_field_locator(
        "source-specific-logical-key@v1", "listing/title")
    for invalid_kind, invalid_value in (
            ("SOURCE_RELATIVE_POSIX_PATH", "/private/record.json"),
            ("SOURCE_RELATIVE_POSIX_PATH", "data/../record.json"),
            ("SOURCE_RELATIVE_POSIX_PATH", "C:\\records\\record.json"),
            ("SOURCE_LOCAL_LOGICAL_KEY", "record\\FR_control"),
            ("PUBLIC_HTTPS_URL",
             "https://reader:secret@example.org/records/FR_control")):
        rejects(
            lambda invalid_kind=invalid_kind,
            invalid_value=invalid_value: NATIVE.build_source_locator(
                invalid_kind, invalid_value),
            "nonportable typed source locator")
    rejects(
        lambda: NATIVE.build_field_locator(
            "json-pointer@v1", "record/rank"),
        "field locator/profile mismatch")
    rejects(
        lambda: NATIVE.build_field_locator(
            "source-specific-logical-key@v1", "/record/rank"),
        "absolute logical field locator")
    rejects(
        lambda: NATIVE.build_field_locator("json-pointer@v1", "/rank~2raw"),
        "invalid JSON Pointer escape")

    # A source-local occurrence ID is a source-namespaced logical identifier,
    # never a second locator, filesystem path, URI, or credential carrier.
    for invalid_occurrence_id in (
            "/var/data/FR_control",
            "C:\\records\\FR_control",
            "C:/records/FR_control",
            "anyonwiki:record:../FR_control",
            "https://example.org/records/FR_control",
            "anyonwiki:https://example.org/records/FR_control",
            "anyonwiki:reader:secret@example.org",
            "anyonwiki:record?token=placeholder",
            "kac:record:FR_control"):
        rejects(
            lambda invalid_occurrence_id=invalid_occurrence_id:
            NATIVE.build_source_occurrence(
                "anyonwiki", invalid_occurrence_id,
                source_occurrence["locator"],
                source_occurrence["source_snapshot"],
                source_occurrence["source_record"]),
            "source-local occurrence ID disguised as locator or URI")

    # Even an attacker who bypasses the builder and remints the occurrence,
    # every nested raw/item binding, accounting, and outer profile cannot make
    # a machine-path occurrence ID valid.
    def fully_reminted_occurrence_id_masquerade():
        changed = copy.deepcopy(profile)
        occurrence = changed["body"]["source_occurrence"]
        occurrence["source_local_occurrence_id"] = (
            "anyonwiki:record:../FR_control")
        _remint_source_occurrence(occurrence)
        return _remint_entire_binding_closure(changed)

    rejects(
        lambda: NATIVE.validate_profile(
            fully_reminted_occurrence_id_masquerade()),
        "fully reminted machine-path occurrence ID")

    assertions = {
        row["native_item_key"]: row["assertion"]
        for row in body["items"]
        if row["item_kind"] == "SCIENTIFIC_ASSERTION"}
    assert assertions["assertion:rank"]["comparison_mode"] == (
        "EXACT_EQUALITY_REQUIRED")
    assert assertions["assertion:central_charge"]["comparison_mode"] == (
        "PRECISION_CERTIFIED_AGREEMENT_REQUIRED")
    for assertion in assertions.values():
        assert set(assertion) == {
            "assertion_profile", "assertion_payload", "subject",
            "epistemic_qualifier", "conventions", "units",
            "coordinate_ordering", "comparison_mode",
        }

    # Exact artifact closure is complete: missing, extra, or changed bytes fail.
    missing = dict(bytes_by_id)
    missing.pop(next(iter(missing)))
    rejects(
        lambda: NATIVE.validate_artifact_closure(profile, missing),
        "missing artifact bytes")
    extra = dict(bytes_by_id)
    extra["external-native-artifact-sha256-" + "0" * 64] = b"extra"
    rejects(
        lambda: NATIVE.validate_artifact_closure(profile, extra),
        "unreferenced artifact bytes")
    changed = dict(bytes_by_id)
    first = next(iter(changed))
    changed[first] += b"\n"
    rejects(
        lambda: NATIVE.validate_artifact_closure(profile, changed),
        "mutated artifact bytes")

    # Duplicate and omitted logical items fail even after the outer profile is
    # reminted; adapter declarations and partitions are not advisory counts.
    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile,
            lambda document: document["body"]["items"].append(
                copy.deepcopy(document["body"]["items"][0])))),
        "duplicate native item")
    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile,
            lambda document: document["body"]["items"].pop())),
        "omitted native item with stale inventory")
    rejects(
        lambda: NATIVE.build_profile(
            source_occurrence=source_occurrence,
            bindings=bindings,
            raw_fields=raw_fields,
            items=items[:-1],
            adapter_declared_native_item_keys=sorted(
                item["native_item_key"] for item in items),
            adapter_declared_raw_field_occurrence_keys=sorted(
                field["source_field_occurrence_key"]
                for field in raw_fields),
            adapter_declared_source_field_occurrence_keys=(
                _source_field_occurrence_union(items))),
        "omitted native item against adapter declaration")

    # Two different content IDs cannot alias one semantic inventory key.
    def alias_item(document):
        items = document["body"]["items"]
        items[1]["native_item_key"] = items[0]["native_item_key"]
        _remint_item(items[1])
        items.sort(key=lambda row: row["native_item_key"])

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, alias_item, refresh_accounting=True)),
        "two item identities aliased to one native key")

    def renamed_semantic_alias(document):
        alias = copy.deepcopy(document["body"]["items"][0])
        alias["native_item_key"] += ":renamed-alias"
        _remint_item(alias)
        document["body"]["items"].append(alias)
        document["body"]["item_accounting"][
            "adapter_declared_native_item_keys"].append(
                alias["native_item_key"])
        document["body"]["item_accounting"][
            "adapter_declared_native_item_keys"].sort()
        document["body"]["items"].sort(
            key=lambda row: row["native_item_key"])

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, renamed_semantic_alias, refresh_accounting=True)),
        "one semantic item hidden behind a second native key")

    # Distinct required interpretation roles cannot alias one artifact.
    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile,
            lambda document: document["body"]["bindings"].__setitem__(
                "semantic_profile",
                copy.deepcopy(document["body"]["bindings"]["source_adapter"])))),
        "semantic profile aliased to adapter implementation")

    # Mutating a bound interpretation profile and reminting only the outer
    # identity leaves every item/raw-field closure digest stale.
    replacement_semantic, _replacement_raw = _artifact(
        "mutated semantic profile", "source-semantic-profile@v2")
    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile,
            lambda document: document["body"]["bindings"].__setitem__(
                "semantic_profile", replacement_semantic))),
        "profile-mutated accounting closure")

    # Source identity is one content-derived occurrence binding.  Replacing
    # the exact source record and reminting both the occurrence and outer
    # profile cannot preserve raw-field/item binding digests.
    replacement_record, _replacement_record_raw = _artifact(
        "replacement source record", "source-local-record@v1")

    def replace_and_remint_source_occurrence(document):
        occurrence = document["body"]["source_occurrence"]
        occurrence["source_record"] = replacement_record
        _remint_source_occurrence(occurrence)

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, replace_and_remint_source_occurrence,
            refresh_accounting=True)),
        "source occurrence replaced and outer/accounting identities reminted")

    def relocate_and_remint_source_occurrence(document):
        occurrence = document["body"]["source_occurrence"]
        occurrence["locator"] = NATIVE.build_source_locator(
            "SOURCE_RELATIVE_POSIX_PATH", "data/FR_control_relocated")
        _remint_source_occurrence(occurrence)

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, relocate_and_remint_source_occurrence,
            refresh_accounting=True)),
        "source locator replaced and occurrence/accounting reminted")

    # A semantic assertion mutation cannot be hidden behind a freshly minted
    # outer profile while retaining the old content-derived item identity.
    def undocumented_tolerance(document):
        assertion = next(
            row for row in document["body"]["items"]
            if row["native_item_key"] == "assertion:rank")
        assertion["assertion"]["comparison_mode"] = "FLOAT_TOLERANCE"
        _remint_item(assertion)
        document["body"]["items"].sort(
            key=lambda row: row["native_item_key"])

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, undocumented_tolerance, refresh_accounting=True)),
        "undocumented numeric tolerance")

    # An authenticated field absence cannot acquire present raw bytes.
    def absence_with_raw_field(document):
        absent = next(
            row for row in document["body"]["items"]
            if row["item_kind"] == "SOURCE_FIELD_ABSENT")
        raw_field = document["body"]["raw_fields"][0]
        absent["raw_field_ids"] = [raw_field["raw_field_id"]]
        absent["source_field_occurrence_keys"] = [
            raw_field["source_field_occurrence_key"]]
        _remint_item(absent)

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, absence_with_raw_field, refresh_accounting=True)),
        "source-field absence relabelled as present data")

    # Every currently registered non-assertion kind has an explicit raw-field
    # policy.  This table is deliberately exhaustive: a future kind cannot
    # enter the accepted set without adding a corresponding adversarial case.
    raw_free_cases = {
        "SOURCE_FIELD_ABSENT": {
            "keys": ["field:absent"],
            "evidence": [],
        },
        "SOURCE_NOT_REQUESTED": {
            "keys": ["field:not-requested"],
            "evidence": [],
        },
        "SOURCE_PARSE_UNRESOLVED": {
            "keys": ["field:parse-left", "field:parse-right"],
            "evidence": [bindings["parse_envelope"]],
        },
        "SOURCE_LOCATOR_UNAVAILABLE": {
            "keys": ["locator:unavailable"],
            "evidence": [source_occurrence["source_snapshot"]],
        },
        "SOURCE_INTEGRITY_RESIDUAL": {
            "keys": ["field:integrity-left", "field:integrity-right"],
            "evidence": [bindings["parse_envelope"]],
        },
    }
    registered_rules = NATIVE._NON_ASSERTION_KIND_RULES
    required_raw_kinds = {
        "SOURCE_SEMANTICS_UNRESOLVED",
        "SOURCE_METADATA_NONASSERTION",
    }
    assert set(registered_rules) == set(raw_free_cases) | required_raw_kinds
    assert {
        kind for kind, rule in registered_rules.items()
        if rule["raw_field_policy"] != NATIVE._RAW_FIELDS_REQUIRED
    } == set(raw_free_cases)

    # Both required-raw kinds describe present source content.  Neither can be
    # fabricated without binding the exact raw field.
    for kind in sorted(required_raw_kinds):
        rejects(
            lambda kind=kind: NATIVE.build_non_assertion_item(
                source_occurrence, bindings,
                "raw-free:" + kind.lower(), kind,
                ["field:present-content"], [],
                detail_profile="raw-free-kind-control@v1"),
            "raw-free required-raw kind " + kind)

    raw_by_key = {
        field["source_field_occurrence_key"]: field
        for field in raw_fields
    }
    semantics_item = NATIVE.build_non_assertion_item(
        source_occurrence, bindings, "semantics:displayed-token",
        "SOURCE_SEMANTICS_UNRESOLVED", ["field:title"],
        [raw_by_key["field:title"]["raw_field_id"]],
        detail_profile="displayed-token-semantics-unresolved@v1")
    semantics_profile = NATIVE.build_profile(
        source_occurrence=source_occurrence, bindings=bindings,
        raw_fields=[raw_by_key["field:title"]], items=[semantics_item],
        adapter_declared_native_item_keys=[
            semantics_item["native_item_key"]],
        adapter_declared_raw_field_occurrence_keys=["field:title"],
        adapter_declared_source_field_occurrence_keys=["field:title"])
    NATIVE.validate_profile(semantics_profile)

    def raw_free_profile(kind, case):
        item = NATIVE.build_non_assertion_item(
            source_occurrence, bindings, "raw-free:" + kind.lower(), kind,
            case["keys"], [],
            detail_profile="raw-free-kind-control@v1",
            evidence_artifacts=case["evidence"])
        return NATIVE.build_profile(
            source_occurrence=source_occurrence,
            bindings=bindings,
            raw_fields=[],
            items=[item],
            adapter_declared_native_item_keys=[item["native_item_key"]],
            adapter_declared_raw_field_occurrence_keys=[],
            adapter_declared_source_field_occurrence_keys=case["keys"])

    def append_undeclared_occurrence_with_fresh_envelopes(document):
        """Refresh every envelope except the deliberately stale universe."""
        body = document["body"]
        prior_declared_source_keys = body["item_accounting"][
            "adapter_declared_source_field_occurrence_keys"]
        item = body["items"][0]
        item["source_field_occurrence_keys"].append(
            "field:invented-extra-occurrence")
        item["source_field_occurrence_keys"].sort()
        _remint_item(item)
        accounting = body["item_accounting"]
        body["item_accounting"] = NATIVE._accounting(
            NATIVE.binding_digest(
                body["source_occurrence"], body["bindings"]),
            body["raw_fields"], body["items"],
            accounting["adapter_declared_native_item_keys"],
            accounting["adapter_declared_raw_field_occurrence_keys"],
            _source_field_occurrence_union(body["items"]))
        body["item_accounting"][
            "adapter_declared_source_field_occurrence_keys"] = (
                prior_declared_source_keys)
        return _remint_profile(document)

    for kind, case in raw_free_cases.items():
        candidate = raw_free_profile(kind, case)
        NATIVE.validate_profile(candidate)
        candidate_body = candidate["body"]
        assert candidate_body["items"][0]["raw_field_ids"] == []
        assert candidate_body["item_accounting"][
            "adapter_declared_source_field_occurrence_keys"] == case["keys"]

        # An item-local arbitrary occurrence cannot be hidden by refreshing its
        # item ID, every accounting partition, and the outer profile ID while
        # retaining the adapter's declared occurrence universe.
        rejects(
            lambda candidate=candidate: NATIVE.validate_profile(
                append_undeclared_occurrence_with_fresh_envelopes(
                    copy.deepcopy(candidate))),
            "undeclared raw-free occurrence expansion: " + kind)

        # Multi-occurrence raw-free items are not truncated to exact-one.  If
        # the adapter explicitly expands its complete declared universe, the
        # object remains only a proposal pending independent source replay.
        expanded = copy.deepcopy(candidate)
        expanded_item = expanded["body"]["items"][0]
        expanded_item["source_field_occurrence_keys"].append(
            "field:explicitly-declared-extra-occurrence")
        expanded_item["source_field_occurrence_keys"].sort()
        _remint_item(expanded_item)
        expanded["body"]["item_accounting"][
            "adapter_declared_source_field_occurrence_keys"] = (
                _source_field_occurrence_union(expanded["body"]["items"]))
        _refresh_accounting(expanded)
        _remint_profile(expanded)
        NATIVE.validate_profile(expanded)
        assert expanded["body"]["profile_state"] == (
            "SOURCE_ADAPTER_PROPOSAL_PENDING_INDEPENDENT_SOURCE_REPLAY")
        assert expanded["body"]["claim_boundaries"][
            "adapter_inventory_completeness_authority"] is False

    # Reproduce the original adjacent-branch attack exactly: turn the
    # evidence-backed parse residual into a raw-free item, remove its raw field
    # and raw-field declaration, add an arbitrary occurrence, and refresh all
    # content identities and accounting partitions.  The independent complete
    # source-occurrence declaration still catches the hidden extra key.
    def raw_backed_parse_to_undeclared_raw_free(document):
        body = document["body"]
        accounting = body["item_accounting"]
        prior_declared_source_keys = accounting[
            "adapter_declared_source_field_occurrence_keys"]
        parse_item = next(
            row for row in body["items"]
            if row["native_item_key"] == "parse:weights")
        removed_raw_id = parse_item["raw_field_ids"][0]
        removed_raw_key = next(
            row["source_field_occurrence_key"]
            for row in body["raw_fields"]
            if row["raw_field_id"] == removed_raw_id)
        body["raw_fields"] = [
            row for row in body["raw_fields"]
            if row["raw_field_id"] != removed_raw_id]
        parse_item["raw_field_ids"] = []
        parse_item["source_field_occurrence_keys"].append(
            "field:arbitrary-parse-occurrence")
        parse_item["source_field_occurrence_keys"].sort()
        _remint_item(parse_item)
        declared_raw_keys = list(
            accounting["adapter_declared_raw_field_occurrence_keys"])
        declared_raw_keys.remove(removed_raw_key)
        body["item_accounting"] = NATIVE._accounting(
            NATIVE.binding_digest(
                body["source_occurrence"], body["bindings"]),
            body["raw_fields"], body["items"],
            accounting["adapter_declared_native_item_keys"],
            declared_raw_keys,
            _source_field_occurrence_union(body["items"]))
        body["item_accounting"][
            "adapter_declared_source_field_occurrence_keys"] = (
                prior_declared_source_keys)
        return _remint_profile(document)

    rejects(
        lambda: NATIVE.validate_profile(
            raw_backed_parse_to_undeclared_raw_free(copy.deepcopy(profile))),
        "raw-backed parse converted to undeclared raw-free occurrence union")

    # Equality is bidirectional: a declaration cannot contain a source-field
    # occurrence that no item accounts for.
    def append_unaccounted_declared_occurrence(document):
        accounting = document["body"]["item_accounting"]
        accounting["adapter_declared_source_field_occurrence_keys"].append(
            "field:declared-but-unaccounted")
        accounting["adapter_declared_source_field_occurrence_keys"].sort()

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, append_unaccounted_declared_occurrence)),
        "adapter source occurrence declaration has an unaccounted key")

    # Every raw-backed item uses exactly the occurrence-key projection of its
    # referenced raw fields.  Adding an unbound key to an assertion, metadata
    # item, or parse item fails even after all content IDs are refreshed.
    def append_unprojected_key(document, native_item_key):
        item = next(
            row for row in document["body"]["items"]
            if row["native_item_key"] == native_item_key)
        item["source_field_occurrence_keys"].append("field:unprojected")
        item["source_field_occurrence_keys"].sort()
        _remint_item(item)

    for native_item_key in (
            "assertion:rank", "metadata:title", "parse:weights"):
        rejects(
            lambda native_item_key=native_item_key: NATIVE.validate_profile(
                _mutated_profile(
                    profile,
                    lambda document, native_item_key=native_item_key:
                    append_unprojected_key(document, native_item_key),
                    refresh_accounting=True)),
            "unprojected item occurrence key: " + native_item_key)

    # A parse/integrity state may lack raw-field IDs only when it carries
    # explicit exact evidence.  The positive fixture exercises that form;
    # deleting its evidence fails after reminting.
    def remove_raw_free_integrity_evidence(document):
        item = next(
            row for row in document["body"]["items"]
            if row["native_item_key"] ==
            "integrity:central_charge-documentation")
        assert item["raw_field_ids"] == []
        item["non_assertion"]["evidence_artifacts"] = []
        _remint_item(item)

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, remove_raw_free_integrity_evidence,
            refresh_accounting=True)),
        "raw-free integrity state without evidence")

    # Removing every item that references a raw field fails the complete raw
    # field-to-semantic-item closure, even with recomputed item counts.
    def orphan_raw_field(document):
        target = document["body"]["raw_fields"][0]["raw_field_id"]
        document["body"]["items"] = [
            row for row in document["body"]["items"]
            if target not in row["raw_field_ids"]]

    rejects(
        lambda: NATIVE.validate_profile(_mutated_profile(
            profile, orphan_raw_field, refresh_accounting=True)),
        "bound raw field omitted from semantic inventory")

    for field in body["claim_boundaries"]:
        rejects(
            lambda field=field: NATIVE.validate_profile(_mutated_profile(
                profile,
                lambda document, field=field: document["body"][
                    "claim_boundaries"].__setitem__(field, True))),
            "authority escalation: " + field)
    for field in (
            "product_artifacts_observed_declared",
            "candidate_matches_observed_declared",
            "post_product_profile_selection_declared",
            "validation_derived_values_relabelled_as_source_declared"):
        rejects(
            lambda field=field: NATIVE.validate_profile(_mutated_profile(
                profile,
                lambda document, field=field: document["body"][
                    "adapter_declarations"].__setitem__(field, True))),
            "adapter declaration rewritten as an observation: " + field)

    # Exact JSON parsing rejects duplicate keys, floats, and noncanonical bytes.
    duplicate_key = (
        b'{"schema":"external-record-native-claim-profile@v1-candidate",' +
        raw[1:])
    rejects(
        lambda: NATIVE.loads_exact_profile(duplicate_key),
        "duplicate JSON key")
    floating = raw.replace(
        b'"expected_item_count":7', b'"expected_item_count":7.0')
    assert floating != raw
    rejects(
        lambda: NATIVE.loads_exact_profile(floating),
        "floating-point accounting value")
    rejects(
        lambda: NATIVE.loads_exact_profile(raw + b"\n"),
        "noncanonical persisted bytes")

    # The surface contains no reproduction subject, category mapping, verdict,
    # dossier, admission, writer, or product operation.
    forbidden_keys = {
        "product_subject", "reproduction_edge", "category_mapping",
        "scientific_verdict", "external_error_dossier", "writer_request",
    }
    assert not (forbidden_keys & set(body))
    assert bindings == body["bindings"]

    print(
        "external_record_native_claim_profile_test: one pinned external record "
        "binds its adapter-declared proposal-only native assertion/non-"
        "assertion inventory exactly once pending independent source replay; "
        "duplicate, omitted, aliased, profile-mutated, source-rewritten, "
        "product-observing, and authority-escalated variants fail closed")


if __name__ == "__main__":
    main()
