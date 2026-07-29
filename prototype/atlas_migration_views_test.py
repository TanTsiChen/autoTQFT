"""Adversarial controls for MC-6 migration dispositions and public views."""

import copy
import json
import os
import tempfile
from dataclasses import replace

import jsonschema

import atlas_migration_views as VIEWS
import canonical_identity as CI
import kb_identity_v2 as K2
import migration_universe as UNIVERSE
import migration_universe_test as UNIVERSE_TEST


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label, contains=None):
    try:
        action()
    except (ValueError, CI.IdentityCollisionError, jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid MC-6 migration/query state accepted: " + label)


def _identity(domain, namespace, **payload):
    return CI.mint_identity(domain, namespace, payload)


def main():
    schema = json.load(open(os.path.join(
        HERE, "schemas", "atlas_migration_views_v1_proposal.schema.json")))
    jsonschema.Draft202012Validator.check_schema(schema)

    surface_registry = UNIVERSE.load_surface_registry()
    surfaces = [
        row["surface_type"] for row in surface_registry["surface_types"]
    ]
    identity_surfaces = set(surfaces[:4])
    format_validators = {
        UNIVERSE_TEST.FORMAT_PROFILE: UNIVERSE_TEST._exact_claim_validator,
    }
    scanners = {
        UNIVERSE.INDEXED_SCANNER_PROFILE:
            UNIVERSE.indexed_surface_bundle_scanner(format_validators),
    }

    with tempfile.TemporaryDirectory() as temporary:
        root = os.path.join(temporary, "legacy-root")
        os.makedirs(root)
        UNIVERSE_TEST._build_bundle(root, surfaces)
        declaration = UNIVERSE_TEST._declaration(
            "complete-legacy-control",
            "historical_archive",
            surfaces)
        universe = UNIVERSE.build_manifest(
            [declaration],
            root_resolver={"complete-legacy-control": root},
            scanner_registry=scanners)
        universe_identity = universe["canonical_identity"]
        items = UNIVERSE.universe_items(universe)

        classifier_component = _identity(
            "autotqft.test.migration-occurrence-classifier@v1", "XC",
            implementation="registered-exact-format-aware-control")
        disposition_component = _identity(
            "autotqft.test.migration-disposition-review@v1", "XD",
            implementation="independent-item-review-control")
        scope_component = _identity(
            "autotqft.test.public-query-scope@v1", "XS",
            implementation="independent-complete-snapshot-scope-control")
        public_components = {
            view: _identity(
                "autotqft.test.public-record-validator@v1", "XV",
                view=view)
            for view in (
                "current_admitted", "nonterminal_assessments",
                "validation_annex")
        }
        count_component = _identity(
            "autotqft.test.public-count-validator@v1", "XQ",
            implementation="exact-declared-domain-state-control")

        product_snapshot = _identity(
            "autotqft.test.blind-product-snapshot@v1", "XP",
            source_blind=True, frozen=True)
        current_records = [
            _identity(
                "autotqft.test.current-admitted-record@v1", "CL",
                ordinal=index, source_blind=True)
            for index in range(4)
        ]
        assessment_record = _identity(
            "autotqft.test.nonterminal-assessment@v1", "AS",
            status="UNRESOLVED")
        annex_record = _identity(
            "autotqft.test.validation-annex-record@v1", "EX",
            source="external-control")
        domain_manifest = _identity(
            "autotqft.test.closed-theorem-domain@v1", "TD",
            subject_domain="four-explicit-subjects")
        subjects = [
            _identity(
                "autotqft.test.count-subject@v1", "CH", ordinal=index)
            for index in range(4)
        ]
        evidence = {
            item["id"]: _identity(
                "autotqft.test.migration-decision-evidence@v1", "XE",
                occurrence=item["id"], review="independent-exact-control")
            for item in items
        }

        reference_resolver = {
            row["id"]: row
            for row in (
                [
                    product_snapshot, assessment_record, annex_record,
                    domain_manifest,
                ] + current_records + subjects + list(evidence.values())
            )
        }
        classifier_components = {
            classifier_component["id"]: classifier_component}
        disposition_components = {
            disposition_component["id"]: disposition_component}
        query_scope_components = {scope_component["id"]: scope_component}
        public_component_resolver = {
            component["id"]: component
            for component in public_components.values()
        }
        count_components = {count_component["id"]: count_component}
        disposition_resolver = {}
        disposition_manifest_resolver = {}
        query_scope_resolver = {}
        view_snapshot_resolver = {}

        def occurrence_classifier(occurrence, *, universe, component):
            assert universe == universe_identity
            assert component == classifier_component
            surface = occurrence["payload"]["surface_type"]
            kind = (
                "legacy_identity_occurrence" if surface in identity_surfaces
                else "legacy_semantic_occurrence")
            return {
                "schema": VIEWS.OCCURRENCE_KIND_VERDICT_SCHEMA,
                "classifier_profile":
                    "registered-format-aware-occurrence-kind@v1",
                "classifier_component": K2.canonical_identity_reference(
                    component),
                "occurrence": K2.canonical_identity_reference(occurrence),
                "occurrence_kind": kind,
                "outcome": "EXACT_REGISTERED_OCCURRENCE_KIND",
                "product_authority": False,
            }

        intended_dispositions = {}

        def disposition_validator(
                occurrence, *, occurrence_kind, disposition,
                successor_records, decision_evidence, component):
            assert component == disposition_component
            assert intended_dispositions[occurrence["id"]] == (
                occurrence_kind, disposition)
            return {
                "schema": VIEWS.DISPOSITION_VERDICT_SCHEMA,
                "disposition_profile":
                    "independent-reviewed-occurrence-disposition@v1",
                "disposition_component": K2.canonical_identity_reference(
                    component),
                "occurrence": K2.canonical_identity_reference(occurrence),
                "occurrence_kind": occurrence_kind,
                "disposition": disposition,
                "successor_records": successor_records,
                "decision_evidence": decision_evidence,
                "outcome": "EXACT_DISPOSITION_REVIEWED",
                "successor_references_grant_current_authority": False,
                "product_authority": False,
            }

        context = VIEWS.ValidationContext(
            occurrence_classifier_component_resolver=classifier_components,
            occurrence_kind_resolvers={
                "registered-format-aware-occurrence-kind@v1":
                    occurrence_classifier},
            disposition_component_resolver=disposition_components,
            disposition_validators={
                "independent-reviewed-occurrence-disposition@v1":
                    disposition_validator},
            migration_manifest_resolver={
                universe_identity["id"]: universe},
            disposition_resolver=disposition_resolver,
            disposition_manifest_resolver=disposition_manifest_resolver,
            reference_resolver=reference_resolver,
            query_scope_component_resolver=query_scope_components,
            query_scope_validators={},
            query_scope_resolver=query_scope_resolver,
            public_record_component_resolver=public_component_resolver,
            public_record_validators={},
            view_snapshot_resolver=view_snapshot_resolver,
            count_component_resolver=count_components,
            count_validators={})

        identity_options = [
            "reminted_current", "exactly_migrated_current",
            "regenerated_reference", "retained_history_only",
        ]
        semantic_options = [
            "invalidated_history_only", "moved_to_validation_annex",
            "regenerated_derived_view", "retained_history_only",
            "retired_fixture_or_diagnostic", "reverified_current",
            "unresolved",
        ]
        identity_index = 0
        semantic_index = 0
        dispositions = []
        unresolved_item = None
        for item in items:
            surface = item["payload"]["surface_type"]
            kind = (
                "legacy_identity_occurrence" if surface in identity_surfaces
                else "legacy_semantic_occurrence")
            if kind == "legacy_identity_occurrence":
                disposition = identity_options[identity_index]
                identity_index += 1
            else:
                disposition = semantic_options[semantic_index]
                semantic_index += 1
                if disposition == "unresolved":
                    unresolved_item = item
            intended_dispositions[item["id"]] = (kind, disposition)
            successors = (
                [current_records[0]] if disposition in {
                    "reminted_current", "exactly_migrated_current",
                    "regenerated_reference", "regenerated_derived_view",
                    "reverified_current", "moved_to_validation_annex",
                } else [])
            row = VIEWS.mint_occurrence_disposition(
                universe, item,
                occurrence_kind=kind,
                disposition=disposition,
                classifier_profile=
                    "registered-format-aware-occurrence-kind@v1",
                classifier_component=classifier_component,
                disposition_profile=
                    "independent-reviewed-occurrence-disposition@v1",
                disposition_component=disposition_component,
                successor_records=successors,
                decision_evidence=[evidence[item["id"]]],
                context=context)
            disposition_resolver[row["disposition_id"]] = row
            dispositions.append(row)

        assert unresolved_item is not None
        unresolved_manifest = VIEWS.mint_disposition_manifest(
            universe, dispositions, context=context)
        assert unresolved_manifest["canonical_identity"]["payload"][
            "zero_unresolved"] is False
        rejects(
            lambda: VIEWS.mint_disposition_manifest(
                universe, dispositions, context=context,
                require_zero_unresolved=True),
            "unresolved occurrence passed the zero-unresolved gate",
            "unresolved")
        rejects(
            lambda: VIEWS.mint_disposition_manifest(
                universe, dispositions[:-1], context=context),
            "one all-root occurrence was omitted",
            "missing")
        rejects(
            lambda: VIEWS.mint_disposition_manifest(
                universe, dispositions + [dispositions[0]], context=context),
            "one occurrence was dispositioned twice")
        rejects(
            lambda: VIEWS.mint_occurrence_disposition(
                universe, unresolved_item,
                occurrence_kind="legacy_semantic_occurrence",
                disposition="unresolved",
                classifier_profile="caller-selected-occurrence-kind@v1",
                classifier_component=classifier_component,
                disposition_profile=
                    "independent-reviewed-occurrence-disposition@v1",
                disposition_component=disposition_component,
                decision_evidence=[evidence[unresolved_item["id"]]],
                context=context),
            "caller-selected occurrence semantics bypassed the policy registry",
            "unregistered")
        rejects(
            lambda: VIEWS.mint_occurrence_disposition(
                universe, unresolved_item,
                occurrence_kind="legacy_semantic_occurrence",
                disposition="unresolved",
                classifier_profile=
                    "registered-format-aware-occurrence-kind@v1",
                classifier_component=classifier_component,
                disposition_profile="caller-selected-disposition@v1",
                disposition_component=disposition_component,
                decision_evidence=[evidence[unresolved_item["id"]]],
                context=context),
            "caller-selected disposition semantics bypassed the policy registry",
            "unregistered")
        rejects(
            lambda: VIEWS.mint_occurrence_disposition(
                universe, unresolved_item,
                occurrence_kind="legacy_semantic_occurrence",
                disposition="reminted_current",
                classifier_profile=
                    "registered-format-aware-occurrence-kind@v1",
                classifier_component=classifier_component,
                disposition_profile=
                    "independent-reviewed-occurrence-disposition@v1",
                disposition_component=disposition_component,
                decision_evidence=[evidence[unresolved_item["id"]]],
                context=context),
            "identity disposition authorized a semantic occurrence")
        required_successor_row = next(
            row for row in dispositions
            if row["canonical_identity"]["payload"]["disposition"] ==
                "reverified_current")
        required_successor_item = next(
            item for item in items
            if item["id"] == required_successor_row[
                "canonical_identity"]["payload"]["occurrence"]["id"])
        rejects(
            lambda: VIEWS.mint_occurrence_disposition(
                universe, required_successor_item,
                occurrence_kind="legacy_semantic_occurrence",
                disposition="reverified_current",
                classifier_profile=
                    "registered-format-aware-occurrence-kind@v1",
                classifier_component=classifier_component,
                disposition_profile=
                    "independent-reviewed-occurrence-disposition@v1",
                disposition_component=disposition_component,
                decision_evidence=[evidence[required_successor_item["id"]]],
                context=context),
            "reverified current disposition omitted its exact successor",
            "successor")

        intended_dispositions[unresolved_item["id"]] = (
            "legacy_semantic_occurrence", "retained_history_only")
        terminal = VIEWS.mint_occurrence_disposition(
            universe, unresolved_item,
            occurrence_kind="legacy_semantic_occurrence",
            disposition="retained_history_only",
            classifier_profile="registered-format-aware-occurrence-kind@v1",
            classifier_component=classifier_component,
            disposition_profile=
                "independent-reviewed-occurrence-disposition@v1",
            disposition_component=disposition_component,
            decision_evidence=[evidence[unresolved_item["id"]]],
            context=context)
        disposition_resolver[terminal["disposition_id"]] = terminal
        dispositions = [
            terminal if row["canonical_identity"]["payload"][
                "occurrence"]["id"] == unresolved_item["id"] else row
            for row in dispositions
        ]
        disposition_manifest = VIEWS.mint_disposition_manifest(
            universe, dispositions, context=context,
            require_zero_unresolved=True)
        disposition_manifest_resolver[
            disposition_manifest["disposition_manifest_id"]] = (
                disposition_manifest)
        manifest_body = disposition_manifest["canonical_identity"]["payload"]
        assert manifest_body["zero_unresolved"] is True
        assert manifest_body[
            "legacy_disposition_supplies_product_coverage"] is False
        rejects(
            lambda: VIEWS.validate_disposition_manifest(
                disposition_manifest, context=context,
                require_released=True),
            "proposal disposition manifest acquired genesis authority")

        record_view = {
            record["id"]: "current_admitted" for record in current_records}
        record_view[assessment_record["id"]] = "nonterminal_assessments"
        record_view[annex_record["id"]] = "validation_annex"

        expected_product_snapshot = product_snapshot

        public_profile_by_view = {
            "current_admitted": "exact-current-admitted-record@v1",
            "nonterminal_assessments":
                "exact-nonterminal-assessment-record@v1",
            "validation_annex": "exact-validation-annex-record@v1",
        }

        def public_record_validator(record, *, product_snapshot, component):
            view = record_view[record["id"]]
            assert product_snapshot == expected_product_snapshot
            assert component == public_components[view]
            return {
                "schema": VIEWS.PUBLIC_RECORD_VERDICT_SCHEMA,
                "record": K2.canonical_identity_reference(record),
                "record_profile": public_profile_by_view[view],
                "record_component": K2.canonical_identity_reference(component),
                "product_snapshot": K2.canonical_identity_reference(
                    product_snapshot),
                "authorized_view": view,
                "outcome": "EXACT_PUBLIC_RECORD_CLASSIFICATION",
                "released_authority": False,
                "product_authority": False,
                "legacy_or_external_answer_causality":
                    view == "validation_annex",
            }

        public_profiles = {
            profile: public_record_validator
            for profile in public_profile_by_view.values()
        }

        current_selections = [
            VIEWS._selection(
                record,
                record_profile="exact-current-admitted-record@v1",
                record_component=public_components["current_admitted"])
            for record in current_records
        ]
        assessment_selection = VIEWS._selection(
            assessment_record,
            record_profile="exact-nonterminal-assessment-record@v1",
            record_component=public_components["nonterminal_assessments"])
        annex_selection = VIEWS._selection(
            annex_record,
            record_profile="exact-validation-annex-record@v1",
            record_component=public_components["validation_annex"])

        expected_scope = {}

        def scope_validator(
                product, *, disposition_manifest, current_admitted,
                nonterminal_assessments, validation_annex, component):
            assert product == product_snapshot
            assert component == scope_component
            assert (
                current_admitted,
                nonterminal_assessments,
                validation_annex,
            ) == expected_scope["rows"]
            return {
                "schema": VIEWS.QUERY_SCOPE_VERDICT_SCHEMA,
                "scope_profile": "exact-public-snapshot-scope@v1",
                "scope_component": K2.canonical_identity_reference(component),
                "product_snapshot": K2.canonical_identity_reference(product),
                "migration_disposition_manifest":
                    K2.canonical_identity_reference(disposition_manifest),
                "current_admitted": current_admitted,
                "nonterminal_assessments": nonterminal_assessments,
                "validation_annex": validation_annex,
                "outcome": "COMPLETE_EXACT_PUBLIC_RECORD_SCOPE",
                "legacy_or_external_data_may_seed_product": False,
                "product_authority": False,
            }

        context = replace(
            context,
            query_scope_validators={
                "exact-public-snapshot-scope@v1": scope_validator},
            public_record_validators=public_profiles)
        expected_scope["rows"] = (
            VIEWS._canonical_selections(
                current_selections, "current_admitted"),
            VIEWS._canonical_selections(
                [assessment_selection], "nonterminal_assessments"),
            VIEWS._canonical_selections(
                [annex_selection], "validation_annex"),
        )
        rejects(
            lambda: VIEWS.mint_query_scope(
                product_snapshot,
                disposition_manifest,
                scope_profile="caller-selected-snapshot-scope@v1",
                scope_component=scope_component,
                current_admitted=current_selections,
                nonterminal_assessments=[assessment_selection],
                validation_annex=[annex_selection],
                context=context),
            "caller-selected query-scope semantics bypassed the policy registry",
            "unregistered")
        invented_selection = VIEWS._selection(
            current_records[0],
            record_profile="caller-selected-current-record@v1",
            record_component=public_components["current_admitted"])
        rejects(
            lambda: VIEWS.mint_query_scope(
                product_snapshot,
                disposition_manifest,
                scope_profile="exact-public-snapshot-scope@v1",
                scope_component=scope_component,
                current_admitted=[invented_selection] + current_selections[1:],
                nonterminal_assessments=[assessment_selection],
                validation_annex=[annex_selection],
                context=context),
            "caller-selected public-record semantics bypassed the policy registry",
            "unregistered")
        query_scope = VIEWS.mint_query_scope(
            product_snapshot,
            disposition_manifest,
            scope_profile="exact-public-snapshot-scope@v1",
            scope_component=scope_component,
            current_admitted=current_selections,
            nonterminal_assessments=[assessment_selection],
            validation_annex=[annex_selection],
            context=context)
        query_scope_resolver[query_scope["query_scope_id"]] = query_scope
        rejects(
            lambda: VIEWS.mint_query_scope(
                product_snapshot,
                disposition_manifest,
                scope_profile="exact-public-snapshot-scope@v1",
                scope_component=scope_component,
                current_admitted=current_selections + [annex_selection],
                nonterminal_assessments=[assessment_selection],
                validation_annex=[],
                context=context),
            "validation-annex record entered current_admitted")
        rejects(
            lambda: VIEWS.mint_query_scope(
                product_snapshot,
                disposition_manifest,
                scope_profile="exact-public-snapshot-scope@v1",
                scope_component=scope_component,
                current_admitted=current_selections,
                nonterminal_assessments=[assessment_selection],
                validation_annex=[annex_selection, assessment_selection],
                context=context),
            "one record entered two public views")

        view_snapshot = VIEWS.mint_public_view_snapshot(
            query_scope, context=context)
        view_snapshot_resolver[view_snapshot["view_snapshot_id"]] = view_snapshot
        view_body = view_snapshot["canonical_identity"]["payload"]
        assert view_body["default_view"] == "current_admitted"
        assert view_body["view_counts"]["current_admitted"] == 4
        assert view_body["view_counts"]["nonterminal_assessments"] == 1
        assert view_body["view_counts"]["validation_annex"] == 2
        assert all(
            entry["record"]["id"] in {row["id"] for row in current_records}
            for entry in view_body["views"]["current_admitted"])
        successor_ids = {
            reference["id"]
            for disposition in dispositions
            for reference in disposition["canonical_identity"]["payload"][
                "successor_records"]
        }
        assert successor_ids
        assert successor_ids <= {row["id"] for row in current_records}
        # Successor links are present only because the independent query scope
        # admitted those exact records; the migration fold never projects them.
        assert all(
            entry["basis"]["kind"] == "independent_query_scope_selection"
            for entry in view_body["views"]["current_admitted"])
        rejects(
            lambda: VIEWS.validate_public_view_snapshot(
                view_snapshot, context=context, require_released=True),
            "proposal public view acquired release authority")

        tampered_body = copy.deepcopy(view_body)
        moved = tampered_body["views"]["validation_annex"].pop()
        moved["authorized_view"] = "current_admitted"
        tampered_body["views"]["current_admitted"].append(moved)
        tampered_body["views"]["current_admitted"].sort(
            key=VIEWS._entry_sort_key)
        tampered_body["view_counts"] = {
            view: len(tampered_body["views"][view])
            for view in VIEWS.PUBLIC_VIEWS
        }
        tampered_body["all_view_records_sha256"] = VIEWS._sha256({
            "schema": "scientific-public-four-view-records@v1",
            "views": tampered_body["views"],
        })
        tampered = VIEWS._document(
            "scientific_public_view_snapshot",
            VIEWS._mint("scientific_public_view_snapshot", tampered_body))
        rejects(
            lambda: VIEWS.validate_public_view_snapshot(
                tampered, context=context),
            "self-consistent annex-to-current projection")

        state_by_subject = {
            subjects[0]["id"]: ("PROVED_TRUE", [current_records[0]]),
            subjects[1]["id"]: ("PROVED_FALSE", [current_records[1]]),
            subjects[2]["id"]: (
                "CONFLICT", [current_records[2], current_records[3]]),
            subjects[3]["id"]: ("UNKNOWN", []),
        }
        expected_count_subject_ids = {subject["id"] for subject in subjects}

        def count_validator(
                domain, *, view_snapshot, claim_profile, subjects,
                current_admitted_records, component):
            assert domain == domain_manifest
            assert component == count_component
            assert claim_profile == "umt-status-control@v1"
            if {row["id"] for row in subjects} != expected_count_subject_ids:
                raise ValueError("declared count domain differs from exact scope")
            rows = []
            for subject in subjects:
                state, support = state_by_subject[subject["id"]]
                rows.append({
                    "schema": VIEWS.SUBJECT_STATE_SCHEMA,
                    "subject": subject,
                    "state": state,
                    "support_records": VIEWS._canonical_references(
                        support, "count support"),
                })
            rows.sort(key=lambda row: row["subject"]["id"])
            return {
                "schema": VIEWS.COUNT_VERDICT_SCHEMA,
                "count_profile": "exact-current-state-count@v1",
                "count_component": K2.canonical_identity_reference(component),
                "view_snapshot": K2.canonical_identity_reference(view_snapshot),
                "view": "current_admitted",
                "domain_manifest": K2.canonical_identity_reference(domain),
                "claim_profile": claim_profile,
                "subjects": subjects,
                "current_admitted_records": current_admitted_records,
                "subject_states": rows,
                "outcome": "COMPLETE_EXACT_DECLARED_DOMAIN_STATE_PARTITION",
                "absence_is_proved_false": False,
                "product_authority": False,
            }

        context = replace(
            context,
            count_validators={
                "exact-current-state-count@v1": count_validator})
        count_report = VIEWS.mint_public_count_report(
            view_snapshot,
            domain_manifest,
            claim_profile="umt-status-control@v1",
            subjects=subjects,
            count_profile="exact-current-state-count@v1",
            count_component=count_component,
            context=context)
        count_body = count_report["canonical_identity"]["payload"]
        assert count_body["state_counts"] == {
            "CONFLICT": 1,
            "PROVED_FALSE": 1,
            "PROVED_TRUE": 1,
            "UNKNOWN": 1,
        }
        assert count_body["declared_domain_size"] == 4
        assert count_body["absence_is_proved_false"] is False
        state_by_subject[subjects[1]["id"]] = ("PROVED_FALSE", [])
        rejects(
            lambda: VIEWS.mint_public_count_report(
                view_snapshot,
                domain_manifest,
                claim_profile="umt-status-control@v1",
                subjects=subjects,
                count_profile="exact-current-state-count@v1",
                count_component=count_component,
                context=context),
            "absence established a proved-false count state",
            "support")
        state_by_subject[subjects[1]["id"]] = (
            "PROVED_FALSE", [current_records[1]])
        rejects(
            lambda: VIEWS.mint_public_count_report(
                view_snapshot,
                domain_manifest,
                claim_profile="umt-status-control@v1",
                subjects=subjects,
                count_profile="caller-selected-count@v1",
                count_component=count_component,
                context=context),
            "caller-selected count semantics bypassed the policy registry",
            "unregistered")
        rejects(
            lambda: VIEWS.mint_public_count_report(
                view_snapshot,
                domain_manifest,
                claim_profile="umt-status-control@v1",
                subjects=subjects[:-1],
                count_profile="exact-current-state-count@v1",
                count_component=count_component,
                context=context),
            "undeclared smaller denominator emitted a count")
        rejects(
            lambda: VIEWS.validate_public_count_report(
                count_report, context=context, require_released=True),
            "proposal count became citable released evidence")

        for document in (
                dispositions + [
                    disposition_manifest, query_scope,
                    view_snapshot, count_report]):
            jsonschema.validate(document, schema)

    print(
        "atlas_migration_views_test: all-root identity/semantic occurrence "
        "dispositions, zero-omission and zero-unresolved gates, independent "
        "four-view separation, annex/history non-authority, and explicit-domain "
        "true/false/unknown/conflict counts pass")


if __name__ == "__main__":
    main()
