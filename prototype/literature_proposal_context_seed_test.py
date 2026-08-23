"""Exact checks for the initial inspected literature proposal context."""

import os
import re

import canonical_identity as CI
import literature_proposal_context as LITERATURE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CONTEXT_PATH = os.path.join(
    HERE, "literature", "initial_theory_proposal_context_v1.json")
REFERENCE_PATH = os.path.join(REPO, "docs", "SCIENTIFIC_REFERENCES.md")


def _reference_blocks(text):
    heading = re.compile(r"^### `([^`]+)`\s*$", re.MULTILINE)
    matches = list(heading.finditer(text))
    blocks = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        blocks[match.group(1)] = text[match.end():end]
    return blocks


def main():
    context, raw = LITERATURE.load_context(CONTEXT_PATH)
    assert raw == CI.canonical_bytes(context) + b"\n"
    assert context["context_id"] == (
        "literature-context-sha256:"
        "7faa076a50da2617036b7803859779695dd1f177aa3c562f6905808032eafba6")
    entries = context["body"]["entries"]
    assert [row["entry_id"] for row in entries] == [
        "a1-q6j-construction",
        "adjoint-grading-search",
        "d-number-obstruction",
    ]
    assert [row["retrieval"]["ordinal"] for row in entries] == [1, 2, 3]
    assert all(
        row["retrieval"]["method"] == "repository_reference"
        for row in entries)
    assert all(
        row["context_use_status"] ==
        "proposal_context_only_no_claim_promotion"
        for row in entries)
    assert all(
        row["knowledge"]["verbatim_excerpt_included"] is False
        for row in entries)

    registry_text = open(REFERENCE_PATH, encoding="utf-8").read()
    blocks = _reference_blocks(registry_text)
    for row in entries:
        citation = row["citation"]
        reference_id = citation["repository_reference_id"]
        assert reference_id in blocks
        block = blocks[reference_id]
        assert citation["stable_locator"] in block
        assert row["inspection"]["locator_within_source"] in block

    prompt = LITERATURE.render_prompt_context(context)
    assert "quantum-6j" in prompt
    assert "universal grading" in prompt
    assert "d-number" in prompt
    assert "database absence" in prompt
    assert "verbatim_excerpt_included" not in prompt
    assert all(
        value is False
        for value in context["body"]["authority_boundaries"].values())
    assert context["body"]["source_firewall"] == {
        "exact_external_database_rows_included": False,
        "post_freeze_comparison_answers_included": False,
        "prior_product_catalogue_entries_included": False,
        "literature_search_miss_is_evidence": False,
        "open_literature_is_exhaustive": False,
        "candidate_citation_required": False,
        "scientific_reference_promotion_is_automatic": False,
    }
    print(
        "literature_proposal_context_seed_test=PASS entries=3 "
        "category_and_symmetry=true registry_join=true authorities=false")


if __name__ == "__main__":
    main()
