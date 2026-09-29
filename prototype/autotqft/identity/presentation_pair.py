"""Exact matrix pair decisions over two complete positive parents.

The identity owner checks complete original parent proofs and runs decision
plus serialized certificate replay in one native lifetime. It retains the
original pair/kernel/runtime and existing pair/result/replay evidence, not a
new receipt protocol or a copy of its own source tree. Finite partitions consume
those records and complete original parent evidence. Complete
scalar comparisons use the existing SP2 identity owner, without a second
pair execution protocol.

Run known-long native work from an immutable qualified checkout, retaining its
actual Git source and environment with the run. This is the same caller-owned
source lifecycle as other native exact drivers, not a per-candidate source lock.
A pair decision gives no global quotient, category census, admission or product
authority. Persisted replay is not algorithmically independent merely because
it runs in a separate process.
"""

import functools
import hashlib
import math
import os
import subprocess
import time

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.backends import julia_process as PROCESS
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import closed_object as OBJECT
from autotqft.identity import selected_partition as PARTITION


PAIR_SCHEMA = "scientific-exact-presentation-pair@v1-candidate"
PAIR_AUTHORITY = (
    "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer")
PAIR_CANONICALIZER = "autotqft-exact-json@v1"
PAIR_DIGEST_ALGORITHM = "sha256"

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_REPO = os.path.dirname(_HERE)
_PAIR_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_exact_presentation_pair_v1_candidate.schema.json")

_ACCEPTED_PARENT_PROFILES = {
    "fusion_category": {
        "fusion-category-validity@v1",
        "braided-fusion-category-validity@v1",
    },
    "braided_fusion_category": {
        "braided-fusion-category-validity@v1",
    },
}


