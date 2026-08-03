"""End-to-end and adversarial controls for the first-positive exact route.

The test exercises real Julia solving and fresh replay.  It also runs the
unchanged all-completions ``ring_runner.jl`` on shared controls so a local
positive cannot drift to private verifier or serialization semantics.
"""

import copy
import glob
import json
import os
import subprocess
import tempfile

import jsonschema

import db_schema as DBS
import discovery_campaign as CAMPAIGN
import first_positive as POSITIVE
import theory_candidate as CANDIDATE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RING_RUNNER = os.path.join(HERE, "jl", "ring_runner.jl")


def _must_fail(action, error_types=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except error_types:
        return
    raise AssertionError("off-contract first-positive artifact was accepted")


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(_canonical_bytes(document))


def _snapshot():
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    tree = subprocess.check_output(
        ["git", "rev-parse", "HEAD^{tree}"],
        cwd=REPO, text=True).strip()
    return {
        "commit_sha": commit,
        "tree_sha": tree,
        "worktree_state": "clean",
    }


def _julia_base():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be set by "
            ".autotqft/env.local")
    return [
        julia,
        "--startup-file=no",
        "--history-file=no",
        "--project=" + project,
    ]


def _campaign(
        root, stem, payload, *, profile="fusion_category",
        presentation="scalar@v1", kind="partial_exact_constraints",
        media_type="application/json", payload_schema="spec@v3"):
    payload_name = "payloads/%s.json" % stem
    payload_path = os.path.join(root, payload_name)
    if isinstance(payload, dict):
        _write_json(payload_path, payload)
    else:
        os.makedirs(os.path.dirname(payload_path), exist_ok=True)
        with open(payload_path, "wb") as handle:
            handle.write(payload)
    candidate = CANDIDATE.build_envelope(
        root,
        payload_name,
        kind,
        media_type,
        payload_schema,
        "category_coordinate",
        "exact_solver",
        "first-positive-test@v1",
        presentation,
        profile,
        ["object_existence"])
    candidate_name = "%s-candidate.json" % stem
    _write_json(os.path.join(root, candidate_name), candidate)
    campaign = CAMPAIGN.build_campaign(
        root, candidate_name, _snapshot(), repo=REPO)
    campaign_path = os.path.join(root, "%s-campaign.json" % stem)
    _write_json(campaign_path, campaign)
    return campaign_path, campaign


def _run_positive(root, stem, campaign_path, timeout=None):
    outdir = os.path.join(root, "runs", stem)
    result = POSITIVE.run(
        campaign_path,
        root=root,
        output_dir=outdir,
        repo=REPO,
        operational_timeout_seconds=timeout)
    POSITIVE.validate_result(
        result,
        campaign_path,
        root=root,
        result_root=outdir,
        repo=REPO)
    return outdir, result


def _replay(
        root, stem, outdir, campaign_path, *, swap_spec_path=None):
    result_path = os.path.join(outdir, POSITIVE.RESULT_FILE)
    replay_path = os.path.join(root, "replays", "%s.json" % stem)
    os.makedirs(os.path.dirname(replay_path), exist_ok=True)
    real_run = POSITIVE.subprocess.run
    swaps = []

    def swapping_run(command, *args, **kwargs):
        if swap_spec_path is None or POSITIVE.REPLAYER not in command:
            return real_run(command, *args, **kwargs)
        frozen_result = command[command.index(POSITIVE.REPLAYER) + 1]
        assert os.path.realpath(frozen_result) != os.path.realpath(result_path)
        original = open(swap_spec_path, "rb").read()
        with open(swap_spec_path, "wb") as handle:
            handle.write(b'{"schema":"swapped-during-replay"}')
        try:
            return real_run(command, *args, **kwargs)
        finally:
            with open(swap_spec_path, "wb") as handle:
                handle.write(original)
            swaps.append(frozen_result)

    POSITIVE.subprocess.run = swapping_run
    try:
        replay = POSITIVE.replay(
            result_path,
            campaign_path,
            root=root,
            output_path=replay_path,
            repo=REPO)
        POSITIVE.validate_replay(
            replay, result_path, campaign_path, root=root, repo=REPO)
    finally:
        POSITIVE.subprocess.run = real_run
    if swap_spec_path is not None:
        assert len(swaps) == 2
    return replay_path, replay


