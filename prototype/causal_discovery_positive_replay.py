"""Fresh independent replay for one causal discovery F-positive candidate.

The source result contains a primary local-verification receipt.  This module
does not trust that Boolean.  It reloads the selected archived spec, converts
the complete scalar coordinates to the matrix transport used by the separate
Atlas F implementation, and runs that implementation in a fresh Julia
process.  The result grants no identity, equivalence, novelty, admission,
release, writer, product, census, or genesis authority.
"""

import argparse
import hashlib
import os

import jsonschema

import canonical_identity as CI
import causal_discovery_positive as POSITIVE
import db_schema as DBS
import discovery_candidate_context as DISCOVERY_CONTEXT
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6 as INDEPENDENT_C6


SCHEMA = "causal-discovery-positive-independent-replay@v1-candidate"
AUTHORITY = (
    "fresh_independent_f_replay_candidate_no_identity_no_novelty_no_"
    "admission_no_release_no_writer_no_product")
RESULT_FILE = "causal_discovery_positive_independent_replay.json"
IMPLEMENTATION_SCHEMA = (
    "causal-discovery-positive-independent-replay-implementation@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_positive_independent_replay_v1_candidate.schema.json")

_COMPONENT_FILES = (
    "prototype/causal_discovery_positive_replay.py",
    "prototype/causal_discovery_positive.py",
    "prototype/discovery_candidate_context.py",
    "prototype/solver_verifier_cr1_independent_c6.py",
    "prototype/solver_verifier_contract.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/jl/scientific_cr1_independent_c6_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v2.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
)

_FALSE_AUTHORITIES = (
    "solution_family_exhaustion_authority", "coverage_authority",
    "equivalence_authority", "identity_authority",
    "category_identity_authority", "novelty_authority",
    "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "scientific_census_authority", "genesis_authority",
)


class CausalDiscoveryReplayRejected(ValueError):
    """A source result, selected spec, replay, or binding is malformed."""


