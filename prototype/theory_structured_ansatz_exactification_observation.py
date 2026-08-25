#!/usr/bin/env python3
"""Record the deterministic structured-ansatz to N-only boundary.

This module composes the existing ``theory-candidate@v1`` envelope and
``theory_based_ring_ansatz_exactifier``.  It does not solve for F/R symbols or
verify a category.  Its only purpose is to make the first stage of a
factorized proposal experiment explicit, byte-bound, and separately
measurable before the expensive causal solver is entered.
"""

import copy
import hashlib
import os

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_candidate as CANDIDATE


SCHEMA = "structured-ansatz-exactification-observation@v1-candidate"
AUTHORITY = (
    "deterministic_based_ring_exactification_observation_"
    "no_category_or_lifecycle_authority")
_DOMAIN = b"autotqft\0structured-ansatz-exactification-observation@v1\0"
_ID_PREFIX = "structured-ansatz-exactification-observation-sha256-"
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "standalone_evidence_authority": False,
}

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "structured_ansatz_exactification_observation_v1_candidate.schema.json")


class StructuredAnsatzObservationRejected(ValueError):
    """The source, successor, or observation crossed this narrow boundary."""


class StructuredAnsatzObservationUnavailable(RuntimeError):
    """The authority-free observation could not be published create-new."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _observation_id(body):
    return _ID_PREFIX + _sha256(_DOMAIN + CI.canonical_bytes(body))


def _schema_validator():
    try:
        raw = open(SCHEMA_PATH, "rb").read()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise StructuredAnsatzObservationUnavailable(
            "exactification observation schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _candidate_reference(candidate):
    raw = CI.canonical_bytes(candidate)
    return {
        "candidate_record_id": candidate["candidate_record_id"],
        "schema": candidate["schema"],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _payload_reference(candidate):
    payload = candidate["body"]["payload"]
    return {
        "kind": payload["kind"],
        "payload_schema": payload["payload_schema"],
        "media_type": payload["media_type"],
        "byte_count": payload["byte_length"],
        "sha256": payload["sha256"],
    }


def _load_output_spec(candidate, root):
    try:
        CANDIDATE.validate_envelope(candidate, root=root)
        payload = candidate["body"]["payload"]
        if (
                payload["kind"] != "partial_exact_constraints" or
                payload["payload_schema"] != DBS.SPEC_V3 or
                payload["media_type"] != "application/json" or
                payload["object_coordinate_closure_assertion"] !=
                    "not_claimed"):
            raise StructuredAnsatzObservationRejected(
                "exactifier successor is not an N-only partial candidate")
        path = CANDIDATE._payload_path(root, payload["file"])
        raw = open(path, "rb").read()
        spec = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(spec) != raw:
            raise StructuredAnsatzObservationRejected(
                "exactifier successor payload is not canonical exact JSON")
        DBS.validate_spec_v3(spec)
    except StructuredAnsatzObservationRejected:
        raise
    except (KeyError, OSError, UnicodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise StructuredAnsatzObservationRejected(
            "exactifier successor could not be reopened") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            not spec["N"] or spec["F"] or spec["R"] or
            spec["unrecognised"] or
            spec["multiplicity_free"] is not True):
        raise StructuredAnsatzObservationRejected(
            "exactifier successor crossed the scalar N-only boundary")
    return spec


def _body(source, successor, spec):
    requested = source["body"]["requested_claim"]
    return {
        "authority": AUTHORITY,
        "stage": "BASED_RING_EXACTIFICATION_RETURNED",
        "source_candidate": _candidate_reference(source),
        "source_payload": _payload_reference(source),
        "exactified_candidate": _candidate_reference(successor),
        "exactified_payload": _payload_reference(successor),
        "requested_claim": copy.deepcopy(requested),
        "exactification": {
            "ruleset": EXACTIFIER.EXACTIFIER_RULESET,
            "based_ring_axioms_exactly_checked": True,
            "multiplicity_free_exactly_checked": True,
            "output_profile": "complete-exact-n-presentation@v1",
            "rank": len(spec["labels"]),
            "nonzero_n_row_count": len(spec["N"]),
            "f_coordinate_count": len(spec["F"]),
            "r_coordinate_count": len(spec["R"]),
        },
        "execution_accounting": {
            "ansatz_exactifier_invocation_count": 1,
            "category_coordinate_solver_invocation_count": 0,
            "category_verifier_invocation_count": 0,
            "independent_replay_invocation_count": 0,
            "f_symbols_solved": False,
            "r_symbols_solved": False,
            "category_validity_evaluated": False,
        },
        "authority_boundaries": copy.deepcopy(_FALSE_AUTHORITIES),
    }


def validate_observation(observation, source_candidate, successor_candidate,
                         *, root):
    try:
        source = CANDIDATE.validate_envelope(
            copy.deepcopy(source_candidate), root=root)
        successor = CANDIDATE.validate_envelope(
            copy.deepcopy(successor_candidate), root=root)
        if source["body"]["payload"]["kind"] != "structured_ansatz":
            raise StructuredAnsatzObservationRejected(
                "observation source is not a structured ansatz")
        spec = _load_output_spec(successor, root)
        expected_body = _body(source, successor, spec)
        exact = copy.deepcopy(observation)
        _schema_validator().validate(exact)
    except StructuredAnsatzObservationRejected:
        raise
    except (KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise StructuredAnsatzObservationRejected(
            "exactification observation is malformed") from exc
    if (
            exact["schema"] != SCHEMA or
            exact["observation_id"] != _observation_id(exact["body"]) or
            exact["body"] != expected_body):
        raise StructuredAnsatzObservationRejected(
            "exactification observation changed its exact stage binding")
    return exact


def exactify_with_observation(source_candidate, *, root, output_file,
                              observation_file):
    """Exactify one ansatz and publish a separate authority-free observation."""
    source = CANDIDATE.validate_envelope(
        copy.deepcopy(source_candidate), root=root)
    if source["body"]["payload"]["kind"] != "structured_ansatz":
        raise StructuredAnsatzObservationRejected(
            "only a structured ansatz can enter exactification observation")
    successor = EXACTIFIER.exactify_to_n_only_candidate(
        source, root=root, output_file=output_file)
    spec = _load_output_spec(successor, root)
    body = _body(source, successor, spec)
    observation = {
        "schema": SCHEMA,
        "observation_id": _observation_id(body),
        "body": body,
    }
    validate_observation(
        observation, source, successor, root=root)
    path = EXACTIFIER._output_path(root, observation_file)
    raw = CI.canonical_bytes(observation)
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise StructuredAnsatzObservationUnavailable(
            "exactification observation could not be published") from exc
    reopened = CI.loads_exact_json(open(path, "rb").read().decode("utf-8"))
    validate_observation(reopened, source, successor, root=root)
    return successor, reopened


def main():
    raise SystemExit(
        "library-only stage; use exactify_with_observation")


if __name__ == "__main__":
    main()