class PairEquivalenceRejected(ValueError):
    """A pair, parent binding, or exact kernel result was inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _pair_schema_validator():
    with open(_PAIR_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _pair_id(body):
    return "exact-presentation-pair-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-exact-presentation-pair@v1",
        PAIR_SCHEMA,
        body,
    ]))


def validate_exact_presentation_pair(document):
    """Validate the portable no-verdict pair document."""
    try:
        CI.canonical_bytes(document)
        _pair_schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair structural contract failed") from exc
    if document["pair_id"] != _pair_id(document["body"]):
        raise PairEquivalenceRejected(
            "exact presentation-pair identity does not bind its body")
    body = document["body"]
    if body["authority"] != PAIR_AUTHORITY:
        raise PairEquivalenceRejected(
            "exact presentation-pair authority changed")
    try:
        for row in body["members"]:
            REFERENCE.validate(row["subject"])
            REFERENCE.validate(row["parent_receipt"])
    except (TypeError, ValueError, KeyError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair artifact binding is invalid") from exc
    members = body["members"]
    expected = sorted(
        members,
        key=lambda row: (
            row["subject"]["artifact_id"], row["parent_receipt_id"]))
    if members != expected:
        raise PairEquivalenceRejected(
            "exact presentation-pair members are not canonical")
    subject_ids = [row["subject"]["artifact_id"] for row in members]
    parent_ids = [row["parent_receipt_id"] for row in members]
    if ((len(set(subject_ids)) != 2 or len(set(parent_ids)) != 2) and
            members[0] != members[1]):
        raise PairEquivalenceRejected(
            "repeated pair endpoints must name the same complete parent proof")
    for row in members:
        if (
                row["parent_receipt"]["artifact_id"] !=
                row["parent_receipt_id"] or
                row["parent_receipt"]["artifact_schema"] !=
                RECEIPT.SCHEMA):
            raise PairEquivalenceRejected(
                "pair parent-receipt reference differs from its identity")
    profile = body["categorical_profile"]
    if body["member_proposition_profile"] not in (
            _ACCEPTED_PARENT_PROFILES[profile]):
        raise PairEquivalenceRejected(
            "parent proposition is weaker than the requested pair profile")
    return document


def loads_exact_presentation_pair(raw_bytes):
    try:
        document = CI.loads_canonical_document(raw_bytes, "exact presentation-pair")
    except (UnicodeDecodeError, ValueError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair is not a canonical exact JSON object") from exc
    return validate_exact_presentation_pair(document)


def build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile):
    """Select two endpoints, possibly the same proved parent for a self-map."""
    if not isinstance(resolved_family, RECEIPT.SuppliedParents):
        raise PairEquivalenceRejected(
            "pair selection requires checked positive parents")
    if categorical_profile not in _ACCEPTED_PARENT_PROFILES:
        raise PairEquivalenceRejected("unsupported categorical pair profile")
    member_profile = resolved_family.member_proposition_profile
    if member_profile not in _ACCEPTED_PARENT_PROFILES[
            categorical_profile]:
        raise PairEquivalenceRejected(
            "frozen parents do not prove the requested categorical profile")
    rows = []
    try:
        for key in sorted((left_artifact_id, right_artifact_id)):
            receipt = resolved_family.parent_receipt(key)
            rows.append(dict(subject=receipt["body"]["subject"],
                parent_receipt=RECEIPT.document_reference(receipt, primary_only=False),
                parent_receipt_id=receipt["receipt_id"]))
    except KeyError as exc:
        raise PairEquivalenceRejected("pair endpoint is not a supplied positive parent") from exc
    body = {
        "authority": PAIR_AUTHORITY,
        "categorical_profile": categorical_profile,
        "member_proposition_profile": member_profile,
        "members": rows,
        "pair_semantics": "one_unordered_pair_of_proved_presentations",
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": PAIR_SCHEMA,
        "canonicalizer": PAIR_CANONICALIZER,
        "digest_algorithm": PAIR_DIGEST_ALGORITHM,
        "pair_id": _pair_id(body),
        "body": body,
    }
    return validate_exact_presentation_pair(document)


def _runtime_reference(attestation):
    raw = CI.canonical_bytes(attestation)
    return REFERENCE.build(
        attestation["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _expected_parent_evidence(pair):
    body = pair["body"]
    return {
        "proved_parent_receipt_mode": True,
        "frozen_pair_id": pair["pair_id"],
        "frozen_pair_sha256": _sha256(CI.canonical_bytes(pair)),
        "parent_receipt_ids": sorted(
            row["parent_receipt_id"] for row in body["members"]),
        "closed_object_proposition_consumed_from_parent_receipts":
            body["member_proposition_profile"],
        "repeated_object_verification_skipped": True,
        "global_quotient_claimed": False,
    }


def assemble_pair_evidence(resolved_family, pair, *, kernel_artifact, runtime):
    """Return original pair/kernel/runtime references and their exact input bytes.

    This is ordinary evidence data, not a serialized execution capability.
    The caller checks the complete native kernel; readers still check its exact
    subjects, positive parents and certificate. No new persistent format or
    generic receipt is minted.
    """
    pair_raw = CI.canonical_bytes(pair)
    pair_reference = REFERENCE.build(pair["pair_id"], PAIR_SCHEMA, pair_raw)
    kernel_reference, kernel_raw = kernel_artifact
    runtime_reference, runtime_raw = runtime
    bindings = [(pair_reference, pair_raw), kernel_artifact, runtime]
    for member in pair["body"]["members"]:
        key = member["subject"]["artifact_id"]
        bindings.extend((
            (member["subject"], resolved_family.subject_bytes(key)),
            (member["parent_receipt"], CI.canonical_bytes(resolved_family.parent_receipt(key))),
        ))
    artifacts = {}
    for reference, raw in bindings:
        REFERENCE.validate(reference)
        if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise PairEquivalenceRejected("pair evidence bytes differ from their reference")
        if artifacts.setdefault(reference["artifact_id"], raw) != raw:
            raise PairEquivalenceRejected("pair evidence assigns unequal bytes to one identity")
    return dict(pair=pair_reference, kernel=kernel_reference, runtime=runtime_reference), artifacts


# Matrix full-gauge decisions and their persisted certificate replay.
MATRIX_KERNEL_SCHEMA = "matrix-equivalence-pair@proposal-v3"
MATRIX_KERNEL_RULESET = (
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2")
MATRIX_KERNEL_SCOPE = (
    "one_frozen_candidate_one_frozen_reference_only_"
    "no_global_quotient_no_census_no_rule_release")

_MATRIX_DRIVER = "prototype/jl/matrix_equivalence_parent_receipt_driver.jl"

_MATRIX_TERMINAL_PROOFS = {
    "EQUIVALENT": {"EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"},
    "DISTINCT": {
        "EXACT_SELF_BRAIDING_TRACE_EXCLUSION",
        "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION",
    },
}
_MATRIX_OUTCOMES = set(_MATRIX_TERMINAL_PROOFS) | {
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"}
_MATRIX_PAIR_PROPOSITIONS = {
    "fusion_category": (
        "exact-fusion-category-presentation-equivalence@v2-matrix-candidate"),
    "braided_fusion_category": (
        "exact-braided-fusion-category-presentation-equivalence@v2-matrix-candidate"),
}
RELATIVE_COEFFICIENT_HOME_EXPERIMENT = (
    "embedded_relative_candidate@v1")
_COEFFICIENT_HOME_EXPERIMENTS = {
    RELATIVE_COEFFICIENT_HOME_EXPERIMENT}
_COEFFICIENT_HOME_EVIDENCE_FIELDS = {
    "nondefault_coefficient_home_experiment",
    "coefficient_home_construction_requested",
    "coefficient_home_construction_observed",
    "default_coefficient_home_route_changed",
}
_INFER_COEFFICIENT_HOME_EXPERIMENT = object()


class MatrixPairEquivalenceRejected(ValueError):
    """A matrix pair dependency or exact kernel result was inconsistent."""


class MatrixPairEquivalenceUnavailable(RuntimeError):
    """The pinned exact matrix execution environment was unavailable."""


def _matrix_kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "matrix-pair-equivalence-kernel-sha256-" + _sha256(raw),
        MATRIX_KERNEL_SCHEMA, raw), raw


def _expected_subject_binding(raw, role):
    return {
        "schema": "exact-input-byte-binding@proposal-v1",
        "role": role,
        "media_type": "application/json",
        "byte_count": len(raw),
        "digest_algorithm": "sha256",
        "sha256": _sha256(raw),
    }


def matrix_parent_evidence(pair):
    expected = _expected_parent_evidence(pair)
    expected.update({
        "scientific_process_runtime_attested": True,
        "runtime_observation_context": (
            "candidate_equivalence_parent_receipt_process"),
    })
    return expected


def _coefficient_home_evidence(coefficient_home_experiment):
    if coefficient_home_experiment is None:
        return {}
    if coefficient_home_experiment not in _COEFFICIENT_HOME_EXPERIMENTS:
        raise MatrixPairEquivalenceRejected(
            "unsupported matrix coefficient-home experiment")
    return {
        "nondefault_coefficient_home_experiment": True,
        "coefficient_home_construction_requested":
            coefficient_home_experiment,
        "coefficient_home_construction_observed": "NOT_REACHED",
        "default_coefficient_home_route_changed": False,
    }




def validate_matrix_kernel(
        kernel, pair, candidate_raw, reference_raw,
        *, coefficient_home_experiment=
        _INFER_COEFFICIENT_HOME_EXPERIMENT):
    required = {
        "schema", "ruleset", "claim_scope", "outcome",
        "categorical_profile", "proof_kind", "detail", "evidence",
        "subjects",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel fields changed")
    profile = pair["body"]["categorical_profile"]
    if (
            kernel["schema"] != MATRIX_KERNEL_SCHEMA or
            kernel["ruleset"] != MATRIX_KERNEL_RULESET or
            kernel["claim_scope"] != MATRIX_KERNEL_SCOPE or
            kernel["categorical_profile"] != profile or
            kernel["outcome"] not in _MATRIX_OUTCOMES or
            not isinstance(kernel["proof_kind"], str) or
            not isinstance(kernel["detail"], str) or
            not isinstance(kernel["evidence"], dict)):
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel envelope changed")
    outcome = kernel["outcome"]
    proof = kernel["proof_kind"]
    if outcome in _MATRIX_TERMINAL_PROOFS:
        if proof not in _MATRIX_TERMINAL_PROOFS[outcome]:
            raise MatrixPairEquivalenceRejected(
                "terminal matrix pair lacks an exact proof")
        if proof == "EXACT_SELF_BRAIDING_TRACE_EXCLUSION" and profile != "braided_fusion_category":
            raise MatrixPairEquivalenceRejected("self-braiding does not exclude fusion equivalence")
    elif proof in set().union(*_MATRIX_TERMINAL_PROOFS.values()):
        raise MatrixPairEquivalenceRejected(
            "nonterminal matrix pair carries a terminal proof")
    subjects = kernel["subjects"]
    if (
            not isinstance(subjects, dict) or
            set(subjects) != {"schema", "candidate", "reference"} or
            subjects["schema"] !=
                "matrix-equivalence-subject-pair@proposal-v1" or
            subjects["candidate"] !=
                _expected_subject_binding(candidate_raw, "candidate") or
            subjects["reference"] !=
                _expected_subject_binding(reference_raw, "reference")):
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel subject binding changed")
    evidence = kernel["evidence"]
    present_experiment_fields = (
        _COEFFICIENT_HOME_EVIDENCE_FIELDS & set(evidence))
    if present_experiment_fields:
        if present_experiment_fields != _COEFFICIENT_HOME_EVIDENCE_FIELDS:
            raise MatrixPairEquivalenceRejected(
                "matrix coefficient-home experiment evidence is partial")
        requested = evidence[
            "coefficient_home_construction_requested"]
        if (
                requested not in _COEFFICIENT_HOME_EXPERIMENTS or
                evidence["nondefault_coefficient_home_experiment"] is not
                True or
                evidence["default_coefficient_home_route_changed"] is not
                False or
                evidence["coefficient_home_construction_observed"] not in {
                    requested, "QQ", "NOT_REACHED"}):
            raise MatrixPairEquivalenceRejected(
                "matrix coefficient-home experiment evidence changed")
        if (
                coefficient_home_experiment is None or
                (coefficient_home_experiment is not
                 _INFER_COEFFICIENT_HOME_EXPERIMENT and
                 requested != coefficient_home_experiment)):
            raise MatrixPairEquivalenceRejected(
                "matrix coefficient-home experiment request changed")
    elif coefficient_home_experiment not in (
            None, _INFER_COEFFICIENT_HOME_EXPERIMENT):
        raise MatrixPairEquivalenceRejected(
            "matrix coefficient-home experiment evidence is absent")
    expected_evidence = matrix_parent_evidence(pair)
    for key, value in expected_evidence.items():
        if evidence.get(key) != value:
            if proof in {
                    "IMPLEMENTATION_FAILURE", "RUNTIME_UNAVAILABLE",
                    "RUNTIME_FAILURE",
                    "MISSING_KERNEL_ARTIFACT"}:
                return kernel
            raise MatrixPairEquivalenceRejected(
                "matrix pair kernel did not bind its proved parents")
    return kernel


def _matrix_run_kernel(
        candidate_raw, reference_raw, profile, pair_raw, *, environment,
        coefficient_home_experiment=None, operational_timeout_seconds=None,
        supplied_witness=None):
    """One native lifetime for observation, decision and serialized replay."""
    remaining = _remaining_time(operational_timeout_seconds)
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise MatrixPairEquivalenceUnavailable("the selected Julia matrix runtime is unavailable")
    inputs = {"candidate.spec.json": candidate_raw, "reference.spec.json": reference_raw,
              "proved-parent-pair.json": pair_raw}
    if supplied_witness is not None:
        inputs["supplied-witness.json"] = CI.canonical_bytes(supplied_witness)
    with PROCESS.staged_julia_inputs(inputs, prefix="autotqft-matrix-parent-pair-") as temporary:
        path = lambda name: os.path.join(temporary, name)
        output = path("output")
        os.mkdir(output)
        command = PROCESS.JuliaProcessRuntime(julia, project).command(
            os.path.join(_REPO, _MATRIX_DRIVER), path("candidate.spec.json"),
            path("reference.spec.json"), profile, path("proved-parent-pair.json"), output)
        if coefficient_home_experiment is not None:
            command.append(coefficient_home_experiment)
        if supplied_witness is not None:
            command.extend(("--witness", path("supplied-witness.json")))
        failure = None
        try:
            completed = subprocess.run(command, cwd=temporary, env=environment,
                check=False, stdout=subprocess.DEVNULL, stderr=None, timeout=remaining())
            if completed.returncode != 0:
                failure = MatrixPairEquivalenceUnavailable("the exact matrix pair process did not complete")
        except (subprocess.TimeoutExpired, OSError) as exc:
            failure = exc
        # Native work sees only these private immutable input copies.
        for name, raw in inputs.items():
            with open(path(name), "rb") as handle:
                if handle.read() != raw:
                    raise MatrixPairEquivalenceRejected("matrix execution changed a staged exact input")

        def read(name):
            with open(os.path.join(output, name + ".json"), "rb") as handle:
                return handle.read()

        read_failure = None
        try:
            observed = CI.loads_exact_json(read("runtime").decode("utf-8"))
            kernel = CI.loads_exact_json(read("kernel").decode("utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            read_failure = exc
        if read_failure is not None:
            # Raise outside the read-error handler: a secondary missing file
            # must not become the timeout's implicit exception cause.
            if failure is not None:
                raise failure
            raise MatrixPairEquivalenceUnavailable("native matrix execution emitted incomplete runtime/kernel data") from read_failure
        result_raw = replay = None
        if isinstance(kernel, dict) and kernel.get("outcome") in _MATRIX_TERMINAL_PROOFS and failure is None:
            try:
                result_raw = read("result")
                replay = CI.loads_exact_json(read("replay").decode("utf-8"))
            except (OSError, UnicodeDecodeError, ValueError) as exc:
                failure = MatrixPairEquivalenceUnavailable("native matrix execution emitted incomplete certificate replay")
        return observed, kernel, result_raw, replay, failure


def execute_exact_matrix_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile, *, parent_artifacts, environment=None,
        coefficient_home_experiment=None, operational_timeout_seconds=None,
        supplied_witness=None):
    """Decide and replay one complete matrix C7 proposition over proved parents.

    Return diagnostic execution references and their exact bytes; ``record``
    is the existing pair/result/replay record only after complete replay. A
    partial native result may have ``failure`` but never a positive record.
    Original parent-proof dependencies remain the caller's retained evidence.

    An optional full witness names its target artifact, target-to-source label
    map and every target-basis gauge block. The native owner checks it directly;
    failure is nonterminal, without a fallback search or distinctness claim.
    """
    remaining = _remaining_time(operational_timeout_seconds)
    _coefficient_home_evidence(coefficient_home_experiment)
    pair = build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile)
    # A positive receipt label alone is not its complete original proof. This
    # was the old replay entry's obligation; it now precedes the one invocation.
    _resolve_matrix_pair_parents(pair, parent_artifacts)
    pair_raw = CI.canonical_bytes(pair)
    ordered_ids = [
        row["subject"]["artifact_id"]
        for row in pair["body"]["members"]]
    if supplied_witness is not None:
        if (type(supplied_witness) is not dict or set(supplied_witness) != {
                "target_artifact_id", "target_to_source_labels", "target_basis_gauge"} or
                supplied_witness["target_artifact_id"] not in ordered_ids):
            raise MatrixPairEquivalenceRejected("supplied witness must name one selected target and its full gauge")
        supplied_witness = {
            "target_side": "candidate" if supplied_witness["target_artifact_id"] == ordered_ids[0] else "reference",
            "target_to_source_labels": supplied_witness["target_to_source_labels"],
            "target_basis_gauge": supplied_witness["target_basis_gauge"],
        }
    candidate_raw = resolved_family.subject_bytes(ordered_ids[0])
    reference_raw = resolved_family.subject_bytes(ordered_ids[1])

    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
    observed, kernel, result_raw, replay, failure = _matrix_run_kernel(
        candidate_raw, reference_raw, categorical_profile, pair_raw,
        environment=scientific_environment, coefficient_home_experiment=coefficient_home_experiment,
        operational_timeout_seconds=remaining(), supplied_witness=supplied_witness)
    try:
        runtime_attestation = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "candidate_equivalence_parent_receipt_process"),
            operational_timeout_seconds=operational_timeout_seconds,
            native_observation=observed, repo=_REPO)
    except TimeoutError:
        raise
    except (OSError, ValueError) as exc:
        raise MatrixPairEquivalenceUnavailable(
            "the pinned exact matrix runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime_attestation)
    validate_matrix_kernel(
        kernel, pair, candidate_raw, reference_raw,
        coefficient_home_experiment=coefficient_home_experiment)
    execution, artifacts = assemble_pair_evidence(
        resolved_family, pair,
        kernel_artifact=_matrix_kernel_reference(kernel),
        runtime=(runtime_reference, runtime_raw))
    execution["record"] = None
    if kernel["outcome"] in _MATRIX_TERMINAL_PROOFS and failure is None:
        try:
            projected = CI.copy_exact(kernel)
            for key in matrix_parent_evidence(pair):
                projected["evidence"].pop(key)
            if CI.loads_exact_json(result_raw.decode("utf-8")) != projected:
                raise MatrixPairEquivalenceRejected("serialized certificate differs from its decision")
            record, produced = _assemble_matrix_replay(pair, execution["pair"], result_raw, replay)
            remaining()
            if any(key in artifacts and artifacts[key] != raw for key, raw in produced.items()):
                raise MatrixPairEquivalenceRejected("matrix replay changed retained artifact bytes")
            artifacts.update(produced)
            execution["record"] = record
        except (ValueError, TimeoutError) as exc:
            failure = exc
    if failure is not None:
        execution["failure"] = type(failure).__name__
        if isinstance(failure, (MatrixPairEquivalenceRejected, MatrixPairEquivalenceUnavailable)):
            execution["failure"] += ": " + str(failure)
    return execution, artifacts


# Persisted C7 is a separate certificate check, not another decision algorithm.
PROVED_PARENT_REPLAY_SCHEMA = "matrix-equivalence-proved-parent-persisted-replay@proposal-v1"
_REPLAY_RULESET = "equivalence@v2-proved-parent-pair-persisted-replay@proposal-v1"
_REPLAY_SCOPE = (
    "one_serialized_candidate_pair_result_with_two_exact_positive_parents_"
    "proposal_replay_no_rule_release_no_admission_no_identity_"
    "no_global_quotient_no_census_no_writer_no_product")
_REPLAY_KINDS = {
    "EXACT_SELF_BRAIDING_TRACE_EXCLUSION": "FRESH_EXACT_SELF_BRAIDING_TRACE_EXCLUSION",
    "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH": "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
    "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION": "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION",
    "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION": "ALL_MAPS_EXACT_UNIT_IDEAL_ENGINE_FREE_REPLAY",
}


def _replay_binding(reference, role):
    return {"schema": "exact-input-byte-binding@proposal-v1", "role": role,
            "media_type": "application/json", "byte_count": reference["byte_count"],
            "digest_algorithm": "sha256", "sha256": reference["sha256"]}


def _checked_replay_binding(binding, role):
    if (not isinstance(binding, dict) or set(binding) != {
            "schema", "role", "media_type", "byte_count", "digest_algorithm", "sha256"} or
            binding["schema"] != "exact-input-byte-binding@proposal-v1" or
            binding["role"] != role or binding["media_type"] != "application/json" or
            binding["digest_algorithm"] != "sha256"):
        raise MatrixPairEquivalenceRejected("matrix replay changed an exact input binding")
    REFERENCE.validate({
        "schema": REFERENCE.SCHEMA,
        "artifact_id": "matrix-replay-" + role,
        "artifact_schema": "matrix-replay-input@v1",
        "media_type": binding["media_type"], "byte_count": binding["byte_count"],
        "sha256": binding["sha256"]})


def loads_matrix_presentation_artifact(raw, expected_schema):
    """Structural historical read; complete parent validity is a separate join."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix presentation requires exact bytes")
    document = CI.loads_source_json(raw, "matrix presentation", allow_float=True)
    if (expected_schema not in {"spec@v2", "spec@v3"} or not isinstance(document, dict) or
            document.get("schema") != expected_schema):
        raise MatrixPairEquivalenceRejected("matrix presentation changed its profile")
    return document