class CausalDiscoveryReplayUnavailable(RuntimeError):
    """The configured independent runtime cannot execute the replay."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _result_id(body):
    return "causal-discovery-positive-replay-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-causal-discovery-positive-replay@v1", SCHEMA, body]))


def _reference(artifact_id, schema, raw, media_type="application/json"):
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _reference_matches(reference, raw, label):
    try:
        expected = _reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalDiscoveryReplayRejected(
            label + " reference is malformed") from exc
    if reference != expected:
        raise CausalDiscoveryReplayRejected(label + " bytes changed")


def _component_reference(relative, raw):
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if relative.endswith(".schema.json") else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    artifact_id = (
        "causal-discovery-replay-component-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-causal-discovery-replay-component@v1",
            relative, _sha256(raw)])))
    return _reference(artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot(repo=REPO):
    components = []
    sources = {}
    for relative in _COMPONENT_FILES:
        path = os.path.join(repo, *relative.split("/"))
        if os.path.islink(path) or not os.path.isfile(path):
            raise CausalDiscoveryReplayUnavailable(
                "independent replay component is unavailable: " + relative)
        raw = open(path, "rb").read()
        sources[relative] = raw
        components.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    body = {
        "authority": (
            "candidate_fresh_independent_atlas_f_kernel_"
            "primary_receipt_not_trusted"),
        "components": components,
        "primary_verify_jl_imported": False,
        "solver_imported": False,
        "equivalence_imported": False,
        "writer_imported": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "implementation_id": (
            "causal-discovery-positive-replay-implementation-sha256-" +
            _sha256(CI.canonical_bytes([
                "autotqft-causal-discovery-positive-replay-implementation@v1",
                body]))),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = _reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA, raw)
    component_closure = sorted(
        (row["artifact"] for row in components),
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, component_closure, sources


def _regular_file(path, label):
    if (
            not isinstance(path, str) or not path or os.path.islink(path) or
            not os.path.isfile(path)):
        raise CausalDiscoveryReplayRejected(
            label + " is absent, non-regular, or a symlink")
    return os.path.realpath(path)


def _matrix_f_transport(spec):
    """Losslessly transport every explicit scalar F coordinate.

    In particular, explicit strict-unit coordinates are not projected away.
    The independent matrix verifier must check that they equal its unit
    reconstruction; a contradictory redundant coordinate is scientific input
    invalidity, not something an adapter may silently discard.
    """
    try:
        DBS.validate_spec_v3(spec)
    except Exception as exc:
        raise CausalDiscoveryReplayRejected(
            "selected replay source is not exact spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != [] or spec["R"] != {}):
        raise CausalDiscoveryReplayRejected(
            "independent F replay requires a complete scalar F-only source")
    labels = list(spec["labels"])
    token = {label: "o%d" % index for index, label in enumerate(labels)}
    n_rows = sorted([
        [token[a], token[b], token[c], value]
        for a, b, c, value in spec["N"] if value > 0
    ])
    f_table = {}
    for key in sorted(spec["F"]):
        parts = key.split("|")
        if len(parts) != 6 or any(part not in token for part in parts):
            raise CausalDiscoveryReplayRejected(
                "selected scalar F key is malformed")
        transported = "|".join(
            [token[part] for part in parts] + ["1", "1", "1", "1"])
        if transported in f_table:
            raise CausalDiscoveryReplayRejected(
                "selected scalar F transport repeats a coordinate")
        f_table[transported] = _copy_exact(spec["F"][key])
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "causal-discovery-independent-parent-bound-f",
        "cat": "candidate-independent-fusion-presentation",
        "labels": [token[label] for label in labels],
        "unit": token[spec["unit"]],
        "N": n_rows,
        "F": f_table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _guard_output(path, repo):
    if not isinstance(path, str) or not path:
        raise CausalDiscoveryReplayRejected("replay output path is absent")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    if os.path.lexists(path):
        raise CausalDiscoveryReplayRejected("replay output already exists")
    repo_root = os.path.realpath(repo)
    for relative in (
            "kb", "rings", "symmetry", "prototype/fixtures", "tasks"):
        guarded = os.path.join(repo_root, relative)
        if os.path.commonpath([guarded, resolved]) == guarded:
            raise CausalDiscoveryReplayRejected(
                "replay output cannot enter scientific state")
    parent = os.path.dirname(resolved)
    os.makedirs(parent, exist_ok=True)
    if os.path.realpath(parent) != parent or direct != resolved:
        raise CausalDiscoveryReplayRejected(
            "replay output traverses a symlink")
    return resolved


def _freeze(source_result_path, campaign_path, *, root, repo=REPO):
    source_result_path = _regular_file(
        source_result_path, "causal positive result")
    source_raw = open(source_result_path, "rb").read()
    try:
        source = CI.loads_exact_json(source_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalDiscoveryReplayRejected(
            "causal positive result is not exact JSON") from exc
    if CI.canonical_bytes(source) != source_raw:
        raise CausalDiscoveryReplayRejected(
            "causal positive result is not canonical exact JSON")
    result_root = os.path.dirname(source_result_path)
    POSITIVE.validate_result(
        source, campaign_path, root=root, result_root=result_root, repo=repo)
    body = source["body"]
    if body["outcome"] != "VERIFIED_POSITIVE":
        raise CausalDiscoveryReplayRejected(
            "only a verified causal positive candidate can replay")
    selected = body["selected"]
    rows = body["attempt"]["verification_rows"]
    row = rows[selected["verification_ordinal"] - 1]
    primary = row["receipt"]
    try:
        CONTRACT.validate_verification_receipt(primary)
    except (TypeError, ValueError) as exc:
        raise CausalDiscoveryReplayRejected(
            "causal positive primary receipt is malformed") from exc
    if (
            primary["body"]["outcome"] != "PROVED" or
            primary["body"]["subject"] != selected["proposal_reference"] or
            row["proposal_reference"] != selected["proposal_reference"]):
        raise CausalDiscoveryReplayRejected(
            "causal positive selection changed its proved archive member")
    output = selected["output_spec"]
    spec_path = _regular_file(
        os.path.join(result_root, output["file"]),
        "selected causal positive spec")
    spec_raw = open(spec_path, "rb").read()
    if (
            output["byte_length"] != len(spec_raw) or
            output["file_sha256"] != _sha256(spec_raw)):
        raise CausalDiscoveryReplayRejected(
            "selected causal positive spec changed")
    try:
        spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
        DBS.validate_spec_v3(spec)
    except (UnicodeDecodeError, ValueError, jsonschema.ValidationError) as exc:
        raise CausalDiscoveryReplayRejected(
            "selected causal positive spec is invalid") from exc
    context = DISCOVERY_CONTEXT.load(campaign_path, root=root, repo=repo)
    return {
        "source": source, "source_raw": source_raw,
        "source_reference": _reference(
            source["result_id"], POSITIVE.SCHEMA, source_raw),
        "result_root": result_root,
        "selected": selected,
        "primary": primary,
        "spec": spec, "spec_raw": spec_raw,
        "context": context,
    }


def _predicate_plan():
    return [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-causal-selected-scalar-transport-binding@v1",
    }, {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "independent-exact-fusion-category-validity@v1",
    }]


def _execute_once(frozen, *, repo=REPO, environment=None):
    (
        implementation, implementation_raw, implementation_ref, components,
        sources,
    ) = _implementation_snapshot(repo)
    primary_implementation = frozen["primary"]["body"]["implementation"]
    if primary_implementation["artifact_id"] == implementation_ref[
            "artifact_id"]:
        raise CausalDiscoveryReplayRejected(
            "primary implementation was presented as independent replay")
    transport = _matrix_f_transport(frozen["spec"])
    transport_raw = CI.canonical_bytes(transport)
    transport_ref = _reference(
        "causal-discovery-independent-f-transport-sha256-" +
        _sha256(transport_raw), INDEPENDENT_C6.F_TRANSPORT_SCHEMA,
        transport_raw)

    clean = CAMPAIGN.source_blind_environment(
        frozen["context"]["campaign"],
        os.environ if environment is None else environment,
        root=frozen["context"]["candidate_root"], repo=repo)
    try:
        runtime = RUNTIME.observe(
            clean, observation_context=RUNTIME.OBSERVATION_CONTEXT,
            operational_timeout_seconds=None, repo=repo)
    except (OSError, ValueError) as exc:
        raise CausalDiscoveryReplayUnavailable(
            "independent replay runtime could not be attested") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_ref = _reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    math = INDEPENDENT_C6._run_math(
        transport_raw, "fusion_category", runtime,
        implementation_snapshot=sources, environment=clean)
    try:
        INDEPENDENT_C6.validate_math_result(math, "fusion_category")
    except (TypeError, ValueError) as exc:
        raise CausalDiscoveryReplayRejected(
            "independent replay math result is invalid") from exc
    if math["outcome"] == "IMPLEMENTATION_FAILURE":
        raise CausalDiscoveryReplayUnavailable(
            "independent F implementation was operationally unavailable")
    if math["outcome"] != "PROVED":
        raise CausalDiscoveryReplayRejected(
            "independent F implementation disagreed with the selected member")
    math_raw = CI.canonical_bytes(math)
    math_ref = _reference(
        "causal-discovery-independent-f-math-sha256-" + _sha256(math_raw),
        INDEPENDENT_C6.MATH_SCHEMA, math_raw)
    trace = [{
        "predicate_id": "contract", "outcome": "PROVED",
        "evidence_artifacts": [transport_ref],
    }, {
        "predicate_id": "fusion_coherence", "outcome": "PROVED",
        "evidence_artifacts": [math_ref],
    }]
    independent_receipt = CONTRACT.build_independent_object_receipt(
        subject=frozen["selected"]["proposal_reference"],
        proposition_profile="fusion-category-validity@v1",
        verification_route_profile=(
            "causal-discovery-fresh-independent-matrix-fusion@v1"),
        runtime_contract=runtime_ref,
        implementation=implementation_ref,
        component_closure=components,
        primary_receipt_id=frozen["primary"]["receipt_id"],
        primary_implementation_id=primary_implementation["artifact_id"],
        predicate_plan=_predicate_plan(), execution_trace=trace,
        outcome="PROVED")
    return {
        "implementation": implementation,
        "implementation_reference": implementation_ref,
        "implementation_raw": implementation_raw,
        "runtime": runtime,
        "runtime_reference": runtime_ref,
        "transport": transport,
        "transport_reference": transport_ref,
        "math_result": math,
        "math_result_reference": math_ref,
        "independent_receipt": independent_receipt,
    }


def _body(frozen, execution):
    body = {
        "authority": AUTHORITY,
        "source_result": frozen["source_reference"],
        "campaign_id": frozen["source"]["campaign_id"],
        "candidate_record_id": frozen["source"]["candidate_record_id"],
        "selected_proposal": _copy_exact(
            frozen["selected"]["proposal_reference"]),
        "selected_spec_sha256": _sha256(frozen["spec_raw"]),
        "primary_receipt": _copy_exact(frozen["primary"]),
        "implementation": _copy_exact(execution["implementation"]),
        "runtime": _copy_exact(execution["runtime"]),
        "transport": _copy_exact(execution["transport"]),
        "math_result": _copy_exact(execution["math_result"]),
        "independent_receipt": _copy_exact(
            execution["independent_receipt"]),
        "fresh_independent_process": True,
        "primary_verifier_imported_by_math_kernel": False,
        "solver_invoked": False,
    }
    body.update({field: False for field in _FALSE_AUTHORITIES})
    return body


def build_replay(source_result_path, campaign_path, *, root, repo=REPO,
                 environment=None):
    frozen = _freeze(
        source_result_path, campaign_path, root=root, repo=repo)
    execution = _execute_once(
        frozen, repo=repo, environment=environment)
    body = _body(frozen, execution)
    document = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "replay_id": _result_id(body),
        "body": body,
    }
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CausalDiscoveryReplayRejected(
            "generated independent replay violates its schema") from exc
    return document


def _schema_validator():
    try:
        schema = CI.loads_exact_json(open(
            SCHEMA_PATH, encoding="utf-8").read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalDiscoveryReplayUnavailable(
            "independent replay schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_immediate_builder_output(
        document, source_result_path, campaign_path, *, root, repo=REPO):
    """Check an immediately returned exact-builder result without new algebra.

    This is deliberately *not* a reusable independent-replay validator.  Its
    only caller is the agent action that has just executed the frozen builder
    and observed its normal return.  It checks the complete recorded binding
    and evidence structure, but it cannot turn an arbitrary stored ``PROVED``
    transcript into theorem authority.  Any later consumer of persisted
    evidence must call :func:`validate_replay`, which runs the independent
    mathematics afresh.
    """
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CausalDiscoveryReplayRejected(
            "independent replay schema rejected the document") from exc
    if document["replay_id"] != _result_id(document["body"]):
        raise CausalDiscoveryReplayRejected(
            "independent replay identity is stale")
    body = document["body"]
    if body["authority"] != AUTHORITY or any(
            body[field] is not False for field in _FALSE_AUTHORITIES):
        raise CausalDiscoveryReplayRejected(
            "independent replay crossed an authority ceiling")
    frozen = _freeze(
        source_result_path, campaign_path, root=root, repo=repo)
    expected_source = frozen["source_reference"]
    if (
            body["source_result"] != expected_source or
            body["campaign_id"] != frozen["source"]["campaign_id"] or
            body["candidate_record_id"] !=
                frozen["source"]["candidate_record_id"] or
            body["selected_proposal"] !=
                frozen["selected"]["proposal_reference"] or
            body["selected_spec_sha256"] != _sha256(frozen["spec_raw"]) or
            body["primary_receipt"] != frozen["primary"]):
        raise CausalDiscoveryReplayRejected(
            "independent replay changed its causal source binding")
    implementation, _raw, _ref, _components, _sources = (
        _implementation_snapshot(repo))
    if body["implementation"] != implementation:
        raise CausalDiscoveryReplayRejected(
            "independent replay implementation changed")
    expected_transport = _matrix_f_transport(frozen["spec"])
    if body["transport"] != expected_transport:
        raise CausalDiscoveryReplayRejected(
            "independent replay transport changed")
    try:
        RUNTIME.validate_live(body["runtime"], repo=repo)
        INDEPENDENT_C6.validate_math_result(
            body["math_result"], "fusion_category")
        CONTRACT.validate_verification_receipt(body["independent_receipt"])
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CausalDiscoveryReplayRejected(
            "independent replay evidence is malformed") from exc
    if body["math_result"]["outcome"] != "PROVED":
        raise CausalDiscoveryReplayRejected(
            "recorded independent replay is not a positive result")

    transport_raw = CI.canonical_bytes(expected_transport)
    transport_ref = _reference(
        "causal-discovery-independent-f-transport-sha256-" +
        _sha256(transport_raw), INDEPENDENT_C6.F_TRANSPORT_SCHEMA,
        transport_raw)
    runtime_raw = CI.canonical_bytes(body["runtime"])
    runtime_ref = _reference(
        body["runtime"]["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    math_raw = CI.canonical_bytes(body["math_result"])
    math_ref = _reference(
        "causal-discovery-independent-f-math-sha256-" + _sha256(math_raw),
        INDEPENDENT_C6.MATH_SCHEMA, math_raw)
    expected_receipt = CONTRACT.build_independent_object_receipt(
        subject=frozen["selected"]["proposal_reference"],
        proposition_profile="fusion-category-validity@v1",
        verification_route_profile=(
            "causal-discovery-fresh-independent-matrix-fusion@v1"),
        runtime_contract=runtime_ref,
        implementation=_ref,
        component_closure=_components,
        primary_receipt_id=frozen["primary"]["receipt_id"],
        primary_implementation_id=frozen["primary"]["body"][
            "implementation"]["artifact_id"],
        predicate_plan=_predicate_plan(),
        execution_trace=[{
            "predicate_id": "contract", "outcome": "PROVED",
            "evidence_artifacts": [transport_ref],
        }, {
            "predicate_id": "fusion_coherence", "outcome": "PROVED",
            "evidence_artifacts": [math_ref],
        }],
        outcome="PROVED")
    expected = _body(frozen, {
        "implementation": implementation,
        "runtime": body["runtime"],
        "transport": expected_transport,
        "math_result": body["math_result"],
        "independent_receipt": expected_receipt,
    })
    if body != expected:
        raise CausalDiscoveryReplayRejected(
            "immediate replay output changed its exact binding")
    return document


def validate_replay(document, source_result_path, campaign_path, *, root,
                    repo=REPO, environment=None):
    """Freshly re-execute a persisted candidate's independent mathematics."""
    validate_immediate_builder_output(
        document, source_result_path, campaign_path, root=root, repo=repo)
    frozen = _freeze(
        source_result_path, campaign_path, root=root, repo=repo)
    body = document["body"]
    fresh = _execute_once(frozen, repo=repo, environment=environment)
    expected = _body(frozen, fresh)
    # This candidate is deliberately bound to the exact current runtime and
    # implementation.  A different environment is operationally ineligible;
    # it does not reinterpret or migrate the scientific receipt.
    if body != expected:
        raise CausalDiscoveryReplayRejected(
            "fresh independent replay changed its exact evidence")
    return document


