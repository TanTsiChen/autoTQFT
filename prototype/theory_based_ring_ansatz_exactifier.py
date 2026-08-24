#!/usr/bin/env python3
"""Exactify one untrusted complete fusion tensor into an N-only candidate.

The input remains a proposal.  This module merely proves the finite
based-ring axioms using the existing exact checker and normalizes the tensor
to the existing scalar ``spec@v3`` N-only causal-search input.  It never
constructs F/R, invokes a category solver, or grants category, novelty,
admission, release, writer, or product authority.
"""

import hashlib
import json
import os
import re

import jsonschema

import based_ring_exact_structure as STRUCTURE
import canonical_identity as CI
import db_schema as DBS
import theory_candidate as CANDIDATE


ANSATZ_SCHEMA = "structured-based-ring-ansatz@v1-candidate"
EXACTIFIER_RULESET = "structured-based-ring-ansatz-exactifier@v1"
_SOURCE_RULESET_PREFIX = EXACTIFIER_RULESET + "/source/"
_SUPPORTED_BLOCKING_PROFILES = frozenset({
    "fusion_category", "braided_fusion_category",
})
_RELATIVE = re.compile(r"^[A-Za-z0-9._/-]+$")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "structured_based_ring_ansatz_v1_candidate.schema.json")


class BasedRingAnsatzExactifierRejected(ValueError):
    """The ansatz or requested output lies outside this narrow bridge."""


class BasedRingAnsatzExactifierUnavailable(RuntimeError):
    """The exact output could not be published without overwriting bytes."""


def _schema_validator():
    try:
        document = CI.loads_exact_json(open(
            SCHEMA_PATH, encoding="utf-8").read())
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise BasedRingAnsatzExactifierUnavailable(
            "structured ansatz schema is unavailable") from exc
    return jsonschema.Draft202012Validator(document)


def _load_ansatz(source_candidate, root):
    try:
        candidate = CANDIDATE.validate_envelope(source_candidate, root=root)
        body = candidate["body"]
        payload = body["payload"]
        requested = body["requested_claim"]
        if (
                payload["kind"] != "structured_ansatz" or
                payload["media_type"] != "application/json" or
                payload["payload_schema"] != ANSATZ_SCHEMA or
                payload["object_coordinate_closure_assertion"] !=
                    "not_claimed" or
                requested["presentation_profile"] != "scalar@v1" or
                requested["blocking_profile"] not in
                    _SUPPORTED_BLOCKING_PROFILES):
            raise BasedRingAnsatzExactifierRejected(
                "source candidate is outside the scalar N-only bridge")
        source_path = CANDIDATE._payload_path(root, payload["file"])
        raw = open(source_path, "rb").read()
        ansatz = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(ansatz) != raw:
            raise BasedRingAnsatzExactifierRejected(
                "structured ansatz is not canonical exact JSON")
        _schema_validator().validate(ansatz)
    except BasedRingAnsatzExactifierRejected:
        raise
    except (
            KeyError, OSError, UnicodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise BasedRingAnsatzExactifierRejected(
            "structured ansatz candidate is invalid") from exc
    return candidate, ansatz


def _compile_spec(ansatz):
    try:
        structure = STRUCTURE.derive(ansatz["fusion_tensor"])
        tensor = structure["fusion_tensor"]
        if any(row[3] != 1 for row in tensor["coefficients"]):
            raise BasedRingAnsatzExactifierRejected(
                "scalar causal search requires multiplicity-free N")
        spec = {
            "schema": DBS.SPEC_V3,
            "indexing": "scalar@v1",
            "ring": ansatz["coefficient_ring"],
            "cat": ansatz["ansatz_key"],
            "labels": list(tensor["labels"]),
            "unit": tensor["unit_label"],
            "N": [list(row) for row in tensor["coefficients"]],
            "F": {},
            "R": {},
            "unrecognised": [],
            "multiplicity_free": True,
        }
        DBS.validate_spec_v3(spec)
    except BasedRingAnsatzExactifierRejected:
        raise
    except (
            KeyError, TypeError, ValueError,
            jsonschema.ValidationError,
            STRUCTURE.BasedRingExactStructureRejected) as exc:
        raise BasedRingAnsatzExactifierRejected(
            "ansatz is not an exact multiplicity-free based ring") from exc
    return spec


def _output_path(root, relative):
    if (
            type(relative) is not str or not relative or
            not _RELATIVE.fullmatch(relative) or
            os.path.isabs(relative)):
        raise BasedRingAnsatzExactifierRejected(
            "exactified output path is not a safe relative path")
    parts = relative.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise BasedRingAnsatzExactifierRejected(
            "exactified output path has a noncanonical component")
    root_real = os.path.realpath(root)
    if not os.path.isdir(root_real):
        raise BasedRingAnsatzExactifierRejected(
            "candidate root must resolve to an existing directory")
    direct = os.path.abspath(os.path.join(root_real, *parts))
    parent = os.path.dirname(direct)
    if (
            os.path.commonpath([root_real, direct]) != root_real or
            not os.path.isdir(parent) or
            os.path.realpath(parent) != parent):
        raise BasedRingAnsatzExactifierRejected(
            "exactified output parent is absent, external, or a symlink")
    if os.path.lexists(direct):
        raise BasedRingAnsatzExactifierUnavailable(
            "exactified output already exists")
    return direct


def exactify_to_n_only_candidate(source_candidate, *, root, output_file):
    """Create one deterministic N-only successor theory candidate.

    The output file is create-new.  Its F/R tables are empty by construction;
    all later category existence work remains assigned to the existing causal
    producer and exact verifier.
    """
    candidate, ansatz = _load_ansatz(source_candidate, root)
    spec = _compile_spec(ansatz)
    raw = CI.canonical_bytes(spec)
    output_path = _output_path(root, output_file)
    try:
        with open(output_path, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise BasedRingAnsatzExactifierUnavailable(
            "exactified N-only output could not be published") from exc

    source_id = candidate["candidate_record_id"]
    source_body = candidate["body"]
    requested = source_body["requested_claim"]
    successor = CANDIDATE.build_envelope(
        root, output_file, "partial_exact_constraints", "application/json",
        DBS.SPEC_V3, source_body["origin"]["coordinate_lane"],
        "deterministic_constructor", _SOURCE_RULESET_PREFIX + source_id,
        requested["presentation_profile"], requested["blocking_profile"],
        requested["blocking_claims"],
        requested["optional_enrichment_profiles"])
    if (
            hashlib.sha256(raw).hexdigest() !=
                successor["body"]["payload"]["sha256"] or
            successor["body"]["payload"]["byte_length"] != len(raw)):
        raise AssertionError("successor candidate lost its exact output bytes")
    return successor


def main():
    raise SystemExit(
        "library-only exactifier; use exactify_to_n_only_candidate")


if __name__ == "__main__":
    main()
