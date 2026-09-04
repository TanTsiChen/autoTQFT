#!/usr/bin/env python3
"""Bridge controls: hu-style artifact envelope emission, payload hashing, and replay."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import lattice_numerics_energy_bound_bridge_candidate as BR
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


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


def main() -> None:
    schema = CI.loads_exact_json(ENVELOPE_SCHEMA.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    envelope_validator = jsonschema.Draft202012Validator(schema)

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
    receipt_path = run_directory + "/outputs/sos/sdp_receipt.json"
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
          "payload_hashes_replay=true no_absolute_paths=true authorities=false")


if __name__ == "__main__":
    main()
