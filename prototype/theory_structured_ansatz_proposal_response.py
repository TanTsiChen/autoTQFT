#!/usr/bin/env python3
"""Validate one bounded, untrusted structured-ansatz proposer response.

The response is an experimental search input.  It contains two complete sparse
fusion-tensor ansatzes, but it does not claim that either tensor is a based
ring or admits F/R coordinates.  The existing exactifier and candidate-outcome
route remain the only consumers that may establish those later facts.
"""

from __future__ import annotations

import copy
from pathlib import Path
import re

import jsonschema
from referencing import Registry, Resource

import canonical_identity as CI


SCHEMA = "structured-ansatz-proposal-response@v1-candidate"
AUTHORITY = "bounded_untrusted_structured_ansatz_response_no_verdict"
PROTOCOL = "bounded-tool-free-structured-ansatz-proposal@v1-candidate"
ANSATZ_SCHEMA = "structured-based-ring-ansatz@v1-candidate"
EXPERIMENT_KEY = "heldout-rank4-rank5-v1"
PRODUCER_RULESET = "bounded-tool-free-heldout-rank4-rank5@v1"
RANK_TARGETS = (4, 5)
PROPOSAL_COUNT = 2

_KEY = re.compile(r"^[a-z][a-z0-9._-]{0,99}$")
_ARMS = ("context_free", "literature_informed")
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "verifier_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_proposer_role_authority": False,
}

_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_structured_ansatz_proposal_response_v1_candidate.schema.json")
_ANSATZ_SCHEMA_PATH = (
    _HERE / "schemas" / "structured_based_ring_ansatz_v1_candidate.schema.json")


class StructuredAnsatzProposalResponseRejected(ValueError):
    """The experimental response is malformed or crossed its untrusted role."""


def _reject(message):
    raise StructuredAnsatzProposalResponseRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise StructuredAnsatzProposalResponseRejected(
            "structured proposal response is not exact JSON") from exc


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        ansatz_schema = CI.loads_exact_json(
            _ANSATZ_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.Draft202012Validator.check_schema(ansatz_schema)
        registry = Registry().with_resource(
            ansatz_schema["$id"], Resource.from_contents(ansatz_schema))
        return jsonschema.Draft202012Validator(schema, registry=registry)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise StructuredAnsatzProposalResponseRejected(
            "structured proposal response schemas are unavailable") from exc


def validate(document, *, experiment_key=None, arm=None,
             producer_ruleset=None):
    """Validate shape and experimental bindings without checking mathematics."""
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise StructuredAnsatzProposalResponseRejected(
            "structured proposal response fails its strict schema") from exc
    if (
            exact["schema"] != SCHEMA or
            exact["authority"] != AUTHORITY or
            exact["protocol"] != PROTOCOL or
            exact["authority_boundaries"] != dict(_FALSE_AUTHORITIES)):
        _reject("structured proposal response authority boundary changed")
    if (
            experiment_key is not None and
            exact["experiment_key"] != experiment_key):
        _reject("structured proposal response experiment changed")
    if arm is not None and exact["arm"] != arm:
        _reject("structured proposal response arm changed")
    if (
            producer_ruleset is not None and
            exact["producer_ruleset"] != producer_ruleset):
        _reject("structured proposal response ruleset changed")

    proposals = exact["proposals"]
    if (
            exact["proposal_count"] != PROPOSAL_COUNT or
            len(proposals) != PROPOSAL_COUNT or
            [row["fusion_tensor"]["rank"] for row in proposals] !=
                list(RANK_TARGETS) or
            len({row["ansatz_key"] for row in proposals}) != PROPOSAL_COUNT or
            len({CI.canonical_bytes(row) for row in proposals}) !=
                PROPOSAL_COUNT):
        _reject("structured proposal response finite denominator changed")

    for proposal, rank in zip(proposals, RANK_TARGETS):
        tensor = proposal["fusion_tensor"]
        labels = tensor["labels"]
        label_set = set(labels)
        if (
                tensor["rank"] != rank or
                len(labels) != rank or
                tensor["unit_label"] not in label_set or
                any(
                    coefficient != 1 or
                    left not in label_set or
                    right not in label_set or
                    target not in label_set
                    for left, right, target, coefficient in
                    tensor["coefficients"]
                )):
            _reject("structured proposal response tensor shape changed")
    return exact


def build(*, experiment_key, arm, producer_ruleset, proposals):
    """Build a test/operator response; the resulting proposals remain untrusted."""
    if (
            type(experiment_key) is not str or
            not _KEY.fullmatch(experiment_key) or
            arm not in _ARMS or
            type(producer_ruleset) is not str or
            not producer_ruleset or len(producer_ruleset) > 200 or
            not isinstance(proposals, (list, tuple))):
        _reject("structured proposal response arguments are invalid")
    document = {
        "schema": SCHEMA,
        "authority": AUTHORITY,
        "protocol": PROTOCOL,
        "experiment_key": experiment_key,
        "arm": arm,
        "producer_ruleset": producer_ruleset,
        "proposal_count": len(proposals),
        "proposals": copy.deepcopy(list(proposals)),
        "authority_boundaries": dict(_FALSE_AUTHORITIES),
    }
    return validate(
        document, experiment_key=experiment_key, arm=arm,
        producer_ruleset=producer_ruleset)


def main():
    raise SystemExit("library-only untrusted response contract")


if __name__ == "__main__":
    main()