def replay(source_result_path, campaign_path, *, root, output_path, repo=REPO,
           environment=None):
    output_path = _guard_output(output_path, repo)
    document = build_replay(
        source_result_path, campaign_path, root=root, repo=repo,
        environment=environment)
    validate_immediate_builder_output(
        document, source_result_path, campaign_path, root=root, repo=repo)
    raw = CI.canonical_bytes(document)
    with open(output_path, "xb") as handle:
        handle.write(raw)
    return document


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="freshly replay one causal discovery F-positive candidate")
    sub = parser.add_subparsers(dest="command", required=True)
    replay_parser = sub.add_parser("replay")
    replay_parser.add_argument("source_result")
    replay_parser.add_argument("campaign")
    replay_parser.add_argument("--root", required=True)
    replay_parser.add_argument("--output", required=True)
    replay_parser.add_argument("--repo", default=REPO)
    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("replay")
    validate_parser.add_argument("source_result")
    validate_parser.add_argument("campaign")
    validate_parser.add_argument("--root", required=True)
    validate_parser.add_argument("--repo", default=REPO)
    args = parser.parse_args(argv)
    if args.command == "replay":
        document = replay(
            args.source_result, args.campaign, root=args.root,
            output_path=args.output, repo=args.repo)
    else:
        path = _regular_file(args.replay, "independent replay")
        raw = open(path, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(document) != raw:
            raise CausalDiscoveryReplayRejected(
                "independent replay is not canonical exact JSON")
        validate_replay(
            document, args.source_result, args.campaign,
            root=args.root, repo=args.repo)
    print("causal discovery independent replay: %s" % document["replay_id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