def loads_pair_result_artifact(raw):
    """Read recorded proposal bytes without promoting their declared result."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix pair result requires exact bytes")
    document = CI.loads_source_json(raw, "matrix pair result", allow_float=True)
    required = {"schema", "ruleset", "claim_scope", "outcome", "categorical_profile",
                "proof_kind", "detail", "evidence"}
    if (not isinstance(document, dict) or set(document) not in (required, required | {"subjects"}) or
            document["schema"] != MATRIX_KERNEL_SCHEMA or document["ruleset"] != MATRIX_KERNEL_RULESET or
            document["claim_scope"] != MATRIX_KERNEL_SCOPE or
            document["categorical_profile"] not in _MATRIX_PAIR_PROPOSITIONS or
            not isinstance(document["outcome"], str) or document["outcome"] not in _MATRIX_OUTCOMES or
            not isinstance(document["proof_kind"], str) or not isinstance(document["detail"], str) or
            not isinstance(document["evidence"], dict)):
        raise MatrixPairEquivalenceRejected("matrix pair result changed its exact envelope")
    if document["outcome"] in _MATRIX_TERMINAL_PROOFS and (
            document["proof_kind"] not in _MATRIX_TERMINAL_PROOFS[document["outcome"]] or "subjects" not in document):
        raise MatrixPairEquivalenceRejected("terminal matrix result lacks its proof or subjects")
    if "subjects" in document:
        subjects = document["subjects"]
        if (not isinstance(subjects, dict) or set(subjects) != {"schema", "candidate", "reference"} or
                subjects["schema"] != "matrix-equivalence-subject-pair@proposal-v1"):
            raise MatrixPairEquivalenceRejected("matrix result subject envelope changed")
        for role in ("candidate", "reference"):
            _checked_replay_binding(subjects[role], role)
    return document


def loads_proved_parent_replay_receipt_artifact(raw):
    """Check the complete recorded replay contract, not current source or a new run."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix replay receipt requires exact bytes")
    receipt = CI.loads_source_json(raw, "matrix replay receipt", allow_float=True)
    required = {"schema", "ruleset", "claim_scope", "replay_state", "detail", "proposal_terminal_replay_valid",
                "replayed_pair_outcome", "replayed_pair_proof_kind", "proof_replay", "bindings", "authority"}
    if (not isinstance(receipt, dict) or set(receipt) != required or
            receipt["schema"] != PROVED_PARENT_REPLAY_SCHEMA or receipt["ruleset"] != _REPLAY_RULESET or
            receipt["claim_scope"] != _REPLAY_SCOPE or receipt["replay_state"] != "EXACT_TERMINAL_REPLAY_VALID" or
            receipt["proposal_terminal_replay_valid"] is not True or not isinstance(receipt["detail"], str)):
        raise MatrixPairEquivalenceRejected("matrix replay has no complete terminal receipt")
    authority = receipt["authority"]
    if (not isinstance(authority, dict) or set(authority) != {
            "released_scientific_verdict", "rule_release", "candidate_admission", "category_identity",
            "global_quotient", "census", "writer", "product_database"} or
            any(value is not False for value in authority.values())):
        raise MatrixPairEquivalenceRejected("matrix replay acquired an unrelated authority")
    bindings = receipt["bindings"]
    if (not isinstance(bindings, dict) or set(bindings) != {
            "candidate", "reference", "serialized_result", "proved_parent_pair", "requested_profile",
            "expected_pair_schema", "expected_pair_ruleset", "expected_pair_claim_scope",
            "expected_proved_parent_pair_schema"} or bindings["requested_profile"] not in _MATRIX_PAIR_PROPOSITIONS or
            bindings["expected_pair_schema"] != MATRIX_KERNEL_SCHEMA or bindings["expected_pair_ruleset"] != MATRIX_KERNEL_RULESET or
            bindings["expected_pair_claim_scope"] != MATRIX_KERNEL_SCOPE or
            bindings["expected_proved_parent_pair_schema"] != PAIR_SCHEMA):
        raise MatrixPairEquivalenceRejected("matrix replay changed its bound proposition")
    for name, role in (("candidate", "candidate"), ("reference", "reference"),
                       ("serialized_result", "serialized_pair_result"), ("proved_parent_pair", "proved_parent_pair")):
        _checked_replay_binding(bindings[name], role)
    outcome, kind, proof = receipt["replayed_pair_outcome"], receipt["replayed_pair_proof_kind"], receipt["proof_replay"]
    if (not isinstance(outcome, str) or not isinstance(kind, str) or
            kind not in _MATRIX_TERMINAL_PROOFS.get(outcome, ()) or not isinstance(proof, dict)):
        raise MatrixPairEquivalenceRejected("matrix replay changed its terminal proof")
    count = proof.get("unit_fixing_based_ring_isomorphism_count_recomputed")
    proposition = proof.get("closed_object_proposition_consumed_from_parent_receipts")
    supplied = kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH" and proof.get("supplied_witness_only") is True
    self_braiding = kind == "EXACT_SELF_BRAIDING_TRACE_EXCLUSION"
    witness = kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
    # Positive witnesses need no exhaustive search. Completed replays may
    # record one; a fresh witness-only replay records no recomputed count.
    if supplied or self_braiding:
        valid_count = count is None
    elif witness:
        valid_count = count is None or type(count) is int and count > 0
    else:
        valid_count = type(count) is int and count >= 0
    if (not valid_count or
            proposition not in _ACCEPTED_PARENT_PROFILES[bindings["requested_profile"]]):
        raise MatrixPairEquivalenceRejected("matrix replay has invalid parent or map accounting")
    expected = {"proof_replay_kind": _REPLAY_KINDS[kind],
                "unit_fixing_based_ring_isomorphism_count_recomputed": count,
                "implementation_independent": False, "proved_parent_receipt_mode": True,
                "repeated_object_verification_skipped": True, "proved_parent_pair_validation_independent": False,
                "closed_object_proposition_consumed_from_parent_receipts": proposition}
    if self_braiding:
        if bindings["requested_profile"] != "braided_fusion_category":
            raise MatrixPairEquivalenceRejected("self-braiding replay has no braided parent premise")
    elif kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH":
        expected["witness_checker_ruleset"] = "equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"
        if supplied:
            expected["supplied_witness_only"] = True
    elif kind == "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION":
        if count != 0:
            raise MatrixPairEquivalenceRejected("based-ring exclusion retained admissible maps")
        expected.update(enumerator_implementation_separate_from_producer=True, parent_loader_independent=False)
    else:
        if count < 1:
            raise MatrixPairEquivalenceRejected("unit-ideal exclusion has no finite map denominator")
        expected.update(unit_ideal_certificates_replayed=count, groebner_engine_independent=True,
                        categorical_proposition_compiler_independent=False)
    if proof != expected or any(type(proof[key]) is not type(value) for key, value in expected.items()):
        raise MatrixPairEquivalenceRejected("matrix replay changed its complete assurance boundary")
    return receipt


