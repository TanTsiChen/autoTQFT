"""Focused boundary tests for untrusted literature proposal context."""

import copy
import json
import os
import tempfile

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import literature_proposal_context as LITERATURE
import theory_candidate as CANDIDATE


HERE = os.path.dirname(os.path.abspath(__file__))


def _must_fail(action, errors=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except errors:
        return
    raise AssertionError("off-contract literature proposal context was accepted")


def _entries(reverse_ranking=False):
    first, second = ((2, 1) if reverse_ranking else (1, 2))
    return [
        {
            "entry_id": "candidate-construction",
            "citation": {
                "title": "Synthetic inspected construction source",
                "creators": ["Example Author"],
                "publication_year": 2025,
                "source_kind": "paper",
                "stable_locator": "https://example.invalid/paper",
                "repository_reference_id": None,
            },
            "inspection": {
                "status": "inspected_for_proposal_context",
                "inspected_on": "2026-08-23",
                "locator_within_source": "Section 2",
            },
            "retrieval": {"method": "open_search", "ordinal": first},
            "knowledge": {
                "roles": ["construction", "ansatz"],
                "summary": "Test a sparse exact associator ansatz.",
                "proposal_cues": ["Preserve the declared fusion support."],
                "hypotheses": ["Multiplicity-free scalar coordinates."],
                "convention_notes": ["Translate the unit label explicitly."],
                "verbatim_excerpt_included": False,
            },
            "context_use_status": (
                "proposal_context_only_no_claim_promotion"),
        },
        {
            "entry_id": "equivalence-strategy",
            "citation": {
                "title": "Synthetic inspected equivalence source",
                "creators": ["Second Example"],
                "publication_year": 2024,
                "source_kind": "preprint",
                "stable_locator": "arxiv:0000.00000",
                "repository_reference_id": None,
            },
            "inspection": {
                "status": "inspected_for_proposal_context",
                "inspected_on": "2026-08-23",
                "locator_within_source": "Proposition 3 (idea only)",
            },
            "retrieval": {"method": "citation_graph", "ordinal": second},
            "knowledge": {
                "roles": ["equivalence_strategy"],
                "summary": "Try an exact relabelling before a larger search.",
                "proposal_cues": ["Enumerate the complete finite fibre."],
                "hypotheses": ["Equal rank is necessary but insufficient."],
                "convention_notes": [],
                "verbatim_excerpt_included": False,
            },
            "context_use_status": (
                "proposal_context_only_no_claim_promotion"),
        },
    ]


def _candidate(root):
    payload_dir = os.path.join(root, "payloads")
    os.makedirs(payload_dir)
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    payload_name = "payloads/exact.json"
    with open(fixture, "rb") as source:
        raw = source.read()
    with open(os.path.join(root, payload_name), "wb") as target:
        target.write(raw)
    return CANDIDATE.build_envelope(
        root,
        payload_name,
        "claimed_exact_presentation",
        "application/json",
        "spec@v3",
        "symmetry_coordinate",
        "main_agent",
        "literature-context-focused-test@v1",
        "scalar@v1",
        "braided_fusion_category",
        ["object_existence"],
    )


def main():
    context = LITERATURE.build_context(
        "Suggest exact candidates and equivalence strategies.", _entries())
    LITERATURE.validate_context(context)
    assert context["schema"] == LITERATURE.CONTEXT_SCHEMA
    assert context["body"]["source_firewall"] == {
        "exact_external_database_rows_included": False,
        "post_freeze_comparison_answers_included": False,
        "prior_product_catalogue_entries_included": False,
        "literature_search_miss_is_evidence": False,
        "open_literature_is_exhaustive": False,
        "candidate_citation_required": False,
        "scientific_reference_promotion_is_automatic": False,
    }
    assert all(
        value is False
        for value in context["body"]["authority_boundaries"].values())

    prompt = LITERATURE.render_prompt_context(context)
    assert prompt.startswith("UNTRUSTED OPEN-LITERATURE PROPOSAL CONTEXT\n")
    assert "Do not infer validity" in prompt
    assert "candidate-construction" in prompt
    assert "equivalence-strategy" in prompt
    assert "verbatim" not in prompt.lower()

    hostile = {
        key: "forbidden" for key in CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT
    }
    hostile.update({"KB_DIR": "forbidden", "SAFE": "retained"})
    assert LITERATURE.source_firewalled_proposal_environment(hostile) == {
        "SAFE": "retained"}

    with tempfile.TemporaryDirectory(
            prefix="autotqft-literature-context-") as root:
        candidate = _candidate(root)
        candidate_before = CI.canonical_bytes(candidate)
        projection = LITERATURE.fixed_candidate_projection(
            candidate, root=root)

        attribution = LITERATURE.build_attribution(
            context, candidate, root=root)
        LITERATURE.validate_attribution(
            attribution, context, candidate, root=root)
        assert attribution["body"]["candidate"][
            "fixed_verification_projection"] == projection
        assert all(
            value is False
            for value in attribution["body"][
                "authority_boundaries"].values())

        # Retrieval order and source provenance may affect future proposal
        # generation.  They cannot affect validation inputs for this already
        # frozen candidate.
        reranked = LITERATURE.build_context(
            "Suggest exact candidates and equivalence strategies.",
            _entries(reverse_ranking=True))
        reranked_attribution = LITERATURE.build_attribution(
            reranked, candidate, root=root)
        assert reranked["context_id"] != context["context_id"]
        assert reranked_attribution["attribution_id"] != (
            attribution["attribution_id"])
        assert reranked_attribution["body"]["candidate"] == (
            attribution["body"]["candidate"])
        assert LITERATURE.fixed_candidate_projection(
            candidate, root=root) == projection
        assert CI.canonical_bytes(candidate) == candidate_before
        CANDIDATE.validate_envelope(candidate, root=root)

        reprovenanced_entries = _entries()
        reprovenanced_entries[0]["citation"]["title"] += " revised"
        reprovenanced = LITERATURE.build_context(
            "Suggest exact candidates and equivalence strategies.",
            reprovenanced_entries)
        assert reprovenanced["context_id"] != context["context_id"]
        assert LITERATURE.fixed_candidate_projection(
            candidate, root=root) == projection

        # A missing or invalid optional sidecar never invalidates the original
        # theory-candidate envelope.  It only makes that attribution unusable.
        corrupted = copy.deepcopy(context)
        corrupted["body"]["entries"][0]["retrieval"]["ordinal"] = 2
        _must_fail(lambda: LITERATURE.validate_context(corrupted))
        CANDIDATE.validate_envelope(candidate, root=root)

        context_path = os.path.join(root, "context.json")
        with open(context_path, "wb") as handle:
            handle.write(LITERATURE.canonical_context_bytes(context))
        loaded, raw = LITERATURE.load_context(context_path)
        assert loaded == context
        assert raw == CI.canonical_bytes(context) + b"\n"

        noncanonical_path = os.path.join(root, "pretty-context.json")
        with open(noncanonical_path, "w", encoding="utf-8") as handle:
            json.dump(context, handle, indent=2, sort_keys=True)
        _must_fail(lambda: LITERATURE.load_context(noncanonical_path))

    mutations = []
    authority = copy.deepcopy(context)
    authority["body"]["authority_boundaries"][
        "scientific_authority"] = True
    mutations.append(authority)
    database = copy.deepcopy(context)
    database["body"]["source_firewall"][
        "exact_external_database_rows_included"] = True
    mutations.append(database)
    excerpt = copy.deepcopy(context)
    excerpt["body"]["entries"][0]["knowledge"][
        "verbatim_excerpt_included"] = True
    mutations.append(excerpt)
    automatic_reference = copy.deepcopy(context)
    automatic_reference["body"]["entries"][0][
        "context_use_status"] = "scientific_evidence"
    mutations.append(automatic_reference)
    absolute_locator = copy.deepcopy(context)
    absolute_locator["body"]["entries"][0]["citation"][
        "stable_locator"] = "/machine/local/paper.pdf"
    mutations.append(absolute_locator)
    boolean_ordinal = copy.deepcopy(context)
    boolean_ordinal["body"]["entries"][0]["retrieval"]["ordinal"] = True
    mutations.append(boolean_ordinal)
    extra = copy.deepcopy(context)
    extra["body"]["entries"][0]["claim_verdict"] = "PROVED"
    mutations.append(extra)
    for mutation in mutations:
        _must_fail(lambda mutation=mutation: (
            LITERATURE.validate_context(mutation)))

    print(
        "literature_proposal_context_test=PASS entries=2 "
        "candidate_projection_stable=true reranking_verdict_input=false "
        "external_rows=false exhaustive=false authorities=false")


if __name__ == "__main__":
    main()
