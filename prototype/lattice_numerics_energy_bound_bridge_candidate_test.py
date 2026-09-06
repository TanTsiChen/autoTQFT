#!/usr/bin/env python3
"""Bridge controls: hu-style artifact envelope emission, payload hashing, and replay."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import lattice_numerics_energy_bound_bridge_candidate as BR
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP
import sos_dmrg_comparison_candidate as C


ROOT = Path(__file__).resolve().parents[1]
ENVELOPE_SCHEMA = ROOT / "prototype" / "schemas" / "external" / "lattice_numerics" / "artifact-base-v1.schema.json"
# The saved 4x4 toric-code DMRG run on origin/xiao_update reported these sorted physical energies.
DMRG_4X4_ENERGIES = [-32.00000000000006, -32.00000000000003, -32.00000000000003, -32.00000000000003,
                     -28.000000000000114, -28.000000000000057, -28.00000000000005, -28.00000000000002,
                     -28.000000000000004, -28.0, -27.99999999999997, -27.99999999999907]


def _expect_rejected(callback) -> None:
    try:
        callback()
    except (BR.EnergyBoundBridgeRejected, SDP.SDPGroundEnergyRejected, PH.PauliHamiltonianRejected):
        return
    raise AssertionError("invalid bridge input was accepted")


def _toric(size):
    binding = {"source_kind": "builtin", "model_id": "toric_code", "source_uri": None,
               "model_snapshot_sha256": "c" * 64, "model_parameters": {"Lx": size, "Ly": size, "J_e": 1, "J_m": 1}}
    base = PH.toric_code(size, size)
    return PH.make_hamiltonian(
        base["body"]["subject"]["site_labels"],
        [(PH.parse_rational(t["coefficient"]), t["pauli_word"]) for t in base["body"]["subject"]["terms"]],
        family="toric-code", geometry=base["body"]["model_profile"]["geometry"], boundary="periodic",
        parameters={"J_star": 1, "J_plaquette": 1}, model_binding=binding)


def prepare_common_run(root, hamiltonian, scope, *, run_id="common-stage", method="ed"):
    """Small normalized run with a directly cited model-contract dependency."""
    run = "lattice_numerics/work/test-model/%s/%s" % (method, run_id)
    model = b"# Test model\nExact finite operator; see [operator](lattice_contract/operator.md).\n"
    contract = b"# Operator\nPauli normalization and explicit number scope.\n"
    snapshot = run + "/inputs/model"
    BR.run_file(root, snapshot + "/lattice_contract/operator.md").parent.mkdir(parents=True)
    BR.run_file(root, snapshot + "/model.md").write_bytes(model)
    BR.run_file(root, snapshot + "/lattice_contract/operator.md").write_bytes(contract)
    bundle = hashlib.sha256((hashlib.sha256(contract).hexdigest() + "  lattice_contract/operator.md\n" +
                             hashlib.sha256(model).hexdigest() + "  model.md\n").encode()).hexdigest()
    h = copy.deepcopy(hamiltonian)
    h["body"]["model_binding"] = None
    BR.run_file(root, run + "/inputs/exact_hamiltonian.json").write_bytes(CI.canonical_bytes(h))
    BR.run_file(root, run + "/inputs/energy_scope.json").write_bytes(CI.canonical_bytes(scope))
    config = '''schema_version = "%s-run-config-v2"
[run]
run_id = "%s"
method = "%s"
execution_stage = "smoke"
run_directory = "%s"
[model_source]
kind = "external"
opaque_source_id = "test-source"
snapshot_path = "%s/model.md"
sha256 = "%s"
[workflow]
workflow_id = "ed-spectrum"
workflow_version = "v1"
manifest_path = "lattice_numerics/workflows/ed/manifest.toml"
plan_path = "%s/inputs/plan.toml"
required_artifact_types = ["low-energy-spectrum-v1"]
optional_artifact_types = []
[resource]
profile_id = "small-cpu"
probe_id = "test-probe"
environment_id = "ed-python"
backend = "dense"
[outputs.spectrum]
artifact_type = "low-energy-spectrum-v1"
metadata_path = "%s/outputs/low_energy_spectrum.json"
''' % (method, run_id, method, run, snapshot, bundle, run, run)
    config_path = run + "/run.toml"
    BR.run_file(root, config_path).write_text(config)
    return run, config_path


def write_spectrum_reference(root, config_path, energy):
    config, h, scope, _ = BR.load_run_inputs(root, config_path)
    run = config["run"]["run_directory"]
    reference = {"schema_version": "low-energy-spectrum-v1", "artifact_type": "low-energy-spectrum-v1",
                 "artifact_id": "test-spectrum", "run_id": config["run"]["run_id"],
                 "producer": {"kind": "stage", "component_id": "test-ed", "component_version": "v1"},
                 "method": config["run"]["method"], "implementation": {"implementation_id": "test-ed",
                     "version": "v1", "source_sha256": "a" * 64, "registry_status": "run_local"},
                 "environment": BR.ENVIRONMENT, "model_snapshot_sha256": config["model_source"]["sha256"],
                 "parent_artifacts": [], "numerical_controls": [
                     {"name": "hamiltonian_id", "semantic_role": "physical_scope", "value": h["hamiltonian_id"]},
                     {"name": "energy_scope", "semantic_role": "physical_scope", "value": scope}],
                 "status": "PASS", "limitations": ["untrusted numerical reference"], "payloads": [],
                 "data": {"energies": [energy], "residuals": [1e-12],
                     "state_mappings": [{"sorted_index": 0, "discovery_index": 0}],
                     "coverage_status": "LOW_ENERGY_COVERED", "next_state_evidence": "not certified"}}
    path = run + "/outputs/low_energy_spectrum.json"
    BR.write_run_metadata(root, path, reference)
    return path


def common_run_controls():
    from contextlib import redirect_stderr, redirect_stdout
    from unittest.mock import patch
    import io
    h = PH.make_hamiltonian(["a", "b"], [("1", "ZZ")], family="test-ising",
                            geometry={"kind": "graph"}, boundary="open", parameters={})
    scope = SDP.u1_sector_scope(h, 1)
    with tempfile.TemporaryDirectory(prefix="sos-common-run-") as temporary, redirect_stderr(io.StringIO()):
        root = Path(temporary)
        run, config = prepare_common_run(root, h, scope)
        before = BR.run_file(root, config).read_bytes()
        reference = write_spectrum_reference(root, config, -1.0)
        original_reference = BR.load_spectrum_reference
        def reference_after_retention(*args):
            assert BR.run_file(root, run + "/outputs/sos/levels/termwise/sdp_receipt.json").exists()
            return original_reference(*args)
        with patch.object(BR, "load_spectrum_reference", reference_after_retention):
            result = BR.run_sos_stage(root, config, reference_path=reference)
        assert result["run"]["status"] == "COMPLETED"
        assert result["comparison"]["status"] == "WITHIN_TARGET"
        assert result["comparison"]["certified_two_sided_bracket"] is False
        assert result["selection"]["level"] == "termwise"
        assert all(value >= 0 for value in result["timing"].values())
        assert result["timing"]["production_seconds"] == 0
        assert result == json.loads(BR.run_file(root, run + "/outputs/sos/result.json").read_text())
        assert before == BR.run_file(root, config).read_bytes()
        for item in result["artifacts"]:
            assert hashlib.sha256(BR.run_file(root, item["path"]).read_bytes()).hexdigest() == item["sha256"]
        try:
            BR.run_sos_stage(root, config)
        except FileExistsError:
            pass
        else:
            raise AssertionError("existing stage overwritten")
        # Both a changed direct contract and a wrong reference sector are rejected.
        dependency = BR.run_file(root, run + "/inputs/model/lattice_contract/operator.md")
        dependency.write_bytes(dependency.read_bytes() + b"changed")
        _expect_rejected(lambda: BR.load_run_inputs(root, config))
        _expect_rejected(lambda: BR.run_file(root, "../escape"))
        (root / "escape").symlink_to(root.parent, target_is_directory=True)
        _expect_rejected(lambda: BR.run_file(root, "escape/out.json"))
        _, second = prepare_common_run(root, h, scope, run_id="wrong-reference", method="dmrg")
        second_reference = write_spectrum_reference(root, second, -1.0)
        doc = json.loads(BR.run_file(root, second_reference).read_text())
        doc["numerical_controls"][1]["value"] = SDP.global_scope()
        BR.run_file(root, second_reference).write_text(json.dumps(doc))
        result = BR.run_sos_stage(root, second, reference_path=second_reference)
        assert result["run"]["status"] == "COMPLETED" and result["comparison"]["status"] == "UNRESOLVED"
        _, third = prepare_common_run(root, h, scope, run_id="outside-target")
        third_reference = write_spectrum_reference(root, third, -0.5)
        result = BR.run_sos_stage(root, third, reference_path=third_reference)
        assert result["comparison"]["status"] == "OUTSIDE_TARGET"
        cli_run, cli_config = prepare_common_run(root, h, scope, run_id="cli")
        output = io.StringIO()
        with redirect_stdout(output):
            assert BR.main(["--root", str(root), "--config", cli_config, "--plan-only"]) == 0
        assert json.loads(output.getvalue())["level"] == "termwise"
        assert not BR.run_file(root, cli_run + "/outputs/sos").exists()
        output = io.StringIO()
        with redirect_stdout(output):
            assert BR.main(["--root", str(root), "--config", cli_config]) == 0
        assert json.loads(output.getvalue())["comparison"]["status"] == "UNRESOLVED"
        _, below_config = prepare_common_run(root, h, scope, run_id="below-bound")
        below_reference = write_spectrum_reference(root, below_config, -1.5)
        output = io.StringIO()
        with redirect_stdout(output):
            assert BR.main(["--root", str(root), "--config", below_config, "--reference", below_reference]) == 2
        assert json.loads(output.getvalue())["comparison"]["status"] == "INCONSISTENT_ESTIMATE"
        wrong_run, wrong_config = prepare_common_run(root, h, scope, run_id="wrong-proof-scope")
        other_entries = C.run_sos(h, scope=SDP.u1_sector_scope(h, 0), levels=["termwise"])
        assert other_entries[0]["certified"]
        with patch.object(C, "run_sos", return_value=other_entries):
            _expect_rejected(lambda: BR.run_sos_stage(root, wrong_config))
        assert not BR.run_file(root, wrong_run + "/outputs/sos/energy_bound.json").exists()
        _, flag_config = prepare_common_run(root, h, scope, run_id="false-certified-flag")
        false_entries = C.run_sos(h, scope=scope, levels=["termwise"])
        false_entries[0]["exact"]["receipt"]["body"]["status"] = SDP.STATUS_REJECTED
        with patch.object(C, "run_sos", return_value=false_entries):
            _expect_rejected(lambda: BR.run_sos_stage(root, flag_config))
        # A constructor bug is an operational failure with no lower-bound claim.
        failed_run, failed_config = prepare_common_run(root, h, scope, run_id="failure")
        with patch.object(C, "run_sos", side_effect=RuntimeError("fake failure")):
            try:
                BR.run_sos_stage(root, failed_config)
            except RuntimeError:
                pass
            else:
                raise AssertionError("constructor failure suppressed")
        failed = json.loads(BR.run_file(root, failed_run + "/outputs/sos/result.json").read_text())
        assert failed["run"]["status"] == "FAILED" and "certified_lower_bound" not in failed


def main() -> None:
    common_run_controls()
    schema = CI.loads_exact_json(ENVELOPE_SCHEMA.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    envelope_validator = jsonschema.Draft202012Validator(schema)

    # Both newer proof families must pass the same public bridge and bracket
    # boundary, retaining their native exact documents and receipt identities.
    for proof in ("particle", "krylov"):
        h = C.heisenberg_square(2, 2 if proof == "particle" else 1, boundary="open")
        h["body"]["model_binding"] = {
            "source_kind": "external", "model_id": "custom-spin", "source_uri": None,
            "model_snapshot_sha256": "a" * 64, "model_parameters": {}}
        n = len(h["body"]["subject"]["site_labels"])
        scope = SDP.u1_sector_scope(h, n // 2)
        if proof == "particle":
            p = SDP.compile_particle_sos_problem(h, energy_scope=scope)
            c = SDP.build_particle_sos_certificate(h, p, "-10")
        else:
            p = SDP.compile_krylov_sos_problem(h, (2, 1), energy_scope=scope)
            c = SDP.build_krylov_sos_certificate(h, p, 4, [-1, -1], [4], "-301/400")
        r = SDP.verify_energy_lower_bound(h, p, c)
        assert r["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, r
        assert SDP.replay_lower_bound_receipt(r, h, p, c) == PH.parse_scalar(
            r["body"]["lower_bound"], PH.hamiltonian_field(h))
        upper = SDP.build_variational_upper_candidate(
            h, "0", energy_scope=scope, method="control-estimate", evidence_binding="control")
        run_id = "new-" + proof
        envelope, payloads = BR.emit_energy_bound_artifact(
            run_id=run_id, run_directory="lattice_numerics/work/custom-spin/ed/" + run_id,
            hamiltonian=h, problem=p, certificate=c, receipt=r, upper_evidence=[upper])
        envelope_validator.validate(envelope)
        BR.validate_energy_bound_artifact(envelope, hamiltonian=h, problem=p,
                                         certificate=c, payload_bytes=payloads)
        assert envelope["data"]["certificate_method"] == p["body"]["formulation"]
        assert envelope["data"]["brackets"][0]["status"] == SDP.STATUS_LOWER_WITH_ESTIMATE
        bad = copy.deepcopy(c)
        bad["body"]["lower_bound"] = PH.rational_json("100")
        assert SDP.verify_energy_lower_bound(h, p, bad)["body"]["status"] == SDP.STATUS_REJECTED
        _expect_rejected(lambda: SDP.build_ground_energy_bracket(h, p, bad, upper))
        wrong_scope = SDP.build_variational_upper_candidate(
            h, "0", method="control-estimate", evidence_binding="control")
        _expect_rejected(lambda: SDP.build_ground_energy_bracket(h, p, c, wrong_scope))
    _expect_rejected(lambda: SDP.verify_energy_lower_bound(h, {"schema": "unknown"}, c))

    hamiltonian = _toric(4)
    problem, certificate = SDP.build_termwise_certificate(hamiltonian)
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    run_id = "dmrg-4x4-je1-jm1"
    run_directory = "lattice_numerics/work/toric_code/dmrg/" + run_id
    parent = {"artifact_type": "low-energy-spectrum-v1", "artifact_id": "low-energy-spectrum-4x4",
              "path": run_directory + "/outputs/low_energy_spectrum.json", "sha256": "d" * 64}
    estimates = BR.spectrum_estimates(
        hamiltonian, DMRG_4X4_ENERGIES, energy_scope=None,
        method="ITensorMPS sequential excited-state DMRG (literal float energies)",
        evidence_binding="sha256:" + "d" * 64)
    assert len(estimates) == 12
    assert estimates[0]["body"]["upper_value"] == PH.rational_json("-32.00000000000006")

    # Literal values without residuals: four estimates sit below -32 by float noise.
    envelope, payloads = BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=receipt, upper_evidence=estimates, parent_artifacts=[parent],
        numerical_controls=[{"name": "dmrg_maximum_bond_dimension", "semantic_role": "search_control", "value": 512}])
    envelope_validator.validate(envelope)
    assert envelope["status"] == "PASS" and envelope["method"] == "common"
    assert envelope["implementation"]["source_sha256"] == BR.source_closure_sha256()
    assert envelope["data"]["implementation_closure"] == list(BR.IMPLEMENTATION_CLOSURE)
    assert envelope["model_snapshot_sha256"] == "c" * 64
    data = envelope["data"]
    assert data["certified_lower_bound"]["exact"] == PH.rational_json(-32)
    assert data["certified_lower_bound"]["decimal"] == {"lower": "-32.000000000000", "upper": "-32.000000000000"}
    statuses = [row["status"] for row in data["brackets"]]
    assert statuses[:4] == [SDP.STATUS_INCONSISTENT] * 4 and statuses[4:] == [SDP.STATUS_LOWER_WITH_ESTIMATE] * 8
    assert data["spectrum_consistency"]["outcome"] == "UNRESOLVED"
    assert all(check["status"] == "NOT_APPLICABLE" for check in data["spectrum_consistency"]["checks"])
    assert any("no declared residual" in text for text in envelope["limitations"])
    assert {p["role"] for p in envelope["payloads"]} == set(BR.PAYLOAD_ROLES)
    assert all(p["path"].startswith(run_directory + "/outputs/sos/") for p in envelope["payloads"])
    roles = {c["name"]: c["semantic_role"] for c in envelope["numerical_controls"]}
    assert roles["dmrg_maximum_bond_dimension"] == "search_control" and roles["gram_basis_policy"] == "physical_scope"
    BR.validate_energy_bound_artifact(envelope, hamiltonian=hamiltonian, problem=problem, certificate=certificate,
                                      payload_bytes=payloads)

    # With declared residuals (the observer tolerance 1e-10) every entry passes its enclosure check.
    with_residuals, payloads2 = BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=receipt, upper_evidence=estimates,
        residuals=["1e-10"] * 12, parent_artifacts=[parent])
    envelope_validator.validate(with_residuals)
    assert with_residuals["data"]["spectrum_consistency"]["outcome"] == "PASS"
    assert all(check["status"] == "PASS" for check in with_residuals["data"]["spectrum_consistency"]["checks"])
    # A genuinely refuted estimate (below the bound by more than its residual) is AMBIGUOUS, never a refuted bound.
    refuted, _ = BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=receipt, upper_evidence=estimates[:1],
        residuals=["1e-16"], parent_artifacts=[parent])
    assert refuted["status"] == "PASS"
    assert refuted["data"]["spectrum_consistency"]["outcome"] == "AMBIGUOUS"
    assert refuted["data"]["spectrum_consistency"]["refuted_estimate_indices"] == [0]

    # Transactional payload writing under a temporary repository root; bytes replay.
    with tempfile.TemporaryDirectory() as root:
        written = BR.write_payloads(root, envelope, payloads)
        assert len(written) == 4
        read_back = {str(path.relative_to(root)): path.read_bytes() for path in written}
        BR.validate_energy_bound_artifact(envelope, hamiltonian=hamiltonian, problem=problem, certificate=certificate,
                                          payload_bytes=read_back)
        receipt_file = json.loads(read_back[run_directory + "/outputs/sos/sdp_receipt.json"])
        assert receipt_file["receipt_id"] == receipt["receipt_id"]
        home_markers = ("/" + "Users/", "/" + "home/")
        assert not any(marker in text for marker in home_markers for text in json.dumps(envelope).split('"'))

    # Path containment: an escaping, wrong-run, absolute, or dotted payload path rejects the write before any byte.
    receipt_path = run_directory + "/outputs/sos/sdp_receipt.json"
    with tempfile.TemporaryDirectory() as root:
        for forged_path in (run_directory + "/outputs/sos/../../../../escape.json",
                            "lattice_numerics/work/toric_code/dmrg/other-run/outputs/sos/sdp_receipt.json",
                            "/abs/" + receipt_path,
                            run_directory + "/outputs/sos/../sdp_receipt.json",
                            run_directory + "/outputs/sdp_receipt.json"):
            forged_envelope = copy.deepcopy(envelope)
            forged_envelope["payloads"][2]["path"] = forged_path
            forged_bytes = dict(payloads)
            forged_bytes[forged_path] = payloads[receipt_path]
            _expect_rejected(lambda: BR.write_payloads(root, forged_envelope, forged_bytes))
            assert not list(Path(root).rglob("*")), "a forged path wrote a file"
    # Replay is fail-closed on every identity field, not only the receipt.
    for mutate in (lambda e: e["producer"].update(component_version="other"),
                   lambda e: e.update(method="ed"),
                   lambda e: e["implementation"].update(version="v1"),
                   lambda e: e["implementation"].update(source_sha256="0" * 64),
                   lambda e: e["environment"].update(environment_id="other-env"),
                   lambda e: e.update(artifact_id="certified-energy-bound-0000000000000000"),
                   lambda e: e["data"].update(problem_id=SDP.PROBLEM_PREFIX + "0" * 64),
                   lambda e: e["data"].update(certificate_method="other"),
                   lambda e: e["data"].update(energy_scope=SDP.global_scope() | {"extra": 1}),
                   lambda e: e["data"]["brackets"][0].update(status=SDP.STATUS_LOWER_WITH_ESTIMATE),
                   lambda e: e["data"]["spectrum_consistency"].update(outcome="PASS"),
                   lambda e: e["limitations"].pop(0),
                   lambda e: e["limitations"].append(e["limitations"][0]),
                   lambda e: e["numerical_controls"].pop(),
                   lambda e: e["payloads"][0].update(role="sos_other"),
                   lambda e: e["payloads"][0].update(media_type="text/plain"),
                   lambda e: e["data"].update(implementation_closure=["sdp_ground_energy_candidate"]),
                   lambda e: e["data"].pop("authorities")):
        tampered_envelope = copy.deepcopy(envelope)
        mutate(tampered_envelope)
        _expect_rejected(lambda: BR.validate_energy_bound_artifact(
            tampered_envelope, hamiltonian=hamiltonian, problem=problem, certificate=certificate, payload_bytes=payloads))
    # Payload bytes must BE the supplied documents, not merely match their own hash.
    other_problem, _ = SDP.build_termwise_certificate(_toric(3))
    problem_path = run_directory + "/outputs/sos/sdp_problem.json"
    swapped_envelope = copy.deepcopy(envelope)
    swapped_bytes = dict(payloads)
    swapped_bytes[problem_path] = CI.canonical_bytes(other_problem)
    swapped_envelope["payloads"][0]["sha256"] = hashlib.sha256(swapped_bytes[problem_path]).hexdigest()
    _expect_rejected(lambda: BR.validate_energy_bound_artifact(
        swapped_envelope, hamiltonian=hamiltonian, problem=problem, certificate=certificate, payload_bytes=swapped_bytes))
    # A source-bound honeycomb hard-core boson operator (degree-four field, U(1) sector) goes through the bridge.
    honeycomb = C.honeycomb_hardcore_boson(2, 2, model_snapshot="b" * 64)
    sector = SDP.u1_sector_scope(honeycomb, 2)
    h_problem = SDP.compile_sdp_problem(honeycomb, energy_scope=sector)
    _, h_certificate = SDP.build_termwise_certificate(honeycomb, h_problem)
    h_receipt = SDP.verify_sdp_certificate(honeycomb, h_problem, h_certificate)
    assert h_receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    h_run = "lattice_numerics/work/honeycomb_hardcore_boson/ed/ed-2x2-nu-half"
    h_envelope, h_payloads = BR.emit_energy_bound_artifact(
        run_id="ed-2x2-nu-half", run_directory=h_run, hamiltonian=honeycomb, problem=h_problem,
        certificate=h_certificate, receipt=h_receipt, residuals=["1e-9"],
        upper_evidence=BR.spectrum_estimates(honeycomb, ["-4.743282526"], energy_scope=sector,
                                             method="dense diagonalization (literal decimal)", evidence_binding="sha256:" + "e" * 64))
    envelope_validator.validate(h_envelope)
    assert h_envelope["status"] == "PASS" and h_envelope["model_snapshot_sha256"] == "b" * 64
    assert h_envelope["data"]["model_binding"]["model_parameters"]["phi_over_pi"] == "2/5"
    assert h_envelope["data"]["energy_scope"]["kind"] == SDP.SCOPE_U1_SECTOR
    assert h_envelope["data"]["spectrum_consistency"]["outcome"] == "PASS"
    BR.validate_energy_bound_artifact(h_envelope, hamiltonian=honeycomb, problem=h_problem, certificate=h_certificate,
                                      payload_bytes=h_payloads)
    # Rejections: no snapshot binding, malformed paths, absolute paths, forged receipt, tampered payload.
    unbound = PH.toric_code(2, 2)
    unbound_problem, unbound_certificate = SDP.build_termwise_certificate(unbound)
    unbound_receipt = SDP.verify_sdp_certificate(unbound, unbound_problem, unbound_certificate)
    _expect_rejected(lambda: BR.emit_energy_bound_artifact(
        run_id="r", run_directory="lattice_numerics/work/toric_code/ed/r", hamiltonian=unbound,
        problem=unbound_problem, certificate=unbound_certificate, receipt=unbound_receipt))
    for bad_directory in ("/absolute/checkout/lattice_numerics/work/toric_code/dmrg/" + run_id,
                          "lattice_numerics/work/toric_code/sos/" + run_id,
                          "lattice_numerics/work/toric_code/dmrg/other-run"):
        _expect_rejected(lambda bad_directory=bad_directory: BR.emit_energy_bound_artifact(
            run_id=run_id, run_directory=bad_directory, hamiltonian=hamiltonian, problem=problem,
            certificate=certificate, receipt=receipt))
    forged = copy.deepcopy(receipt)
    forged["body"]["lower_bound"] = PH.rational_json(-31)
    _expect_rejected(lambda: BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=forged))
    _expect_rejected(lambda: BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=receipt, parent_artifacts=[dict(parent, path="/abs/path.json")]))
    _expect_rejected(lambda: BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=receipt, numerical_controls=[{"name": "x", "semantic_role": "hidden_cap", "value": 1}]))
    _expect_rejected(lambda: BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=certificate, receipt=receipt, upper_evidence=estimates, residuals=["1e-10"]))
    _expect_rejected(lambda: BR.spectrum_estimates(hamiltonian, [float("nan")], energy_scope=None, method="m", evidence_binding="b"))
    tampered = dict(payloads)
    tampered[receipt_path] = tampered[receipt_path] + b" "
    _expect_rejected(lambda: BR.validate_energy_bound_artifact(
        envelope, hamiltonian=hamiltonian, problem=problem, certificate=certificate, payload_bytes=tampered))
    relabeled = copy.deepcopy(envelope)
    relabeled["status"] = "FAILED"
    _expect_rejected(lambda: BR.validate_energy_bound_artifact(
        relabeled, hamiltonian=hamiltonian, problem=problem, certificate=certificate, payload_bytes=payloads))
    # A rejected certificate yields a FAILED envelope with the reason, never a physics claim.
    broken = copy.deepcopy(certificate)
    broken["body"]["lower_bound"] = PH.rational_json(-31)
    broken["certificate_id"] = SDP.CERTIFICATE_PREFIX + CI.iterative_canonical_sha256(broken["body"])
    broken_receipt = SDP.verify_sdp_certificate(hamiltonian, problem, broken)
    failed, failed_payloads = BR.emit_energy_bound_artifact(
        run_id=run_id, run_directory=run_directory, hamiltonian=hamiltonian, problem=problem,
        certificate=broken, receipt=broken_receipt, upper_evidence=estimates)
    envelope_validator.validate(failed)
    assert failed["status"] == "FAILED" and failed["data"]["certified_lower_bound"] is None and failed["data"]["brackets"] == []
    BR.validate_energy_bound_artifact(failed, hamiltonian=hamiltonian, problem=problem, certificate=broken, payload_bytes=failed_payloads)
    print("lattice_numerics_energy_bound_bridge_candidate_test: PASS envelope=artifact-base-v1(vendored 8cda9f42) "
          "toric_4x4_dmrg_literal_join=INCONSISTENT_x4 residual_enclosure_join=PASS refuted_estimate=AMBIGUOUS "
          "payload_hashes_replay=true payload_bytes_equal_supplied_documents=true path_containment=enforced "
          "identity_fields_fail_closed=true implementation_hash=source_closure honeycomb_sector_binding=emitted "
          "common_run_toml=model_bundle_and_scope_bound timing=recorded reference_after_retention=true "
          "comparison=target_or_unresolved cli=exercised failure=operational no_absolute_paths=true authorities=false")


if __name__ == "__main__":
    main()