def validate_recorded_replay_join(pair, result, receipt, *, pair_reference, result_reference):
    """Join already validated pair/result/replay records at one read boundary.

    The caller resolves exact references and complete positive parents. This
    checks their recorded proposition, not current source or fresh mathematics.
    It also serves the native return path; no digest is recomputed here.
    """
    body = pair["body"]
    references = {"candidate": body["members"][0]["subject"],
                  "reference": body["members"][1]["subject"],
                  "serialized_result": result_reference, "proved_parent_pair": pair_reference}
    supplied = receipt["proof_replay"].get("supplied_witness_only") is True
    if supplied != (result["evidence"].get("witness_search_route") == "SUPPLIED_EXACT_WITNESS_REPLAY"):
        raise MatrixPairEquivalenceRejected("recorded replay changed its supplied-witness scope")
    if supplied and result["evidence"].get("based_ring_isomorphism_count") is not None:
        raise MatrixPairEquivalenceRejected("a supplied witness does not exhaust label maps")
    if (pair_reference["artifact_id"] != pair["pair_id"] or
            pair_reference["artifact_schema"] != PAIR_SCHEMA or
            result_reference["artifact_schema"] != MATRIX_KERNEL_SCHEMA or
            result["outcome"] not in _MATRIX_TERMINAL_PROOFS or
            result["categorical_profile"] != body["categorical_profile"] or
            any(result["subjects"][role] != _replay_binding(references[role], role)
                for role in ("candidate", "reference")) or
            receipt["bindings"]["requested_profile"] != body["categorical_profile"] or
            receipt["replayed_pair_outcome"] != result["outcome"] or
            receipt["replayed_pair_proof_kind"] != result["proof_kind"] or
            receipt["proof_replay"]["closed_object_proposition_consumed_from_parent_receipts"] != body["member_proposition_profile"] or
            any(receipt["bindings"][key] != _replay_binding(reference,
                    "serialized_pair_result" if key == "serialized_result" else key)
                for key, reference in references.items())):
        raise MatrixPairEquivalenceRejected("recorded replay proves a different exact pair proposition")
    return receipt


