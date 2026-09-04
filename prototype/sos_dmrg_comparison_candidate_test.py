#!/usr/bin/env python3
"""Per-model controls: SOS certified bounds and TeNPy DMRG on one exact operator, cross-checked by ED.

REQUIRES the optional environment with TeNPy and the SDP solver (requirements-sdp-solver.txt
plus ``physics-tenpy``).  Without it the suite exits with status 3 and prints
DEPENDENCY_MISSING instead of passing.  DMRG and ED are untrusted cross-checks; only the
replayed SOS values are certified, and every assertion below respects that asymmetry:
a certified bound must never exceed the exact or variational energies.
"""

from __future__ import annotations

import sys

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
        if entry["certified"]:
            assert entry["lower_bound"] <= exact + 1e-9, (name, size, entry)
            best = max(best, entry["lower_bound"])
    # SOS is a lower bound and DMRG an upper bound: agreement is not expected in general.  Only
    # where the relaxation is provably exact (weight-2 on four qubits is the full Pauli algebra)
    # is closeness asserted, and then only up to the fixed-denominator rounding.
    if sdp_tolerance is not None:
        assert exact - best <= sdp_tolerance, (name, size, best, exact)
    converged = dmrg[-1]["energy"]
    assert abs(converged - exact) <= dmrg_tolerance, (name, size, converged, exact)
    assert converged >= exact - 1e-7                      # variational (up to float noise)
    assert best <= converged + 1e-9                        # certified bound below the variational energy
    print("  %-28s %-4s qubits=%d ED=%.9f best_SOS=%.9f DMRG(chi=%d)=%.9f" % (
        name, size, len(hamiltonian["body"]["subject"]["site_labels"]), exact, best, dmrg[-1]["chi_max"], converged))
    return exact, best, converged


def main() -> int:
    if not C.dmrg_available() or not NB.solver_available():
        print("sos_dmrg_comparison_candidate_test: DEPENDENCY_MISSING TeNPy and/or cvxpy "
              "(install requirements-sdp-solver.txt and physics-tenpy); operational state, not a pass")
        return 3
    # Toric code: termwise SOS is exact and tight; DMRG reaches it.
    exact, best, _ = _check_case("toric_code", "2", levels=["termwise"], chi_values=(8, 16), sdp_tolerance=1e-12)   # exactly tight
    assert exact == -8.0 and best == -8.0
    # Transverse-field Ising rectangle (hu DMRG example): weight-2 on 4 qubits is the full algebra, hence exact.
    _check_case("tfim_rectangle", "2x2", levels=["termwise", "sdp-local-blocks", "sdp-bond-pair-blocks", "sdp-weight-2"], chi_values=(8, 16), sdp_tolerance=1e-3)
    # Anisotropic Heisenberg (hu spec example).
    _check_case("heisenberg_square", "2x2", levels=["termwise", "sdp-local-blocks", "sdp-bond-pair-blocks", "sdp-weight-2"], chi_values=(8, 16), sdp_tolerance=1e-3)
    # Honeycomb hard-core boson Haldane model at phi = 0.4 pi (degree-four real field), fixed N_b = 2 of 8.
    _check_case("honeycomb_hardcore_boson", "2x2", levels=["termwise", "sdp-local-blocks"], chi_values=(16, 32))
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
          "dmrg_matches_ed=true fields=QQ,QQ(sqrt2),pentagonal sectors=u1 fermions=jordan-wigner "
          "dmrg_ed_untrusted=true")
    return 0


if __name__ == "__main__":
    sys.exit(main())