def _run_ring_runner(specification, directory, environment):
    os.makedirs(directory)
    spec_path = os.path.join(directory, "input.json")
    _write_json(spec_path, specification)
    completed = subprocess.run(
        [*_julia_base(), RING_RUNNER, spec_path, directory],
        cwd=REPO,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise AssertionError(
            "ring_runner differential failed: %s" %
            (completed.stdout or completed.stderr).strip())
    return DBS.validate_ring_result(json.load(open(
        os.path.join(directory, "ring_result.json"), encoding="utf-8")))


def _vec_z2(ring="VEC_Z2_FIRST_POSITIVE"):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": ring,
        "cat": "",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
        ],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _semion_f_only():
    document = _vec_z2("SEMION_F_ONLY_FIRST_POSITIVE")
    document["F"] = {
        "x|x|x|x|1|1": {"rat": [-1, 1]},
    }
    return document


def _matrix_partial():
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "MATRIX_PARTIAL_FIRST_POSITIVE",
        "cat": "",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", 2],
        ],
        "F": {
            "x|x|x|x|1|x|1|1|2|2": {"rat": [1, 2]},
        },
        "R": {
            "x|x|x|1|2": {"rat": [1, 1]},
        },
        "unrecognised": [],
        "multiplicity_free": False,
    }


def _rehash(result):
    result["result_id"] = POSITIVE._result_id(result["body"])
    return result


def _forbidden_negative_words(result):
    encoded = json.dumps(result, sort_keys=True).upper()
    assert "NOCAT" not in encoded
    assert '"EMPTY"' not in encoded
    assert '"DISPROVED"' not in encoded


def _forge_solver_archive(source_output, target_output, proposal_raw):
    request = json.load(open(
        os.path.join(source_output, POSITIVE.SOLVER_REQUEST_FILE),
        encoding="utf-8"))
    _write_json(
        os.path.join(target_output, POSITIVE.SOLVER_REQUEST_FILE),
        request)
    digest = POSITIVE._sha256(proposal_raw)
    artifact_id = "first-positive-proposal-sha256-" + digest
    reference = POSITIVE.SV_CONTRACT.artifact_reference(
        artifact_id,
        "complete-exact-scalar-presentation@v1",
        proposal_raw,
        "application/json")
    bundle = POSITIVE.SV_CONTRACT.build_solver_proposal_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=[{
            "proposal_artifact": reference,
            "origin_ids": ["forged-origin"],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "source_blind_discovery",
        }],
        certificate_candidates=[],
        resume_frontiers=[],
        raw_engine_candidates_seen=1,
        complete_presentations_materialized=1,
        all_raw_candidate_dispositions_accounted=False)
    _write_json(
        os.path.join(target_output, POSITIVE.SOLVER_PROPOSAL_BUNDLE_FILE),
        bundle)
    proposal_directory = os.path.join(
        target_output, POSITIVE.SOLVER_PROPOSAL_DIRECTORY)
    os.makedirs(proposal_directory)
    with open(os.path.join(
            proposal_directory, artifact_id + ".json"), "wb") as handle:
        handle.write(proposal_raw)


def _solver_archive(output_directory):
    request = json.load(open(
        os.path.join(output_directory, POSITIVE.SOLVER_REQUEST_FILE),
        encoding="utf-8"))
    bundle = json.load(open(
        os.path.join(
            output_directory, POSITIVE.SOLVER_PROPOSAL_BUNDLE_FILE),
        encoding="utf-8"))
    POSITIVE.SV_CONTRACT.validate_solver_proposal_bundle(bundle, request)
    return request, bundle


