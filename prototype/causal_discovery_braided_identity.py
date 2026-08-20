"""Persistent post-freeze identity for one causal braided discovery result.

The source-blind proposal and canonical C4/C5 verification result is written
and freshly reopened before this successor runs one scalar SP2 identity
kernel.  It does not rerun local category algebra.  Own-canon and external
database comparison are separate, possibly asynchronous consumers; they are
not rebuilt once per candidate and are not inferred from an empty lookup.
The nested survivor document remains non-persistable on its own; this outer
result persists a projection of that process-local evidence without granting
standalone durable identity authority.
"""

import argparse
import hashlib
import os

import jsonschema

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import causal_discovery_braided_positive as BRAIDED
import solver_verifier_causal_survivor_identity as SURVIVOR


SCHEMA = "causal-discovery-braided-identity-result@v1-candidate"
AUTHORITY = (
    "one_frozen_archive_qualified_scalar_braided_survivor_exact_sp2_"
    "identity_no_reference_status_no_admission_no_release_no_product")
RESULT_FILE = "causal_discovery_braided_identity_result.json"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_braided_identity_result_v1_candidate.schema.json")

_FALSE_AUTHORITIES = (
    "independent_identity_replay_consumed",
    "solution_family_exhaustion_authority",
    "global_equivalence_quotient_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "census_authority", "genesis_authority",
)


class CausalDiscoveryBraidedIdentityRejected(ValueError):
    """The post-freeze identity input, join, or result is malformed."""


class CausalDiscoveryBraidedIdentityUnavailable(RuntimeError):
    """The configured exact SP2 identity implementation is unavailable."""


