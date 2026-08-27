#!/usr/bin/env python3
"""Retain one supplied-complete scalar braided candidate outcome.

This is a thin composition over the existing discovery campaign,
``first_positive`` supplied-exact route, fresh verifier replay, and shared
scalar SP2 identity primitive.  It owns no proposer, solver, verifier,
equivalence kernel, database, generic resume layer, writer, or lifecycle
decision.  ``OUTCOME.json`` is published last; an interrupted staging tree is
not a reusable candidate outcome.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import time
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import discovery_candidate_context as CONTEXT
import first_positive as POSITIVE
import solver_verifier_causal_survivor_identity as SURVIVOR_IDENTITY
import solver_verifier_complete_scalar_category_identity as SCALAR_IDENTITY
import solver_verifier_contract as CONTRACT


SCHEMA = "complete-scalar-braided-candidate-outcome@v1-candidate"
ID_PREFIX = "complete-scalar-braided-candidate-outcome-sha256-"
AUTHORITY = (
    "one_supplied_complete_scalar_braided_candidate_verifier_replay_sp2_"
    "outcome_no_assurance_or_lifecycle_authority")
_DOMAIN = b"autoTQFT\0complete-scalar-braided-candidate-outcome@v1\0"
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "complete_scalar_braided_candidate_outcome_v1_candidate.schema.json")
_VERIFICATION = "verification"
_REPLAY_FILE = "fresh_verifier_replay.json"
_KERNEL_FILE = "scalar_sp2_identity_kernel.json"
_OUTCOME_FILE = "OUTCOME.json"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_TEST_TOKEN = object()
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


class CompleteScalarBraidedCandidateOutcomeRejected(ValueError):
    """The supplied-complete outcome or one exact binding changed."""


def _reject(message):
    raise CompleteScalarBraidedCandidateOutcomeRejected(message)


def _emit_progress(phase, state, message):
    """Expose coarse owner stages without supplying evidence or resume state."""
    try:
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "complete_scalar_braided_candidate_outcome",
            "context": "SUPPLIED_COMPLETE_SCALAR_CANDIDATE",
            "phase": phase,
            "unit_kind": "CANDIDATE_OUTCOME_STAGE",
            "unit_id": "candidate",
            "unit_ordinal": 1,
            "unit_count": 1,
            "state": state,
            "message": message,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observed_call(phase, label, function, /, *args, **kwargs):
    _emit_progress(phase, "STARTED", label + " entered")
    started = time.monotonic()
    try:
        returned = function(*args, **kwargs)
    except Exception:
        _emit_progress(
            phase, "FAILED",
            "%s did not return normally; elapsed_seconds=%.3f" %
            (label, time.monotonic() - started))
        raise
    _emit_progress(
        phase, "RETURNED", "%s returned; elapsed_seconds=%.3f" %
        (label, time.monotonic() - started))
    return returned


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return ID_PREFIX + _sha256(_DOMAIN + CI.canonical_bytes(body))


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar outcome value is not exact JSON") from exc


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar outcome schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _reference(artifact_id, artifact_schema, raw):
    try:
        return CONTRACT.artifact_reference(
            artifact_id, artifact_schema, raw,
            media_type="application/json")
    except (KeyError, TypeError, ValueError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar outcome artifact reference is invalid") from exc


def _read_regular_raw(path, label):
    path = Path(path)
    try:
        before = path.lstat()
        if (
                path.is_symlink() or
                not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject(label + " is not one regular leaf")
        raw = path.read_bytes()
        after = path.lstat()
    except CompleteScalarBraidedCandidateOutcomeRejected:
        raise
    except OSError as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            label + " could not be reopened") from exc
    if (
            (before.st_dev, before.st_ino, before.st_size) !=
                (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject(label + " changed while it was read")
    return raw


def _read_exact(path, label):
    raw = _read_regular_raw(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("complete scalar outcome write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except CompleteScalarBraidedCandidateOutcomeRejected:
        raise
    except OSError as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar outcome leaf could not be written") from exc
    return raw


def _fsync_directory(path):
    descriptor = os.open(
        os.fspath(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _load_context(campaign_path, root, repo, loader):
    try:
        context = loader(campaign_path, root=root, repo=repo)
        binding = context["bindings"]["candidate"]
        request = context["request"]
        spec = context["input_document"]
        if (
                binding["payload_kind"] != "claimed_exact_presentation" or
                request["presentation_profile"] != "scalar@v1" or
                request["blocking_profile"] != "braided_fusion_category" or
                spec is None or spec["indexing"] != "scalar@v1"):
            _reject(
                "outcome requires one claimed exact scalar braided spec")
        return context
    except CompleteScalarBraidedCandidateOutcomeRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar outcome campaign input is invalid") from exc


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar outcome fails its strict schema") from exc
    body = document["body"]
    terminal = body["disposition"] == (
        "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
    optional = (
        body["fresh_verifier_replay"], body["verified_spec"],
        body["identity_kernel"], body["braided_category_identity"])
    if (
            document["outcome_id"] != _content_id(body) or
            body["authority"] != AUTHORITY or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            terminal != (
                body["first_positive_outcome"] == "VERIFIED_POSITIVE") or
            terminal != (body["first_positive_reason"] is None) or
            terminal != all(value is not None for value in optional) or
            terminal != body["complete_exact_nfr_retained"] or
            terminal != body["ordinary_verifier_proved"] or
            terminal != body["fresh_process_verifier_replay_proved"] or
            terminal != body["logical_validity_replay_proved"] or
            terminal != body["scalar_sp2_identity_established"]):
        _reject("complete scalar outcome identity or terminal scope changed")
    if not terminal and any(value is not None for value in optional):
        _reject("unresolved complete scalar outcome acquired terminal evidence")
    return document


def _document(context, result, result_raw, *, replay=None, replay_raw=None,
              spec_raw=None, kernel=None, kernel_raw=None):
    execution = result["body"]["execution"]
    terminal = execution["outcome"] == "VERIFIED_POSITIVE"
    if terminal:
        if (
                execution["route"] != "supplied_exact_presentation" or
                any(value is None for value in (
                    replay, replay_raw, spec_raw, kernel, kernel_raw))):
            _reject("terminal complete scalar evidence is incomplete")
        identity = _copy_exact(kernel["semantic_subject"])
        replay_reference = _reference(
            replay["replay_id"], POSITIVE.REPLAY_SCHEMA, replay_raw)
        spec_reference = _reference(
            "complete-scalar-braided-spec-sha256-" + _sha256(spec_raw),
            "complete-exact-nfr-presentation@v1", spec_raw)
        kernel_reference = _reference(
            "complete-scalar-braided-identity-kernel-sha256-" +
                _sha256(kernel_raw),
            SURVIVOR_IDENTITY.KERNEL_SCHEMA, kernel_raw)
        disposition = "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
    else:
        if any(value is not None for value in (
                replay, replay_raw, spec_raw, kernel, kernel_raw)):
            _reject("unresolved complete scalar result acquired successor data")
        identity = replay_reference = spec_reference = kernel_reference = None
        disposition = "UNRESOLVED_NORMAL_RETURN"
    body = {
        "authority": AUTHORITY,
        "campaign": _reference(
            context["campaign"]["campaign_id"],
            context["campaign"]["schema"], context["campaign_raw"]),
        "candidate": _reference(
            context["candidate"]["candidate_record_id"],
            context["candidate"]["schema"], context["candidate_raw"]),
        "first_positive_result": _reference(
            result["result_id"], result["schema"], result_raw),
        "fresh_verifier_replay": replay_reference,
        "verified_spec": spec_reference,
        "identity_kernel": kernel_reference,
        "braided_category_identity": identity,
        "disposition": disposition,
        "first_positive_outcome": execution["outcome"],
        "first_positive_reason": execution.get("reason"),
        "complete_exact_nfr_retained": terminal,
        "ordinary_verifier_proved": terminal,
        "fresh_process_verifier_replay_proved": terminal,
        "logical_validity_replay_proved": terminal,
        "scalar_sp2_identity_established": terminal,
        "claim_selected_assurance_computed": False,
        "external_comparison_computed": False,
        "unresolved_is_not_nonexistence": True,
        "candidate_is_complete_outcome_unit": True,
        "partial_step_reusable": False,
        "published_last_inside_atomic_member": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "outcome_id": _content_id(body),
        "body": body,
    })


def _topology(output, terminal):
    expected = {_VERIFICATION, _OUTCOME_FILE}
    verification_expected = {POSITIVE.RESULT_FILE}
    if terminal:
        expected.update({_REPLAY_FILE, _KERNEL_FILE})
        verification_expected.add(POSITIVE.POSITIVE_SPEC_FILE)
    if {path.name for path in output.iterdir()} != expected:
        _reject("complete scalar outcome root topology changed")
    verification = output / _VERIFICATION
    if verification.is_symlink() or not verification.is_dir():
        _reject("complete scalar verification root changed type")
    if {path.name for path in verification.iterdir()} != verification_expected:
        _reject("complete scalar verification topology changed")
    for name in expected - {_VERIFICATION}:
        path = output / name
        info = path.lstat()
        if path.is_symlink() or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            _reject("complete scalar outcome leaf changed type")
    for path in verification.iterdir():
        info = path.lstat()
        if path.is_symlink() or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            _reject("complete scalar verification leaf changed type")


_STORED_ARTIFACT_FIELDS = (
    "result", "result_raw", "replay", "replay_raw", "spec_raw",
    "kernel", "kernel_raw", "outcome", "outcome_raw",
)


def _read_output_artifacts(output):
    """Read one physical output exactly, without granting scientific validity."""
    output = Path(output).absolute()
    if output.is_symlink() or not output.is_dir():
        _reject("complete scalar outcome root is unavailable")
    verification = output / _VERIFICATION
    result_path = verification / POSITIVE.RESULT_FILE
    result, result_raw = _read_exact(
        result_path, "complete scalar first-positive result")
    try:
        terminal = result["body"]["execution"]["outcome"] == (
            "VERIFIED_POSITIVE")
    except (KeyError, TypeError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar first-positive result scope is invalid") from exc
    _topology(output, terminal)
    replay = replay_raw = spec_raw = kernel = kernel_raw = None
    if terminal:
        replay, replay_raw = _read_exact(
            output / _REPLAY_FILE, "complete scalar fresh replay")
        spec_raw = _read_regular_raw(
            verification / POSITIVE.POSITIVE_SPEC_FILE,
            "complete scalar verified spec")
        kernel, kernel_raw = _read_exact(
            output / _KERNEL_FILE, "complete scalar identity kernel")
    outcome, outcome_raw = _read_exact(
        output / _OUTCOME_FILE, "complete scalar outcome")
    return {
        "output": output,
        "verification": verification,
        "result_path": result_path,
        "terminal": terminal,
        "result": result,
        "result_raw": result_raw,
        "replay": replay,
        "replay_raw": replay_raw,
        "spec_raw": spec_raw,
        "kernel": kernel,
        "kernel_raw": kernel_raw,
        "outcome": outcome,
        "outcome_raw": outcome_raw,
    }


def _expected_from_stored(context, stored):
    return _document(
        context, stored["result"], stored["result_raw"],
        replay=stored["replay"], replay_raw=stored["replay_raw"],
        spec_raw=stored["spec_raw"], kernel=stored["kernel"],
        kernel_raw=stored["kernel_raw"])


def _validate_transaction_staging(
        campaign_path, root, output, repo, operations, *,
        expected_context, expected_artifacts):
    """Check private transaction bytes; this is not a public/scientific reopen."""
    if set(expected_artifacts) != set(_STORED_ARTIFACT_FIELDS):
        _reject("complete scalar staging expectation is incomplete")
    current = _load_context(
        campaign_path, root, repo, operations["context_load"])
    if any(current[field] != expected_context[field] for field in (
            "campaign_raw", "candidate_raw", "payload_raw")):
        _reject("complete scalar campaign input changed during publication")
    stored = _read_output_artifacts(output)
    if any(stored[field] != expected_artifacts[field]
           for field in _STORED_ARTIFACT_FIELDS):
        _reject("complete scalar transaction staging bytes changed")
    if stored["outcome"] != _expected_from_stored(current, stored):
        _reject("complete scalar transaction staging join changed")


def _reopen_core(campaign_path, root, output, repo, operations):
    context = _load_context(
        campaign_path, root, repo, operations["context_load"])
    stored = _read_output_artifacts(output)
    try:
        operations["positive_validate"](
            stored["result"], campaign_path, root=root,
            result_root=os.fspath(stored["verification"]), repo=repo)
    except (KeyError, OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar first-positive result is invalid") from exc
    if stored["terminal"]:
        try:
            operations["replay_validate"](
                stored["replay"], os.fspath(stored["result_path"]),
                campaign_path, root=root, repo=repo)
        except (KeyError, OSError, TypeError, ValueError,
                jsonschema.ValidationError) as exc:
            raise CompleteScalarBraidedCandidateOutcomeRejected(
                "complete scalar fresh replay is invalid") from exc
        if stored["spec_raw"] != context["payload_raw"]:
            _reject("supplied exact verified bytes changed")
        try:
            operations["identity_validate"](
                stored["spec_raw"], stored["kernel"])
        except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            raise CompleteScalarBraidedCandidateOutcomeRejected(
                "complete scalar identity kernel is invalid") from exc
    if stored["outcome"] != _expected_from_stored(context, stored):
        _reject("complete scalar outcome join changed")
    identity = stored["outcome"]["body"]["braided_category_identity"]
    return {
        "outcome_id": stored["outcome"]["outcome_id"],
        "campaign_id": context["campaign"]["campaign_id"],
        "candidate_record_id": context["candidate"]["candidate_record_id"],
        "disposition": stored["outcome"]["body"]["disposition"],
        "braided_category_identity_id": (
            None if identity is None else identity["id"]),
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _fresh_target(output_directory, repo):
    try:
        direct, _resolved = POSITIVE._unguarded_output_path(
            output_directory, repo, "complete scalar outcome")
    except (OSError, TypeError, ValueError) as exc:
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar output path is invalid") from exc
    target = Path(direct)
    parent = target.parent
    if (
            os.path.lexists(os.fspath(target)) or
            parent.is_symlink() or not parent.is_dir()):
        _reject("complete scalar output must be one fresh path")
    return target


def _execute(campaign_path, root, output_directory, repo, environment,
             operations, *, _test_token=None):
    if _test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("complete scalar outcome operations are not production")
    initial = _load_context(
        campaign_path, root, repo, operations["context_load"])
    target = _fresh_target(output_directory, repo)
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-complete-scalar-outcome-",
        dir=os.fspath(target.parent)))
    publication_started = False
    try:
        verification = staging / _VERIFICATION
        result = _observed_call(
            "ORDINARY_VERIFICATION", "shared first-positive verifier",
            operations["positive_run"],
            campaign_path, root=root, output_dir=os.fspath(verification),
            repo=repo)
        result_path = verification / POSITIVE.RESULT_FILE
        stored_result, result_raw = _read_exact(
            result_path, "new complete scalar first-positive result")
        if stored_result != result:
            _reject("new first-positive result differs from stored bytes")
        terminal = result["body"]["execution"]["outcome"] == (
            "VERIFIED_POSITIVE")
        replay = replay_raw = spec_raw = kernel = kernel_raw = None
        if terminal:
            replay = _observed_call(
                "FRESH_VERIFIER_REPLAY", "fresh-process verifier replay",
                operations["replay_run"],
                os.fspath(result_path), campaign_path, root=root,
                output_path=os.fspath(staging / _REPLAY_FILE), repo=repo)
            stored_replay, replay_raw = _read_exact(
                staging / _REPLAY_FILE, "new complete scalar fresh replay")
            if stored_replay != replay:
                _reject("new fresh replay differs from stored bytes")
            spec_raw = _read_regular_raw(
                verification / POSITIVE.POSITIVE_SPEC_FILE,
                "new complete scalar verified spec")
            kernel = _observed_call(
                "LOGICAL_REPLAY_AND_SP2_IDENTITY",
                "shared logical replay and scalar SP2 identity",
                operations["identity_compute"], spec_raw, environment)
            kernel_raw = _write_new(staging / _KERNEL_FILE, kernel)
        outcome = _document(
            initial, result, result_raw, replay=replay,
            replay_raw=replay_raw, spec_raw=spec_raw,
            kernel=kernel, kernel_raw=kernel_raw)
        current = _load_context(
            campaign_path, root, repo, operations["context_load"])
        if any(current[field] != initial[field] for field in (
                "campaign_raw", "candidate_raw", "payload_raw")):
            _reject("complete scalar campaign input changed during execution")
        publication_started = True
        _emit_progress(
            "ATOMIC_OUTCOME_PUBLICATION", "STARTED",
            "root-last outcome publication entered")
        outcome_raw = _write_new(staging / _OUTCOME_FILE, outcome)
        _fsync_directory(staging)
        _validate_transaction_staging(
            campaign_path, root, staging, repo, operations,
            expected_context=initial,
            expected_artifacts={
                "result": result,
                "result_raw": result_raw,
                "replay": replay,
                "replay_raw": replay_raw,
                "spec_raw": spec_raw,
                "kernel": kernel,
                "kernel_raw": kernel_raw,
                "outcome": outcome,
                "outcome_raw": outcome_raw,
            })
        operations["replace"](os.fspath(staging), os.fspath(target))
        _fsync_directory(target.parent)
        reopened = _reopen_core(
            campaign_path, root, target, repo, operations)
        _emit_progress(
            "ATOMIC_OUTCOME_PUBLICATION", "RETURNED",
            "root-last outcome publication returned")
        return reopened
    except CompleteScalarBraidedCandidateOutcomeRejected:
        if publication_started:
            _emit_progress(
                "ATOMIC_OUTCOME_PUBLICATION", "FAILED",
                "root-last outcome publication did not return normally")
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        if publication_started:
            _emit_progress(
                "ATOMIC_OUTCOME_PUBLICATION", "FAILED",
                "root-last outcome publication did not return normally")
        raise CompleteScalarBraidedCandidateOutcomeRejected(
            "complete scalar candidate did not reach one normal outcome") \
            from exc
    finally:
        if staging.exists():
            operations["rmtree"](os.fspath(staging), ignore_errors=True)


_PRODUCTION_OPERATIONS = MappingProxyType({
    "context_load": CONTEXT.load,
    "positive_run": POSITIVE.run,
    "positive_validate": POSITIVE.validate_result,
    "replay_run": POSITIVE.replay,
    "replay_validate": POSITIVE._validate_replay_structure,
    "identity_compute": (
        SCALAR_IDENTITY.compute_complete_scalar_braided_identity_kernel),
    "identity_validate": (
        SCALAR_IDENTITY.validate_complete_scalar_braided_identity_kernel),
    "mkdtemp": tempfile.mkdtemp,
    "replace": os.replace,
    "rmtree": shutil.rmtree,
})


def run_real(campaign_path, *, root, output_directory,
             repo=POSITIVE.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("complete scalar outcome requires the current environment")
    return _execute(
        campaign_path, root, output_directory, repo, configured,
        _PRODUCTION_OPERATIONS)


def reopen(campaign_path, *, root, output_directory, repo=POSITIVE.REPO):
    return _reopen_core(
        campaign_path, root, Path(output_directory).absolute(), repo,
        _PRODUCTION_OPERATIONS)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--campaign")
    parser.add_argument("--root")
    parser.add_argument("--output-directory")
    parser.add_argument("--repo", default=POSITIVE.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "complete scalar braided candidate outcome: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not all((arguments.campaign, arguments.root,
                arguments.output_directory)):
        parser.error("--run-real requires campaign, root, and output")
    print(CI.canonical_json(run_real(
        arguments.campaign, root=arguments.root,
        output_directory=arguments.output_directory, repo=arguments.repo)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