def main():
    ring_runner_before = open(RING_RUNNER, "rb").read()
    full_fixture_path = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    full_fixture = json.load(open(full_fixture_path, encoding="utf-8"))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-first-positive-test-") as root:
        # 1. A known full-data presentation must agree positively with the
        # unchanged ring_runner full-data verify-only lane.
        full_campaign_path, full_campaign = _campaign(
            root,
            "full-z3",
            full_fixture,
            profile="braided_fusion_category",
            kind="claimed_exact_presentation")
        full_payload_path = os.path.join(root, "payloads", "full-z3.json")
        real_run = POSITIVE.subprocess.run
        solver_swaps = []

        def swapping_solver_input(command, *args, **kwargs):
            if POSITIVE.RUNNER not in command:
                return real_run(command, *args, **kwargs)
            frozen_input = command[command.index(POSITIVE.RUNNER) + 1]
            assert os.path.realpath(frozen_input) != os.path.realpath(
                full_payload_path)
            original = open(full_payload_path, "rb").read()
            with open(full_payload_path, "wb") as handle:
                handle.write(b'{"schema":"swapped-during-solver"}')
            try:
                return real_run(command, *args, **kwargs)
            finally:
                with open(full_payload_path, "wb") as handle:
                    handle.write(original)
                solver_swaps.append(frozen_input)

        POSITIVE.subprocess.run = swapping_solver_input
        try:
            full_out, full_result = _run_positive(
                root, "full-z3", full_campaign_path)
        finally:
            POSITIVE.subprocess.run = real_run
        assert len(solver_swaps) == 1
        assert full_result["body"]["execution"]["outcome"] == (
            "VERIFIED_POSITIVE"), full_result["body"]["execution"]
        assert full_result["body"]["execution"]["route"] == (
            "supplied_exact_presentation")
        assert not os.path.exists(os.path.join(
            full_out, POSITIVE.SOLVER_PROPOSAL_BUNDLE_FILE))
        assert open(
            os.path.join(full_out, POSITIVE.POSITIVE_SPEC_FILE), "rb").read() == (
                _canonical_bytes(full_fixture))
        full_replay_path, full_replay = _replay(
            root,
            "full-z3",
            full_out,
            full_campaign_path,
            swap_spec_path=os.path.join(
                full_out, POSITIVE.POSITIVE_SPEC_FILE))
        assert full_replay["body"]["replayed"] is True
        environment = CAMPAIGN.source_blind_environment(
            full_campaign, os.environ, root=root, repo=REPO)
        production_full = _run_ring_runner(
            full_fixture,
            os.path.join(root, "ring-runner-full"),
            environment)
        assert production_full["pipeline_status"] == "OK"
        assert production_full["pentagon"]["status"] == "FULL_DATA"
        assert production_full["braidings"][0]["verdict"] not in {
            "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
            "UNRESOLVED", "UNSUPPORTED", "ERROR",
        }

        # 2. A genuinely N-only nontrivial based ring runs the exact scalar
        # solver, exposes one verified F table, and fresh-replays it.  The
        # exposed bytes must occur in the unchanged all-completions runner.
        vec = _vec_z2()
        vec_campaign_path, vec_campaign = _campaign(
            root, "vec-z2-n-only", vec)
        vec_out, vec_result = _run_positive(
            root, "vec-z2-n-only", vec_campaign_path)
        vec_execution = vec_result["body"]["execution"]
        assert vec_execution["outcome"] == "VERIFIED_POSITIVE"
        assert vec_execution["route"] == "scalar_pentagon_first_verified"
        assert vec_execution["verifier"] == {
            "implementation": "Verify.verify_fusion_category",
            "profile": "fusion_category",
            "outcome": "PROVED",
            "detail": "all pentagon equations hold",
        }
        vec_request, vec_bundle = _solver_archive(vec_out)
        assert vec_request["body"]["query_kind"] == "find_one_presentation"
        assert vec_bundle["body"]["execution_outcome"] == "COMPLETED"
        assert vec_bundle["body"]["scientific_verdict"] == "NONE"
        assert vec_bundle["body"]["category_identity_authority"] is False
        _replay(root, "vec-z2-n-only", vec_out, vec_campaign_path)
        production_vec_dir = os.path.join(root, "ring-runner-vec")
        production_vec = _run_ring_runner(
            vec,
            production_vec_dir,
            CAMPAIGN.source_blind_environment(
                vec_campaign, os.environ, root=root, repo=REPO))
        assert production_vec["pipeline_status"] == "OK"
        positive_bytes = open(
            os.path.join(vec_out, POSITIVE.POSITIVE_SPEC_FILE), "rb").read()
        production_f_bytes = [
            open(path, "rb").read()
            for path in glob.glob(os.path.join(
                production_vec_dir, "solved_%s_[0-9]*.json" % vec["ring"]))
            if "_R" not in os.path.basename(path)
        ]
        assert positive_bytes in production_f_bytes

        # Optional supplied braided data remain byte-bound but do not raise or
        # block a fusion-category claim.  The solver completes F, preserves an
        # invalid partial R exactly, and certifies only the fusion profile.
        optional_r = _vec_z2("VEC_Z2_OPTIONAL_R_FIRST_POSITIVE")
        optional_r["R"] = {"x|x|1": {"rat": [0, 1]}}
        optional_r_campaign_path, _ = _campaign(
            root, "vec-z2-optional-r", optional_r)
        optional_r_out, optional_r_result = _run_positive(
            root, "vec-z2-optional-r", optional_r_campaign_path)
        optional_execution = optional_r_result["body"]["execution"]
        assert optional_execution["outcome"] == "VERIFIED_POSITIVE"
        assert optional_execution["route"] == (
            "scalar_pentagon_first_verified")
        assert optional_execution["verifier"]["profile"] == (
            "fusion_category")
        optional_output = json.load(open(
            os.path.join(optional_r_out, POSITIVE.POSITIVE_SPEC_FILE),
            encoding="utf-8"))
        assert optional_output["R"] == optional_r["R"]
        _replay(
            root, "vec-z2-optional-r", optional_r_out,
            optional_r_campaign_path)

        # The same N-only bytes under a claimed-exact envelope assert that
        # this presentation is already coordinate-complete.  They may not be
        # completed into a different presentation under that candidate ID.
        claimed_vec_campaign_path, _ = _campaign(
            root,
            "vec-z2-claimed-exact",
            vec,
            kind="claimed_exact_presentation")
        claimed_vec_out, claimed_vec = _run_positive(
            root, "vec-z2-claimed-exact", claimed_vec_campaign_path)
        assert claimed_vec["body"]["execution"] == {
            "outcome": "UNRESOLVED",
            "route": "not_attempted",
            "reason": "CLAIMED_EXACT_PRESENTATION_DID_NOT_VERIFY",
        }
        assert not os.path.exists(os.path.join(
            claimed_vec_out, POSITIVE.POSITIVE_SPEC_FILE))

        # 3. Complete exact F with no R is not braided-positive until an exact
        # solver-produced R table passes the released braided verifier.
        semion = _semion_f_only()
        semion_campaign_path, _semion_campaign = _campaign(
            root,
            "semion-f-only",
            semion,
            profile="braided_fusion_category")
        semion_out, semion_result = _run_positive(
            root, "semion-f-only", semion_campaign_path)
        semion_execution = semion_result["body"]["execution"]
        assert semion_execution["outcome"] == "VERIFIED_POSITIVE"
        assert semion_execution["route"] == "scalar_hexagon_first_verified"
        assert semion_execution["verifier"]["implementation"] == (
            "Verify.verify_braided")
        semion_output = json.load(open(
            os.path.join(semion_out, POSITIVE.POSITIVE_SPEC_FILE),
            encoding="utf-8"))
        assert semion["R"] == {}
        assert semion_output["R"]
        semion_request, semion_bundle = _solver_archive(semion_out)
        assert semion_request["body"]["query_kind"] == (
            "complete_partial_presentation")
        semion_accounting = semion_bundle["body"][
            "materialization_accounting"]
        assert semion_accounting[
            "complete_presentations_materialized"] >= 2
        assert semion_accounting["distinct_complete_presentations"] == len(
            semion_bundle["body"]["proposals"])
        assert all(
            proposal["verification_state"] == "NOT_YET_VERIFIED"
            for proposal in semion_bundle["body"]["proposals"])
        semion_replay_path, semion_replay = _replay(
            root, "semion-f-only", semion_out, semion_campaign_path)

        claimed_semion_campaign_path, _ = _campaign(
            root,
            "semion-f-only-claimed-exact",
            semion,
            profile="braided_fusion_category",
            kind="claimed_exact_presentation")
        claimed_semion_out, claimed_semion = _run_positive(
            root,
            "semion-f-only-claimed-exact",
            claimed_semion_campaign_path)
        assert claimed_semion["body"]["execution"] == {
            "outcome": "UNRESOLVED",
            "route": "not_attempted",
            "reason": "CLAIMED_EXACT_PRESENTATION_DID_NOT_VERIFY",
        }
        assert not os.path.exists(os.path.join(
            claimed_semion_out, POSITIVE.POSITIVE_SPEC_FILE))

        # Self-consistent hashes are not replay authority.  A forged result
        # and replay over an invalid R=0 presentation pass the structural
        # binding layer but must fail the public validator's new-process exact
        # verifier invocation.
        forged_dir = os.path.join(root, "forged-invalid-replay")
        os.makedirs(forged_dir)
        forged_spec = copy.deepcopy(semion_output)
        forged_spec["R"] = {"x|x|1": {"rat": [0, 1]}}
        forged_spec_path = os.path.join(
            forged_dir, POSITIVE.POSITIVE_SPEC_FILE)
        _write_json(forged_spec_path, forged_spec)
        forged_spec_raw = open(forged_spec_path, "rb").read()
        _forge_solver_archive(semion_out, forged_dir, forged_spec_raw)
        forged_result = copy.deepcopy(semion_result)
        forged_result["body"]["execution"]["output_spec"][
            "file_sha256"] = POSITIVE._sha256(forged_spec_raw)
        forged_result["body"]["execution"]["output_spec"][
            "byte_length"] = len(forged_spec_raw)
        _rehash(forged_result)
        forged_result_path = os.path.join(
            forged_dir, POSITIVE.RESULT_FILE)
        _write_json(forged_result_path, forged_result)
        forged_result_raw = open(forged_result_path, "rb").read()
        POSITIVE.validate_result(
            forged_result,
            semion_campaign_path,
            root=root,
            result_root=forged_dir,
            repo=REPO)
        forged_replay_body = POSITIVE._expected_replay_body(
            forged_result,
            forged_result_raw,
            semion_replay["body"]["runtime_attestation"])
        forged_replay = {
            "schema": POSITIVE.REPLAY_SCHEMA,
            "replay_id": POSITIVE._replay_id(forged_replay_body),
            "body": forged_replay_body,
        }
        POSITIVE._validate_replay_structure(
            forged_replay,
            forged_result_path,
            semion_campaign_path,
            root=root,
            repo=REPO)
        _must_fail(lambda: POSITIVE.validate_replay(
            forged_replay,
            forged_result_path,
            semion_campaign_path,
            root=root,
            repo=REPO))

        # A supplied R table is an exact constraint, not a hint.  If that
        # presentation fails the braided verifier, the route may not discard
        # it and substitute a different solver-produced braiding.
        invalid_supplied_r = copy.deepcopy(semion)
        invalid_supplied_r["ring"] = "INVALID_SUPPLIED_R_FIRST_POSITIVE"
        invalid_supplied_r["R"] = {
            "x|x|1": {"rat": [0, 1]},
        }
        invalid_r_campaign_path, _ = _campaign(
            root,
            "invalid-supplied-r",
            invalid_supplied_r,
            profile="braided_fusion_category")
        invalid_r_out, invalid_r_result = _run_positive(
            root, "invalid-supplied-r", invalid_r_campaign_path)
        assert invalid_r_result["body"]["execution"] == {
            "outcome": "UNRESOLVED",
            "route": "not_attempted",
            "reason": "SUPPLIED_EXACT_CONSTRAINTS_DID_NOT_VERIFY",
        }
        assert not os.path.exists(os.path.join(
            invalid_r_out, POSITIVE.POSITIVE_SPEC_FILE))

        # Rehashing a different, exactly valid braided Vec(Z2) object with the
        # same N cannot satisfy the semion candidate: every supplied exact F/R
        # coordinate must be extended, not merely the based ring preserved.
        alternative = copy.deepcopy(semion_output)
        alternative["ring"] = semion["ring"]
        alternative["cat"] = "different-valid-z2-control"
        alternative["F"] = {
            "x|x|x|x|1|1": {"rat": [1, 1]},
        }
        alternative["R"] = {
            "x|x|1": {"rat": [1, 1]},
        }
        alternative_campaign_path, _ = _campaign(
            root,
            "alternative-z2",
            alternative,
            profile="braided_fusion_category",
            kind="claimed_exact_presentation")
        alternative_out, alternative_result = _run_positive(
            root, "alternative-z2", alternative_campaign_path)
        assert alternative_result["body"]["execution"]["outcome"] == (
            "VERIFIED_POSITIVE")
        _replay(
            root, "alternative-z2", alternative_out,
            alternative_campaign_path)
        attack_root = os.path.join(root, "constraint-substitution-attack")
        os.makedirs(attack_root)
        alternative_raw = open(
            os.path.join(alternative_out, POSITIVE.POSITIVE_SPEC_FILE),
            "rb").read()
        with open(
                os.path.join(attack_root, POSITIVE.POSITIVE_SPEC_FILE),
                "wb") as handle:
            handle.write(alternative_raw)
        substitution = copy.deepcopy(semion_result)
        substitution["body"]["execution"]["output_spec"][
            "file_sha256"] = POSITIVE._sha256(alternative_raw)
        substitution["body"]["execution"]["output_spec"][
            "byte_length"] = len(alternative_raw)
        _rehash(substitution)
        _must_fail(lambda: POSITIVE.validate_result(
            substitution,
            semion_campaign_path,
            root=root,
            result_root=attack_root,
            repo=REPO))

        # 4. Higher refinement and a partial multiplicity presentation remain
        # unresolved.  Neither unsupported capability nor a timeout produces
        # a negative, completeness, distinctness, or quotient verdict.
        refinement_campaign_path, _ = _campaign(
            root,
            "ribbon-unsupported",
            full_fixture,
            profile="ribbon_fusion_category")
        refinement_out, refinement = _run_positive(
            root, "ribbon-unsupported", refinement_campaign_path)
        assert refinement["body"]["execution"] == {
            "outcome": "UNRESOLVED",
            "route": "not_attempted",
            "reason": "BLOCKING_PROFILE_HAS_NO_RELEASED_POSITIVE_ROUTE",
        }
        assert not os.path.exists(os.path.join(
            refinement_out, POSITIVE.POSITIVE_SPEC_FILE))

        matrix_campaign_path, _ = _campaign(
            root,
            "matrix-partial",
            _matrix_partial(),
            profile="braided_fusion_category",
            presentation="multiplicity@v2")
        matrix_out, matrix = _run_positive(
            root, "matrix-partial", matrix_campaign_path)
        assert matrix["body"]["execution"] == {
            "outcome": "UNRESOLVED",
            "route": "not_attempted",
            "reason":
                "MATRIX_SOLVER_NOT_IMPLEMENTED_FOR_PARTIAL_PRESENTATION",
        }
        assert not os.path.exists(os.path.join(
            matrix_out, POSITIVE.POSITIVE_SPEC_FILE))

        timeout_out, timeout = _run_positive(
            root, "vec-timeout", vec_campaign_path, timeout=1e-9)
        assert timeout["body"]["execution"]["outcome"] == "UNRESOLVED"
        assert timeout["body"]["execution"]["reason"] == (
            "OPERATIONAL_TIMEOUT")
        assert not os.path.exists(os.path.join(
            timeout_out, POSITIVE.POSITIVE_SPEC_FILE))
        for unresolved in (
                invalid_r_result, refinement, matrix, timeout):
            _forbidden_negative_words(unresolved)

        # 5. The full-ideal fallback is proposal machinery only.  Even when
        # that route label is selected, the closed result schema admits no
        # atlas count, cover, leaf, certificate, quotient, or exhaustion data.
        atlas_route = copy.deepcopy(vec_result)
        atlas_route["body"]["execution"]["route"] = (
            "scalar_full_ideal_first_verified")
        _rehash(atlas_route)
        POSITIVE.validate_result(
            atlas_route,
            vec_campaign_path,
            root=root,
            result_root=vec_out,
            repo=REPO)
        atlas_leak = copy.deepcopy(atlas_route)
        atlas_leak["body"]["execution"]["atlas_leaf_count"] = 1
        _rehash(atlas_leak)
        _must_fail(lambda: POSITIVE.validate_result(
            atlas_leak,
            vec_campaign_path,
            root=root,
            result_root=vec_out,
            repo=REPO))

        # Binding, authority, verifier, claim-limit, and replay mutations all
        # fail closed even when an attacker recomputes the content ID.
        mutations = []
        stale_campaign = copy.deepcopy(vec_result)
        stale_campaign["body"]["campaign"]["file_sha256"] = "0" * 64
        mutations.append(_rehash(stale_campaign))
        false_verifier = copy.deepcopy(vec_result)
        false_verifier["body"]["execution"]["verifier"]["outcome"] = (
            "DISPROVED")
        mutations.append(_rehash(false_verifier))
        false_completeness = copy.deepcopy(vec_result)
        false_completeness["body"]["claim_limits"][
            "solution_family_exhaustion"] = "CLAIMED"
        mutations.append(_rehash(false_completeness))
        waived_replay = copy.deepcopy(vec_result)
        waived_replay["body"]["fresh_replay"]["carried_by_this_result"] = True
        mutations.append(_rehash(waived_replay))
        for mutation in mutations:
            _must_fail(lambda mutation=mutation: POSITIVE.validate_result(
                mutation,
                vec_campaign_path,
                root=root,
                result_root=vec_out,
                repo=REPO))

        replay_document, _ = POSITIVE._load_exact_file(
            full_replay_path, "first-positive replay")
        stale_replay = copy.deepcopy(replay_document)
        stale_replay["body"]["output_spec"]["file_sha256"] = "0" * 64
        stale_replay["replay_id"] = POSITIVE._replay_id(
            stale_replay["body"])
        _must_fail(lambda: POSITIVE.validate_replay(
            stale_replay,
            os.path.join(full_out, POSITIVE.RESULT_FILE),
            full_campaign_path,
            root=root,
            repo=REPO))

        # No route can write directly into canonical scientific state.
        _must_fail(lambda: POSITIVE.run(
            vec_campaign_path,
            root=root,
            output_dir=os.path.join(REPO, "kb", "positive-test"),
            repo=REPO))

        # Replay carries the same no-writer authority.  Exercise its guard on
        # a temporary repository map so a failed regression can never create
        # a file in the real canonical trees.
        guard_repo = os.path.join(root, "guarded-repository-map")
        for relative in POSITIVE._GUARDED_REPOSITORY_ROOTS:
            os.makedirs(os.path.join(guard_repo, relative), exist_ok=True)
            _must_fail(lambda relative=relative:
                       POSITIVE._guard_output_file(
                           os.path.join(guard_repo, relative, "new.json"),
                           guard_repo))
        safe_parent = os.path.join(guard_repo, "proposals")
        os.makedirs(safe_parent)
        safe_target = os.path.join(safe_parent, "replay.json")
        assert POSITIVE._guard_output_file(
            safe_target, guard_repo) == os.path.abspath(safe_target)
        with open(safe_target, "wb") as handle:
            handle.write(b"occupied")
        _must_fail(lambda: POSITIVE._guard_output_file(
            safe_target, guard_repo))

        outside = os.path.join(root, "outside-guard-map")
        os.makedirs(outside)
        escape = os.path.join(guard_repo, "proposal-link")
        os.symlink(outside, escape)
        _must_fail(lambda: POSITIVE._guard_output_file(
            os.path.join(escape, "escaped.json"), guard_repo))
        into_kb = os.path.join(guard_repo, "kb-link")
        os.symlink(os.path.join(guard_repo, "kb"), into_kb)
        _must_fail(lambda: POSITIVE._guard_output_file(
            os.path.join(into_kb, "aliased.json"), guard_repo))

        # Confirm the public replay entry point invokes the guard before any
        # verifier process or write.
        original_guard = POSITIVE._guard_output_file
        guard_calls = []

        def rejecting_guard(output_path, repo):
            guard_calls.append((output_path, repo))
            raise ValueError("guard invocation control")

        POSITIVE._guard_output_file = rejecting_guard
        try:
            _must_fail(lambda: POSITIVE.replay(
                os.path.join(full_out, POSITIVE.RESULT_FILE),
                full_campaign_path,
                root=root,
                output_path=os.path.join(root, "must-not-write.json"),
                repo=REPO))
        finally:
            POSITIVE._guard_output_file = original_guard
        assert guard_calls == [
            (os.path.join(root, "must-not-write.json"), REPO)]

    assert open(RING_RUNNER, "rb").read() == ring_runner_before
    print(
        "first_positive_test: full-data and N-only production differentials, "
        "real scalar F/R solving, exact fresh replay, refinement/matrix/timeout "
        "UNRESOLVED semantics, atlas-authority exclusion, binding mutations, "
        "and run/replay no-writer boundary pass")


if __name__ == "__main__":
    main()