def _remaining_time(seconds):
    """One optional caller-declared wall budget, never a mathematical cap."""
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise MatrixPairEquivalenceRejected("matrix pair wall budget must be positive and finite")
    deadline = None if seconds is None else time.monotonic() + seconds

    def remaining():
        if deadline is None:
            return None
        value = deadline - time.monotonic()
        if value <= 0:
            raise TimeoutError("selected matrix pair wall budget exhausted; no comparison verdict")
        return value
    return remaining


def _assemble_matrix_replay(pair, pair_reference, result_raw, kernel):
    """Assemble evidence only from this operation's checked native return."""
    body = pair["body"]
    profile = body["categorical_profile"]
    result = loads_pair_result_artifact(result_raw)
    result_reference = REFERENCE.build("matrix-pair-result-sha256-" + _sha256(result_raw),
                                       MATRIX_KERNEL_SCHEMA, result_raw)
    if (not isinstance(kernel, dict) or set(kernel) != {"replay_state", "detail", "proof_replay"} or
            not isinstance(kernel["detail"], str) or not isinstance(kernel["proof_replay"], dict)):
        raise MatrixPairEquivalenceRejected("native matrix replay returned a malformed kernel")
    if kernel["replay_state"] != "EXACT_TERMINAL_REPLAY_VALID":
        raise MatrixPairEquivalenceRejected("native matrix certificate did not replay completely: " + kernel["detail"])
    # Parent validity and portable receipt construction belong to this checked
    # boundary. The native result supplies only the complete C7 proof facts.
    parent_proof = {"proved_parent_receipt_mode": True, "repeated_object_verification_skipped": True,
                    "proved_parent_pair_validation_independent": False,
                    "closed_object_proposition_consumed_from_parent_receipts": body["member_proposition_profile"]}
    proof = dict(kernel["proof_replay"])
    if set(proof) & set(parent_proof):
        raise MatrixPairEquivalenceRejected("matrix certificate kernel acquired parent-validity authority")
    proof.update(parent_proof)
    references = {"candidate": body["members"][0]["subject"], "reference": body["members"][1]["subject"],
                  "serialized_result": result_reference, "proved_parent_pair": pair_reference}
    bindings = {name: _replay_binding(reference, "serialized_pair_result" if name == "serialized_result" else name)
                for name, reference in references.items()}
    bindings.update(requested_profile=profile, expected_pair_schema=MATRIX_KERNEL_SCHEMA,
                    expected_pair_ruleset=MATRIX_KERNEL_RULESET, expected_pair_claim_scope=MATRIX_KERNEL_SCOPE,
                    expected_proved_parent_pair_schema=PAIR_SCHEMA)
    receipt_raw = CI.canonical_bytes({
        "schema": PROVED_PARENT_REPLAY_SCHEMA, "ruleset": _REPLAY_RULESET, "claim_scope": _REPLAY_SCOPE,
        "replay_state": "EXACT_TERMINAL_REPLAY_VALID", "proposal_terminal_replay_valid": True,
        "detail": "the serialized proposal result replayed from exact bound bytes while consuming its positive parent pair",
        "replayed_pair_outcome": result["outcome"], "replayed_pair_proof_kind": result["proof_kind"],
        "proof_replay": proof, "bindings": bindings,
        "authority": {name: False for name in ("released_scientific_verdict", "rule_release", "candidate_admission",
                       "category_identity", "global_quotient", "census", "writer", "product_database")},
    })
    receipt = loads_proved_parent_replay_receipt_artifact(receipt_raw)
    validate_recorded_replay_join(pair, result, receipt,
        pair_reference=pair_reference, result_reference=result_reference)
    receipt_reference = REFERENCE.build(
        "matrix-equivalence-proved-parent-persisted-replay-sha256-" + _sha256(receipt_raw),
        PROVED_PARENT_REPLAY_SCHEMA, receipt_raw)
    return dict(pair=pair_reference, result=result_reference, replay=receipt_reference), {
        result_reference["artifact_id"]: result_raw, receipt_reference["artifact_id"]: receipt_raw}