class CausalDiscoveryBraidedIdentityDisagreement(RuntimeError):
    """Completed exact post-freeze identity components disagree."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _result_id(body):
    return "causal-discovery-braided-identity-sha256-" + _sha256(
        b"autoTQFT\0causal-discovery-braided-identity@v1\0" +
        _canonical_bytes(body))


def _schema_validator():
    try:
        document = CI.loads_exact_json(open(
            SCHEMA_PATH, encoding="utf-8").read())
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalDiscoveryBraidedIdentityUnavailable(
            "post-freeze identity schema is unavailable") from exc
    return jsonschema.Draft202012Validator(document)


def _implementation_binding():
    files = (
        "prototype/causal_discovery_braided_identity.py",
        "prototype/schemas/"
        "causal_discovery_braided_identity_result_v1_candidate.schema.json",
    )
    rows = []
    for relative in files:
        try:
            raw = open(os.path.join(REPO, relative), "rb").read()
        except OSError as exc:
            raise CausalDiscoveryBraidedIdentityUnavailable(
                "post-freeze identity implementation is unavailable") from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "causal-discovery-braided-identity@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _parent_reference(parent):
    raw = _canonical_bytes(parent)
    return CONTRACT.artifact_reference(
        parent["result_id"], BRAIDED.SCHEMA, raw)


def _expected_archive_binding(summary, row):
    qualification = row["selection_qualification"]
    qualification_raw = _canonical_bytes(qualification)
    return {
        "attempt_id": summary["attempt_id"],
        "terminal": _copy_exact(summary["terminal_reference"]),
        "selection_qualification": CONTRACT.artifact_reference(
            qualification["qualification_id"],
            BRAIDED.ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,
            qualification_raw),
        "presentation": _copy_exact(row["proposal_reference"]),
        "receipt": CONTRACT.document_reference(row["receipt"]),
    }


def _selected_rows(parent):
    selected = parent["body"]["selected"]
    if selected is None:
        return None, None, None, None
    fusion_summary = parent["body"]["fusion_attempt"]
    parent_row = fusion_summary["verification_rows"][
        selected["parent_verification_ordinal"] - 1]
    braided_summary = parent["body"]["braiding_attempts"][
        selected["braiding_attempt_ordinal"] - 1]["attempt"]
    child_row = braided_summary["verification_rows"][
        selected["child_verification_ordinal"] - 1]
    return fusion_summary, parent_row, braided_summary, child_row


def _document(parent, survivor_document):
    positive = parent["body"]["selected"] is not None
    if positive != (survivor_document is not None):
        raise CausalDiscoveryBraidedIdentityRejected(
            "post-freeze identity evidence does not match parent outcome")
    body = {
        "authority": AUTHORITY,
        "parent_discovery_result": _parent_reference(parent),
        "implementation": _implementation_binding(),
        "outcome": "EXACT_IDENTITY_ESTABLISHED" if positive else "UNRESOLVED",
        "reason": None if positive else parent["body"]["reason"],
        "survivor_identity_result": (
            _copy_exact(survivor_document) if positive else None),
        "one_presentation_orbit_identity_established": positive,
        "local_category_algebra_recomputed": False,
        "persistent_artifact_emitted": True,
        "standalone_durable_identity_authority": False,
        "runtime_attestation_bound": False,
        "operational_retry_requires_new_output_root": True,
        "own_canon_status": "NOT_EVALUATED",
        "three_database_status": "NOT_EVALUATED",
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _result_id(body),
        "campaign_id": parent["campaign_id"],
        "campaign_sha256": parent["campaign_sha256"],
        "candidate_record_id": parent["candidate_record_id"],
        "obligation_plan_sha256": parent["obligation_plan_sha256"],
        "body": body,
    }


def _load_parent(result_root):
    path = os.path.join(os.path.realpath(result_root), BRAIDED.RESULT_FILE)
    if os.path.islink(path) or not os.path.isfile(path):
        raise CausalDiscoveryBraidedIdentityRejected(
            "parent discovery result is unavailable")
    try:
        raw = open(path, "rb").read()
        parent = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalDiscoveryBraidedIdentityRejected(
            "parent discovery result could not be read exactly") from exc
    if _canonical_bytes(parent) != raw:
        raise CausalDiscoveryBraidedIdentityRejected(
            "parent discovery result is not canonical exact JSON")
    return parent


def _validate_identity_join(parent, survivor_document):
    try:
        SURVIVOR._validate_document(survivor_document)
    except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
        raise CausalDiscoveryBraidedIdentityUnavailable(
            "stored survivor identity implementation is unavailable") from exc
    except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
        raise CausalDiscoveryBraidedIdentityDisagreement(
            "stored survivor identity components disagree") from exc
    except (
            SURVIVOR.CausalSurvivorIdentityRejected,
            KeyError, TypeError, ValueError) as exc:
        raise CausalDiscoveryBraidedIdentityRejected(
            "stored survivor identity evidence is invalid") from exc
    fusion_summary, parent_row, braided_summary, child_row = _selected_rows(
        parent)
    survivor_body = survivor_document["body"]
    if (
            survivor_body["fusion_archive_binding"] !=
                _expected_archive_binding(fusion_summary, parent_row) or
            survivor_body["braided_archive_binding"] !=
                _expected_archive_binding(braided_summary, child_row) or
            survivor_body["equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2"):
        raise CausalDiscoveryBraidedIdentityRejected(
            "survivor identity crossed its frozen discovery archive")


def _validate_envelope(document, parent):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CausalDiscoveryBraidedIdentityRejected(
            "post-freeze identity schema rejected the result") from exc
    body = document["body"]
    if (
            document["result_id"] != _result_id(body) or
            document["campaign_id"] != parent["campaign_id"] or
            document["campaign_sha256"] != parent["campaign_sha256"] or
            document["candidate_record_id"] != parent["candidate_record_id"] or
            document["obligation_plan_sha256"] !=
                parent["obligation_plan_sha256"] or
            body["authority"] != AUTHORITY or
            body["parent_discovery_result"] != _parent_reference(parent) or
            body["implementation"] != _implementation_binding() or
            body["local_category_algebra_recomputed"] is not False or
            body["persistent_artifact_emitted"] is not True or
            body["standalone_durable_identity_authority"] is not False or
            body["runtime_attestation_bound"] is not False or
            body["operational_retry_requires_new_output_root"] is not True or
            body["own_canon_status"] != "NOT_EVALUATED" or
            body["three_database_status"] != "NOT_EVALUATED" or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise CausalDiscoveryBraidedIdentityRejected(
            "post-freeze identity result crossed its exact scope")
    positive = parent["body"]["selected"] is not None
    if positive:
        if (
                body["outcome"] != "EXACT_IDENTITY_ESTABLISHED" or
                body["reason"] is not None or
                body["one_presentation_orbit_identity_established"] is not
                    True or
                body["survivor_identity_result"] is None):
            raise CausalDiscoveryBraidedIdentityRejected(
                "proved parent lost its exact identity result")
        _validate_identity_join(parent, body["survivor_identity_result"])
    elif (
            body["outcome"] != "UNRESOLVED" or
            body["reason"] != parent["body"]["reason"] or
            body["one_presentation_orbit_identity_established"] is not False or
            body["survivor_identity_result"] is not None):
        raise CausalDiscoveryBraidedIdentityRejected(
            "nonpositive parent acquired identity evidence")
    return document


def validate_immediate_run_output(
        document, campaign_path, *, root, result_root, repo=REPO):
    """Validate new result bytes without archive or SP2 re-execution."""
    parent = _load_parent(result_root)
    BRAIDED.validate_immediate_run_output(
        parent, campaign_path, root=root, result_root=result_root, repo=repo)
    return _validate_envelope(document, parent)


def validate_result(
        document, campaign_path, *, root, result_root, repo=REPO):
    """Freshly reopen the parent archive; never rerun C4, C5, or SP2."""
    parent = _load_parent(result_root)
    BRAIDED.validate_result(
        parent, campaign_path, root=root, result_root=result_root, repo=repo)
    return _validate_envelope(document, parent)


def run(campaign_path, *, root, output_dir, repo=REPO, environment=None):
    """Run source-blind discovery, freeze it, then compute one exact SP2."""
    identity_path = os.path.join(os.path.abspath(output_dir), RESULT_FILE)
    if os.path.lexists(identity_path):
        raise CausalDiscoveryBraidedIdentityRejected(
            "post-freeze identity output already exists")
    captured = {}

    def freeze_identity(parent, fusion, braided, clean_environment):
        if os.path.realpath(output_dir) != os.path.realpath(
                os.path.dirname(identity_path)):
            raise CausalDiscoveryBraidedIdentityRejected(
                "post-freeze output root changed")
        try:
            survivor = SURVIVOR.resolve_braided_survivor_identity(
                fusion, braided, environment=clean_environment)
            captured["survivor"] = SURVIVOR.validate_immediate_result(
                survivor)
        except SURVIVOR.CausalSurvivorIdentityRejected as exc:
            raise CausalDiscoveryBraidedIdentityRejected(
                "frozen survivor is invalid for exact identity") from exc
        except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
            raise CausalDiscoveryBraidedIdentityUnavailable(
                "post-freeze exact identity is unavailable") from exc
        except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
            raise CausalDiscoveryBraidedIdentityDisagreement(
                "post-freeze exact identity components disagree") from exc

    parent = BRAIDED.run(
        campaign_path, root=root, output_dir=output_dir, repo=repo,
        environment=environment, _post_freeze_consumer=freeze_identity,
        _post_freeze_token=BRAIDED._POST_FREEZE_CONSUMER_TOKEN)
    document = _document(parent, captured.get("survivor"))
    try:
        BRAIDED._write_new(identity_path, _canonical_bytes(document))
    except BRAIDED.CausalDiscoveryBraidedPositiveUnavailable as exc:
        raise CausalDiscoveryBraidedIdentityUnavailable(
            "post-freeze identity result could not be written") from exc
    validate_immediate_run_output(
        document, campaign_path, root=root, result_root=output_dir, repo=repo)
    return document


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run or validate one post-freeze braided identity")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("campaign")
    run_parser.add_argument("--root", required=True)
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--repo", default=REPO)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("result")
    validate_parser.add_argument("campaign")
    validate_parser.add_argument("--root", required=True)
    validate_parser.add_argument("--repo", default=REPO)
    arguments = parser.parse_args(argv)
    if arguments.command == "run":
        document = run(
            arguments.campaign, root=arguments.root,
            output_dir=arguments.output_dir, repo=arguments.repo)
    else:
        result_path = os.path.realpath(arguments.result)
        try:
            raw = open(result_path, "rb").read()
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
            raise CausalDiscoveryBraidedIdentityRejected(
                "post-freeze identity result could not be loaded") from exc
        if _canonical_bytes(document) != raw:
            raise CausalDiscoveryBraidedIdentityRejected(
                "post-freeze identity result is not canonical exact JSON")
        validate_result(
            document, arguments.campaign, root=arguments.root,
            result_root=os.path.dirname(result_path), repo=arguments.repo)
    print("causal braided discovery identity: %s (%s)" % (
        document["result_id"], document["body"]["outcome"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
