#!/usr/bin/env python3
"""Validate one bounded, untrusted V4 symmetry-parameter response.

The model selects four slots from one committed finite constructor stratum.
It does not emit category data.  A deterministic constructor, the ordinary
exact verifier, and the SP2 identity kernel remain the only downstream route
to a complete terminal category observation.
"""

from __future__ import annotations

from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI
from .pointed_quadratic import BICHARACTER as CONSTRUCTOR


SCHEMA = "symmetry-pointed-bicharacter-proposal-response@v1-candidate"
AUTHORITY = "bounded_untrusted_symmetry_parameter_response_no_verdict"
PROTOCOL = "bounded-tool-free-symmetry-parameter-proposal@v1-candidate"
EXPERIMENT_KEY = "v4-real-llm-first-calibration-v1"
PRODUCER_RULESET = "bounded-tool-free-v4-bicharacter-selection@v1"
ARM = "llm_guided"
PROPOSAL_COUNT = 4
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "constructor_validity_authority": False,
    "family_exhaustion_authority": False,
    "category_validity_authority": False,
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
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "theory_symmetry_pointed_bicharacter_proposal_response_v1_candidate."
    "schema.json")


class SymmetryPointedBicharacterProposalResponseRejected(ValueError):
    """The model response is malformed or crossed its proposal-only role."""


def _reject(message):
    raise SymmetryPointedBicharacterProposalResponseRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise SymmetryPointedBicharacterProposalResponseRejected(
            "symmetry parameter response is not exact JSON") from exc


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        return jsonschema.Draft202012Validator(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise SymmetryPointedBicharacterProposalResponseRejected(
            "symmetry parameter response schema is unavailable") from exc


def validate(document):
    """Validate the fixed response denominator without constructing a category."""
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise SymmetryPointedBicharacterProposalResponseRejected(
            "symmetry parameter response fails its strict schema") from exc
    stratum = CONSTRUCTOR.stratum_document()
    allowed = {
        point["matrix_code"]
        for point in stratum["body"]["parameter_points"]}
    if (
            exact["schema"] != SCHEMA or
            exact["authority"] != AUTHORITY or
            exact["protocol"] != PROTOCOL or
            exact["experiment_key"] != EXPERIMENT_KEY or
            exact["arm"] != ARM or
            exact["producer_ruleset"] != PRODUCER_RULESET or
            exact["stratum_id"] != stratum["stratum_id"] or
            exact["proposal_count"] != PROPOSAL_COUNT or
            len(exact["matrix_codes"]) != PROPOSAL_COUNT or
            any(code not in allowed for code in exact["matrix_codes"]) or
            exact["authority_boundaries"] != dict(_FALSE_AUTHORITIES)):
        _reject("symmetry parameter response boundary changed")
    return exact


def build(matrix_codes):
    """Build a test/operator response; repeated proposal slots stay visible."""
    if not isinstance(matrix_codes, (list, tuple)):
        _reject("symmetry parameter response codes are absent")
    stratum = CONSTRUCTOR.stratum_document()
    document = {
        "schema": SCHEMA,
        "authority": AUTHORITY,
        "protocol": PROTOCOL,
        "experiment_key": EXPERIMENT_KEY,
        "arm": ARM,
        "producer_ruleset": PRODUCER_RULESET,
        "stratum_id": stratum["stratum_id"],
        "proposal_count": len(matrix_codes),
        "matrix_codes": list(matrix_codes),
        "authority_boundaries": dict(_FALSE_AUTHORITIES),
    }
    return validate(document)


def main():
    raise SystemExit("library-only untrusted symmetry response contract")


if __name__ == "__main__":
    main()