def _read_pair_artifact(reference, artifacts):
    REFERENCE.validate(reference)
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise MatrixPairEquivalenceRejected("matrix pair lacks a complete evidence dependency") from exc
    if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        raise MatrixPairEquivalenceRejected("matrix pair dependency changed its exact bytes")
    return raw


def _resolve_matrix_parent(member, artifacts, proposition="fusion-category-validity@v1"):
    if member["subject"]["artifact_schema"] not in {
            "complete-exact-nf-presentation@v1", "complete-exact-nfr-presentation@v1", "spec@v3"}:
        raise MatrixPairEquivalenceRejected("matrix selection requires its qualified complete v3 subject domain")
    receipt_raw = _read_pair_artifact(member["parent_receipt"], artifacts)
    receipt = RECEIPT.loads_exact_document(receipt_raw, primary_only=False)
    role = receipt["body"]["verifier_role"]
    if role not in {"primary_exact", "dependent_exact"}:
        raise MatrixPairEquivalenceRejected("matrix parent is not a qualified complete object proof")
    resolve = (OBJECT.resolve_recorded_execution if role == "primary_exact" else
               OBJECT.resolve_recorded_braided_child)
    parent = resolve(receipt_raw,
        lambda ref: _read_pair_artifact(ref, artifacts))
    receipt = parent.receipt
    if (RECEIPT.document_reference(receipt, primary_only=False) != member["parent_receipt"] or
            receipt["body"]["subject"] != member["subject"] or
            receipt["body"]["outcome"] != "PROVED" or
            receipt["body"]["proposition_profile"] != proposition):
        raise MatrixPairEquivalenceRejected("matrix parent proves another complete proposition")
    loads_matrix_presentation_artifact(parent.artifact_bytes(member["subject"]["artifact_id"]), "spec@v3")
    return parent


