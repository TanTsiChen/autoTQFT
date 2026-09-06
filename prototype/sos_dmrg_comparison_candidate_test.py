#!/usr/bin/env python3
"""Per-model controls: SOS certified bounds and TeNPy DMRG on one exact operator, cross-checked by ED.

REQUIRES the optional environment with TeNPy and the SDP solver (requirements-sdp-solver.txt
plus ``physics-tenpy``).  Without it the suite exits with status 3 and prints
DEPENDENCY_MISSING instead of passing.  DMRG and ED are untrusted cross-checks; only the
replayed SOS values are certified, and every assertion below respects that asymmetry:
a certified bound must never exceed the exact or variational energies.
"""

from __future__ import annotations

from contextlib import redirect_stderr
import io
import sys

import canonical_identity as CI
import sdp_ground_energy_candidate as SDP
import sdp_numerical_backend_candidate as NB
import sos_dmrg_comparison_candidate as C


def _certified(entries, level):
    entry = next(e for e in entries if e["level"] == level)
    assert entry["certified"], (level, entry["note"])
    return entry["lower_bound"]


def _check_case(name, size, *, levels, chi_values, sdp_tolerance=None, dmrg_tolerance=1e-6):
    hamiltonian, scope, _, _ = C.build_case(name, size)
    exact = C.dense_ground(hamiltonian, scope)
    sos = C.run_sos(hamiltonian, scope=scope, levels=levels)
    dmrg = C.run_dmrg(hamiltonian, scope=scope, chi_values=chi_values)
    termwise = _certified(sos, "termwise")
    assert termwise <= exact + 1e-9, (name, size, termwise, exact)
    best = termwise
    for entry in sos:
        # Every level retains its exact problem, certificate, and receipt; the receipt must replay
        # byte for byte and its status must be the one the float summary claims.
        exact_documents = entry["exact"]
        assert exact_documents is not None, (name, size, entry["level"], entry["note"])
        fresh = SDP.verify_sdp_certificate(hamiltonian, exact_documents["problem"], exact_documents["certificate"])
        assert CI.canonical_bytes(fresh) == CI.canonical_bytes(exact_documents["receipt"]), (name, size, entry["level"])
        assert (fresh["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER) == entry["certified"], (name, size, entry["level"])
        if entry["certified"]:
            assert entry["lower_bound"] <= exact + 1e-9, (name, size, entry)
            best = max(best, entry["lower_bound"])
    # SOS is a lower bound and DMRG an upper bound: agreement is not expected in general.  Where a
    # tolerance is given it records an OBSERVED closeness for that fixed instance (a regression
    # lock), not a completeness theorem: the weight-2 basis on four qubits has 67 words, not the
    # 256 of the full Pauli algebra, and its exactness on these instances is empirical.
    if sdp_tolerance is not None:
        assert exact - best <= sdp_tolerance, (name, size, best, exact)
    converged = dmrg[-1]["energy"]
    assert abs(converged - exact) <= dmrg_tolerance, (name, size, converged, exact)
    assert converged >= exact - 1e-7                      # variational (up to float noise)
    assert best <= converged + 1e-9                        # certified bound below the variational energy
    print("  %-28s %-4s qubits=%d ED=%.9f best_SOS=%.9f DMRG(chi=%d)=%.9f" % (
        name, size, len(hamiltonian["body"]["subject"]["site_labels"]), exact, best, dmrg[-1]["chi_max"], converged))
    return exact, best, converged


def _complete_numerical_candidate_control():
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from copy import deepcopy
    import json
    import hashlib
    h=C.heisenberg_square(2,1,boundary="open")
    scope=SDP.u1_sector_scope(h,1)
    original=NB.exact_certificate_from_proposal
    with TemporaryDirectory() as tmp:
        directory=Path(tmp)
        try:
            def fail_repair(*args,**kwargs):
                raise NB.SDPCertificateRepairFailed("injected failure after complete solve")
            NB.exact_certificate_from_proposal=fail_repair
            with redirect_stderr(io.StringIO()):
                entry=C.run_sos(h,scope=scope,levels=["sdp-u1-charge-weight-1"],solver="SCS",
                    solver_tolerance=1e-9,proposal_directory=directory)[0]
        finally:
            NB.exact_certificate_from_proposal=original
        assert not entry["certified"] and entry["exact"] is None
        path=directory/entry["level"]/entry["numerical_candidate"]["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==entry["numerical_candidate"]["sha256"]
        doc=C.load_numerical_candidate(path)
        assert doc["requested_scope"]==scope and doc["hamiltonian"]==h
        certificate,receipt,_=NB.exact_certificate_from_proposal(doc["problem"],h,doc["proposal"],denominator_limit=10**9)
        assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
        assert receipt==SDP.verify_sdp_certificate(h,doc["problem"],certificate)
        try:C.retain_numerical_candidate(h,doc["problem"],doc["proposal"],scope,path.parent)
        except FileExistsError:pass
        else:raise AssertionError("complete candidate overwritten")
        for mutation in ("missing_block","missing_multiplier","nonfinite","changed_hamiltonian"):
            bad=deepcopy(doc)
            if mutation=="missing_block":bad["proposal"]["gram_real_parts"].pop()
            if mutation=="missing_multiplier":bad["proposal"]["multipliers"].pop()
            if mutation=="nonfinite":bad["proposal"]["objective"]=float("nan")
            if mutation=="changed_hamiltonian":bad["problem"]["body"]["hamiltonian_id"]="changed"
            altered=directory/(mutation+".json");altered.write_text(json.dumps(bad))
            try:C.load_numerical_candidate(altered)
            except (ValueError,SDP.SDPGroundEnergyRejected):pass
            else:raise AssertionError("invalid complete candidate accepted: "+mutation)
        # The public scope injection consumes a whole candidate, without a
        # solver restart or any retained repair/verifier state.
        p=SDP.compile_sdp_problem(h,pauli_weight_max=1,u1_charge_graded=True)
        q=NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-9)
        lifted,proposal=C.lift_global_proposal_scope(h,p,q,scope)
        assert proposal["multipliers"]==[0.] and lifted["body"]["energy_scope"]==scope
        cert,check,_=NB.exact_certificate_from_proposal(lifted,h,proposal,denominator_limit=10**9)
        assert check==SDP.verify_sdp_certificate(h,lifted,cert)
        assert check["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER


def _automatic_method_controls():
    # Routing depends on complete dimensions and exact symmetries, not model names.
    expected = {
        ("heisenberg_square", "3x3"): "sdp-krylov-sos-multiplier",
        ("honeycomb_hardcore_boson", "3x2"): "sdp-complete-particle-sos",
        ("checkerboard_hardcore_boson", "4x2"): "sdp-complete-particle-sos",
        ("honeycomb_spinless_fermion", "3x2"): "sdp-u1-car-degree-2",
    }
    for (name, size), level in expected.items():
        h, scope, defaults, _ = C.build_case(name, size)
        assert defaults == ["auto"]
        selected = C.select_sos_method(h, scope=scope)
        assert selected["level"] == level, selected
        if name == "honeycomb_spinless_fermion":
            assert selected["operator_algebra"] == "fermion"
            assert selected["controls"]["denominator_limit"] == 10 ** 9
            assert selected["controls"]["solver"] == "SCS"
    h, scope, _, _ = C.build_case("heisenberg_square", "6x6")
    selected = C.select_sos_method(h, scope=scope)
    assert selected["complete_pauli_word_count"] == 4 ** 36
    assert selected["complete_particle_dimension"] == 9075135300
    assert selected["level"] == "sdp-u1-localized-weight-1"
    assert C.select_sos_method(h, scope=scope, max_basis_words=1)["level"] == "termwise"
    # Geometry metadata does not authorize a translation of disordered terms.
    # A symmetry-preserving but spatially nonuniform bond in a new exact subject.
    import pauli_hamiltonian_candidate as PH
    disordered = PH.make_hamiltonian(["a", "b", "c", "d"],
        [("1", w) for w in ("XXII", "YYII", "ZZII")], family="disordered-spin",
        geometry={"Lx": 2, "Ly": 2}, boundary="periodic", parameters={})
    plan = C.select_sos_method(disordered)
    assert plan["controls"]["translation_shape"] == (1, 1, 4)
    assert plan["declined_routes"][0]["route"] == "inferred-translation"
    try:
        C.select_sos_method(disordered, translation_shape=(2, 2))
    except ValueError:
        pass
    else:
        raise AssertionError("explicit invalid translation accepted")
    # Two unseen small operators exercise actual automatic construction and exact replay.
    import pauli_hamiltonian_candidate as PH
    small = C.heisenberg_square(2, 2, boundary="open")
    for h in (small, PH.make_hamiltonian(["a", "b", "c", "d"],
                  [("1/4", "XXII"), ("1/4", "YYII"), ("1/3", "ZZII"),
                   ("1/7", "IXXI"), ("1/7", "IYYI"), ("1/9", "IIIZ")],
                  family="custom-xxz", geometry={"kind": "graph"}, boundary="open", parameters={})):
        scope = SDP.u1_sector_scope(h, 2)
        entry = C.run_sos(h, scope=scope)[0]
        assert entry["certified"], entry
        reference = C.dense_ground(h, scope)
        assert 0 <= reference - entry["lower_bound"] <= 1e-4
        docs = entry["exact"]
        assert SDP.verify_energy_lower_bound(h, docs["problem"], docs["certificate"]) == docs["receipt"]
    print("automatic SOS: four routes, 6x6 bounded planning, two unseen exact-replayed controls PASS")


def main() -> int:
    if not C.dmrg_available() or not NB.solver_available():
        print("sos_dmrg_comparison_candidate_test: DEPENDENCY_MISSING TeNPy and/or cvxpy "
              "(install requirements-sdp-solver.txt and physics-tenpy); operational state, not a pass")
        return 3
    _automatic_method_controls()
    _complete_numerical_candidate_control()
    tfim_z2, _, tfim_levels, _ = C.build_case("tfim_rectangle", "2x2")
    C.require_x_parity_invariance(tfim_z2)
    z2_blocks = C.x_parity_graded_gram_bases(4, 2)
    assert [len(block) for block in z2_blocks] == [35, 32]
    assert tfim_levels == ["auto"]
    heisenberg_u1, heisenberg_scope, heisenberg_levels, _ = C.build_case(
        "heisenberg_square", "2x2")
    assert heisenberg_scope["particle_number"] == 2
    assert SDP.scope_invariance_replayed(heisenberg_scope, heisenberg_u1)
    assert heisenberg_levels == ["auto"]
    _, _, tfim_3x3_levels, _ = C.build_case("tfim_rectangle", "3x3")
    _, _, heisenberg_3x3_levels, _ = C.build_case("heisenberg_square", "3x3")
    assert tfim_3x3_levels == ["auto"]
    assert heisenberg_3x3_levels == ["auto"]
    assert C.build_case("honeycomb_hardcore_boson", "2x2")[2] == ["auto"]
    assert C.build_case("honeycomb_hardcore_boson", "3x2")[2] == ["auto"]
    assert [len(block) for block in C.fermion_linear_u1_gram_bases(4)] == [4, 5, 4]
    # Toric code: termwise SOS is exact and tight; DMRG reaches it.
    exact, best, _ = _check_case("toric_code", "2", levels=["termwise"], chi_values=(8, 16), sdp_tolerance=1e-12)   # exactly tight
    assert exact == -8.0 and best == -8.0
    # Transverse-field Ising rectangle (hu DMRG example): weight-2 on 4 qubits observed tight to 4e-4 (2026-09-04).
    _check_case("tfim_rectangle", "2x2", levels=["termwise", "sdp-local-blocks", "sdp-bond-pair-blocks", "sdp-weight-2"], chi_values=(8, 16), sdp_tolerance=1e-3)
    # Anisotropic Heisenberg (hu spec example): weight-2 on 4 qubits observed tight to 1e-4 (2026-09-04).
    _check_case("heisenberg_square", "2x2", levels=["termwise", "sdp-local-blocks", "sdp-bond-pair-blocks", "sdp-weight-2"], chi_values=(8, 16), sdp_tolerance=1e-3)
    # Honeycomb hard-core boson Haldane model at phi = 0.4 pi (degree-four real field), fixed N_b = 2 of 8.
    _check_case("honeycomb_hardcore_boson", "2x2",
                levels=["termwise", "sdp-local-blocks", "sdp-u1-charge-weight-2"],
                chi_values=(16, 32))
    # The production 4x4 route uses the scalable weight-one U(1) decomposition: charges
    # -1, 0, +1 have 32, 33, and 32 words.  Weight two would have 4,561 words here.
    honeycomb_4x4, scope_4x4, levels_4x4, _ = C.build_case("honeycomb_hardcore_boson", "4x4")
    assert scope_4x4["particle_number"] == 8
    assert levels_4x4 == ["auto"]
    assert C.select_sos_method(honeycomb_4x4, scope=scope_4x4)["level"] == "sdp-u1-localized-weight-1"
    assert [len(block) for block in SDP.u1_charge_graded_gram_bases(32, 1, tuple(range(32)))] == [32, 33, 32]

    # A failed expensive proposal has an explicit progress terminal and remains an ordinary
    # non-certified entry; observation does not manufacture or alter scientific documents.
    original_solve = NB.solve_relaxation
    try:
        def fail_solve(*args, **kwargs):
            raise NB.SDPSolverUnavailable("injected preflight failure")

        NB.solve_relaxation = fail_solve
        failure_log = io.StringIO()
        with redirect_stderr(failure_log):
            failed = C.run_sos(honeycomb_4x4, scope=scope_4x4,
                               levels=["sdp-u1-charge-weight-1"])[0]
        assert not failed["certified"] and failed["exact"] is None
        assert "failed type=SDPSolverUnavailable" in failure_log.getvalue()
    finally:
        NB.solve_relaxation = original_solve
    # Checkerboard hard-core boson at phi = pi/4 (QQ(sqrt 2)), fixed N_b = 1 of 8.
    _check_case("checkerboard_hardcore_boson", "2x2", levels=["termwise", "sdp-local-blocks"], chi_values=(16, 32))
    # Honeycomb spinless fermion through Jordan--Wigner, fixed N_f = 2 of 12.
    _check_case("honeycomb_spinless_fermion", "3x2", levels=["termwise"], chi_values=(32, 64), dmrg_tolerance=1e-5)
    # The DMRG side must refuse a sector scope on an operator that does not conserve the number.
    tfim, _, _, _ = C.build_case("tfim_rectangle", "2x2")
    try:
        C.pauli_sum_to_ladder_monomials(tfim, conserve_number=True)
    except RuntimeError:
        pass
    else:
        raise AssertionError("non-conserving operator accepted under number conservation")
    print("sos_dmrg_comparison_candidate_test: PASS cases=6 lower_bound_vs_upper_value=bracket_only same_exact_operator=true sos_below_ed_and_dmrg=true "
          "dmrg_matches_ed=true exact_documents_replayed=true weight2_closeness=observed_not_proved "
          "fields=QQ,QQ(sqrt2),pentagonal sectors=u1 fermions=jordan-wigner dmrg_ed_untrusted=true "
          "operator_reconstruction=sos_dmrg_comparison_models_test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