def _resolve_matrix_pair_parents(pair, artifacts, checked=None):
    """Resolve both full original proofs, independent of an ambient member set."""
    body = pair["body"]
    profile = body["categorical_profile"]
    if body["member_proposition_profile"] not in _ACCEPTED_PARENT_PROFILES[profile]:
        raise MatrixPairEquivalenceRejected("selected matrix parents do not prove the requested profile")
    parents = []
    resolve_missing = checked is None
    if resolve_missing:
        checked = {}
    for member in body["members"]:
        key = member["subject"]["artifact_id"]
        if resolve_missing and key not in checked:
            checked[key] = _resolve_matrix_parent(member, artifacts, body["member_proposition_profile"])
        parent = checked.get(key)
        if (parent is None or parent.receipt["body"]["subject"] != member["subject"] or
                RECEIPT.document_reference(parent.receipt, primary_only=False) != member["parent_receipt"]):
            raise MatrixPairEquivalenceRejected("matrix pair changed an already checked selected parent")
        if parent.receipt["body"]["proposition_profile"] != body["member_proposition_profile"]:
            raise MatrixPairEquivalenceRejected("matrix parent and pair proposition disagree")
        parents.append(parent)
    return tuple(parents)


def _read_matrix_pair_evidence(record, artifacts, checked=None):
    if type(record) is not dict or set(record) != {"pair", "result", "replay"}:
        raise MatrixPairEquivalenceRejected("matrix pair evidence needs its pair, result and replay")
    pair = loads_exact_presentation_pair(_read_pair_artifact(record["pair"], artifacts))
    _resolve_matrix_pair_parents(pair, artifacts, checked)
    if record["replay"]["artifact_schema"] != PROVED_PARENT_REPLAY_SCHEMA:
        raise MatrixPairEquivalenceRejected("matrix pair evidence changed its replay profile")
    result = loads_pair_result_artifact(_read_pair_artifact(record["result"], artifacts))
    replay = loads_proved_parent_replay_receipt_artifact(_read_pair_artifact(record["replay"], artifacts))
    validate_recorded_replay_join(pair, result, replay,
        pair_reference=record["pair"], result_reference=record["result"])
    return dict(pair=pair, result=result, replay=replay)


def read_matrix_pair_evidence(record, artifacts):
    """Read a retained exact pair/result/replay against complete original parents.

    ``record`` contains their three original artifact references. ``artifacts``
    supplies original bytes, not current implementation files. This reader
    checks recorded scientific joins; it neither authenticates arbitrary input
    nor reruns category algebra. No second pair-disposition or category identity
    envelope is needed.
    """
    return _read_matrix_pair_evidence(record, dict(artifacts))




def plan_matrix_partition(selected_subjects, pair_records, artifacts):
    """Plan a finite fusion partition from complete recorded parents and C7.

    Each selected subject names its original ``subject`` and ``parent_receipt``
    references. Every supplied terminal pair is read and joined to that entire
    selection before graph planning, including redundant and contradictory
    pairs. The return is a scientific view, not a new persistent category ID or
    archive format. Original parent/result/replay artifacts remain the evidence.
    """
    artifacts = dict(artifacts)
    members, checked = {}, {}
    for member in selected_subjects:
        if type(member) is not dict or set(member) != {"subject", "parent_receipt"}:
            raise MatrixPairEquivalenceRejected("partition selection changed its subject/parent shape")
        key = member["subject"]["artifact_id"]
        if key in members:
            raise MatrixPairEquivalenceRejected("partition selection repeats a presentation")
        checked[key] = _resolve_matrix_parent(member, artifacts)
        members[key] = CI.copy_exact(member)
    edges, records = [], {}
    for record in pair_records:
        opened = _read_matrix_pair_evidence(record, artifacts, checked)
        pair_members = opened["pair"]["body"]["members"]
        keys = tuple(sorted(row["subject"]["artifact_id"] for row in pair_members))
        for row in pair_members:
            if members.get(row["subject"]["artifact_id"]) != {
                    "subject": row["subject"], "parent_receipt": row["parent_receipt"]}:
                raise MatrixPairEquivalenceRejected("partition pair differs from its selected complete subjects")
        if keys in records:
            raise MatrixPairEquivalenceRejected("partition selection repeats a pair")
        outcome = opened["result"]["outcome"]
        if keys[0] != keys[1]:
            edges.append((*keys, outcome))
        elif outcome != "EQUIVALENT":
            raise MatrixPairEquivalenceRejected("a selected presentation cannot be distinct from itself")
        records[keys] = CI.copy_exact(record)
    planned = PARTITION.plan(members, edges)
    return dict(selected_subjects=[members[key] for key in sorted(members)],
        mathematical_ruleset="equivalence@v2", categorical_profile="fusion_category",
        plan=planned, pair_evidence=[records[key] for key in sorted(records)],
        selected_scope_only=True)
