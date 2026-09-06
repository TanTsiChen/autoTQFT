#!/usr/bin/env python3
"""Numerical SDP proposer controls: rounding, repair, and exact replay on small models.

This suite REQUIRES the optional solver environment (requirements-sdp-solver.txt).
Without it the suite exits with status 3 and prints DEPENDENCY_MISSING; it never
reports a pass it did not earn.  The exact replayer suites do not need the solver.
"""

from __future__ import annotations

from fractions import Fraction as F
import sys

import numpy as np

import exact_real_field_candidate as RF
import fermion_hamiltonian_candidate as FH
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP
import sdp_numerical_backend_candidate as NB
import sos_dmrg_comparison_candidate as C


def _dense(hamiltonian) -> np.ndarray:
    matrices = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1.0, -1.0])}
    field = PH.hamiltonian_field(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    result = np.zeros((2 ** n, 2 ** n), dtype=complex)
    for term in hamiltonian["body"]["subject"]["terms"]:
        operator = np.array([[1.0]], dtype=complex)
        for symbol in term["pauli_word"]:
            operator = np.kron(operator, matrices[symbol])
        result += PH.parse_scalar(term["coefficient"], field).to_float() * operator
    return result


def _ground(hamiltonian, scope=None) -> float:
    matrix = _dense(hamiltonian)
    if scope is None:
        return float(np.linalg.eigvalsh(matrix)[0])
    labels = hamiltonian["body"]["subject"]["site_labels"]
    n = len(labels)
    selected = {labels.index(label) for label in scope["number_operator"]["site_labels"]}
    rows = [b for b in range(2 ** n) if sum((b >> (n - 1 - k)) & 1 for k in selected) == scope["particle_number"]]
    return float(np.linalg.eigvalsh(matrix[np.ix_(rows, rows)])[0])


def _certified(result, hamiltonian, reference, tolerance):
    receipt = result["receipt"]
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, receipt["body"]["rejection_reason"]
    lower = PH.parse_scalar(receipt["body"]["lower_bound"], PH.hamiltonian_field(hamiltonian))
    value = lower.to_float()
    assert value <= reference + 1e-9, (value, reference)                 # soundness (also exact by replay)
    assert reference - value <= tolerance, (value, reference, tolerance)  # usefulness of the relaxation
    assert SDP.replay_lower_bound_receipt(receipt, hamiltonian, result["problem"], result["certificate"]) == lower
    assert result["certificate"]["body"]["method"].startswith(NB.NUMERICAL_METHOD_PREFIX)
    assert result["log"]["solver_output_trusted"] is False
    return value


def _hard_core_boson_ring(n, t, V):
    t, V = F(t), F(V)
    terms = []
    for i in range(n):
        j = (i + 1) % n
        terms += [(-t / 2, PH.pauli_word(n, {i: "X", j: "X"})), (-t / 2, PH.pauli_word(n, {i: "Y", j: "Y"}))]
        terms += [(V / 4, PH.pauli_word(n, {})), (-V / 4, PH.pauli_word(n, {i: "Z"})),
                  (-V / 4, PH.pauli_word(n, {j: "Z"})), (V / 4, PH.pauli_word(n, {i: "Z", j: "Z"}))]
    return PH.make_hamiltonian([str(i) for i in range(n)], terms, family="hard-core-boson-ring",
                               geometry={"kind": "ring", "sites": n}, boundary="periodic", parameters={"t": t, "V": V})


def _occupation_positivity_control():
    # Strong repulsion makes unphysical negative pair probabilities costly.
    # Compare identical H, filling, solver and base span; only add the relations.
    hamiltonian = _hard_core_boson_ring(4, 1, 8)
    scope = SDP.u1_sector_scope(hamiltonian, 1)
    base = SDP.u1_charge_graded_gram_bases(4, 1, tuple(range(4)))
    weak = NB.certify_numerically(hamiltonian, energy_scope=scope, pauli_weight_max=1, u1_charge_graded=True)
    strong = NB.certify_numerically(hamiltonian, energy_scope=scope,
                                   gram_bases=base + C.occupation_pair_gram_bases(4),
                                   u1_charge_graded=True, number_localizing=True)
    _certified(strong, hamiltonian, _ground(hamiltonian, scope), 5e-3)
    assert strong["log"]["numerical_objective"] > weak["log"]["numerical_objective"] + 1
    assert len(strong["certificate"]["body"]["multipliers"]) == 5
    # Same local positivity on a true CAR/Jordan--Wigner model.
    fermion = FH.spinless_fermion_graph([str(i) for i in range(4)],
        [(i, (i + 1) % 4, (-1, 0)) for i in range(4)],
        densities=[(i, (i + 1) % 4, 8) for i in range(4)])
    pauli, _ = FH.jordan_wigner_hamiltonian(fermion)
    fscope = SDP.u1_sector_scope(pauli, 1)
    result = NB.certify_numerically(pauli, energy_scope=fscope,
        gram_bases=C.fermion_linear_u1_gram_bases(4) + C.occupation_pair_gram_bases(4),
        u1_charge_graded=True, number_localizing=True)
    _certified(result, pauli, _ground(pauli, fscope), 5e-3)


def _local_enrichment_control():
    # Hold H, N and solver fixed. Direct-bond coherence may be redundant;
    # distance two is a genuinely stronger local level on this boson control.
    for car in (False, True):
        h = _hard_core_boson_ring(4, 1, 2)
        if car:
            f = FH.spinless_fermion_graph([str(i) for i in range(4)],
                [(i,(i+1)%4,(-1, F(1,3))) for i in range(4)],
                densities=[(i,(i+1)%4,2) for i in range(4)])
            h, _ = FH.jordan_wigner_hamiltonian(f)
        scope = SDP.u1_sector_scope(h, 2)
        base = (C.fermion_linear_u1_gram_bases(4) if car else
                SDP.u1_charge_graded_gram_bases(4,1,tuple(range(4)))) + C.occupation_pair_gram_bases(4)
        outputs = []
        for level in (0,1,2,"star"):
            distance = 2 if level == "star" else level
            local = (C.bond_coherence_gram_bases(4, C.particle_coherence_edges(h, fermionic=car, distance=distance),
                                               fermionic=car) if distance else [])
            if level == "star":
                local += C.star_coherence_gram_bases(h, fermionic=car)
            p = SDP.compile_sdp_problem(h, energy_scope=scope, gram_bases=base+local,
                                         u1_charge_graded=True, number_localizing=True)
            r = NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-8,solver_max_iterations=10000,
                                   translation_shape=(4,1),translation_algebra="fermion" if car else "qubit")
            cert, receipt, log = NB.exact_certificate_from_proposal(p,h,r,denominator_limit=10**8)
            assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
            assert log["certified_lower_bound_float"] <= _ground(h,scope)+1e-9
            if outputs:
                assert r["objective"] >= outputs[-1][1]["objective"]-2e-6
            outputs.append((p,r,cert))
        weak, proposal, certificate = outputs[0]
        strong, reduced, _ = outputs[-1]
        if not car:
            assert reduced["objective"] > proposal["objective"]+0.1
        general = NB.solve_relaxation(strong,h,solver="SCS",solver_tolerance=1e-8,solver_max_iterations=10000)
        assert abs(general["objective"]-reduced["objective"]) < 2e-6
        assert sum(d*d for d in reduced["cone_dimensions"]) < sum(d*d for d in general["cone_dimensions"])
        # Exact zero-extension proves old certificates remain feasible, not
        # merely that a floating objective happened to improve.
        field = PH.hamiltonian_field(h)
        parse = lambda value: PH.parse_scalar(value,field)
        body = outputs[-2][2]["body"]  # Entire path level embeds in the star level.
        real = [[[parse(v) for v in row] for row in g["real_part"]] for g in body["gram_matrices"]]
        imaginary = [[[parse(v) for v in row] for row in g["imaginary_part"]] for g in body["gram_matrices"]]
        for block in strong["body"]["gram_blocks"][len(real):]:
            m = len(block["basis_words"])
            real.append([[0]*m for _ in range(m)])
            imaginary.append([[0]*m for _ in range(m)])
        extended = SDP.build_gram_certificate(h,strong,parse(body["lower_bound"]),real,
            imaginary_parts=imaginary,multipliers=[parse(v) for v in body["multipliers"]],
            method="local-enrichment-zero-extension-control")
        assert SDP.verify_sdp_certificate(h,strong,extended)["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        groups = NB._charge_projection_groups(strong)
        assert groups[0] == [0,2]
        assert all(len(group) == 2 for group in groups[1:11])
        assert len(groups) == 18     # 1 global + 6 bond + 4 star + 7 diagonal families
        # One negative local star must not shift unrelated cones. A single
        # shift is sufficient here; its exact price is 7*epsilon, not the
        # sum of diagonal squares of the whole many-block problem.
        affected = groups[7]
        real = [[[field.one() if i == j else field.zero() for j in range(len(block["basis_words"]))]
                 for i in range(len(block["basis_words"]))] for block in strong["body"]["gram_blocks"]]
        imaginary = [[[field.zero() for _ in row] for row in matrix] for matrix in real]
        for i in range(len(real[affected[0]])):
            real[affected[0]][i][i] = -field.one()
        from copy import deepcopy
        before = deepcopy(real)
        repaired,_,lower,paid,iterations = NB._repair_charge_psd(
            strong,h,real,imaginary,field.zero(),field,10**8,1)
        epsilon = repaired[affected[0]][0][0]+field.one()
        assert paid == 7*epsilon and lower == -paid and iterations == 1
        assert all(repaired[i] == before[i] for i in range(len(real)) if i not in affected)
        assert all(SDP.exact_hermitian_psd(r,i) for r,i in zip(repaired,imaginary))
        def failed_progress(message):
            raise OSError("injected local-projection observer failure")
        observed_cert, observed_receipt, _ = NB.exact_certificate_from_proposal(
            strong,h,reduced,denominator_limit=10**8,progress=failed_progress)
        assert observed_cert == outputs[-1][2]
        assert observed_receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        # Refine immutable exact evidence, not an interrupted numerical
        # iterate. Undo a known overpayment without solving another SDP.
        body = observed_cert["body"]
        original_lower = parse(body["lower_bound"])
        real = [[[parse(v) for v in row] for row in g["real_part"]] for g in body["gram_matrices"]]
        imaginary = [[[parse(v) for v in row] for row in g["imaginary_part"]] for g in body["gram_matrices"]]
        added = field.embed(F(1,100))
        for matrix in real:
            for i in range(len(matrix)):
                matrix[i][i] += added
        scalar = SDP.uniform_gram_diagonal_expansion(strong,h)["IIII"][0]
        weakened = SDP.build_gram_certificate(h,strong,original_lower-added*scalar,real,
            imaginary_parts=imaginary,multipliers=[parse(v) for v in body["multipliers"]],
            method="deliberate-common-shift-overpayment-control")
        refined,receipt,log = NB.refine_charge_certificate(h,strong,weakened,target_lower_bound=original_lower)
        assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER and log["incumbent_improved"]
        assert parse(refined["body"]["lower_bound"]) == original_lower
        assert refined["body"]["gram_matrices"] == observed_cert["body"]["gram_matrices"]
        repeated,_,_ = NB.refine_charge_certificate(h,strong,weakened,target_lower_bound=original_lower,
                                                   progress=failed_progress)
        assert repeated == refined
        kept,_,log = NB.refine_charge_certificate(h,strong,observed_cert,target_lower_bound=original_lower+100)
        assert kept == observed_cert and not log["incumbent_improved"]  # target is not trusted
        tampered = deepcopy(weakened)
        tampered["body"]["lower_bound"] = field.one().to_json()
        try:
            NB.refine_charge_certificate(h,strong,tampered,target_lower_bound=original_lower)
        except NB.SDPCertificateRepairFailed:
            pass
        else:
            raise AssertionError("unreplayed incumbent accepted by refinement")
        # Independently expand the new families' diagonal sums, including
        # CAR strings, rather than relying on repair to catch a wrong sum.
        identity_h = PH.make_hamiltonian([str(i) for i in range(4)], [(1,"IIII")],
            family="star-diagonal-sum-control",geometry={},boundary="open",parameters={},coefficient_field=field)
        for first in range(0,8,2):
            stars = C.star_coherence_gram_bases(h, fermionic=car)[first:first+2]
            star_problem = SDP.compile_sdp_problem(identity_h,energy_scope=SDP.u1_sector_scope(identity_h,2),gram_bases=stars,
                                                  u1_charge_graded=True)
            assert SDP.uniform_gram_diagonal_expansion(star_problem,identity_h) == {"IIII": (7*field.one(),field.zero())}
        from contextlib import redirect_stderr
        from io import StringIO
        stream = StringIO()
        with redirect_stderr(stream):
            row = C.run_sos(h,scope=scope,levels=["sdp-u1-car-star-coherence" if car else "sdp-u1-star-coherence"],
                solver="SCS",solver_tolerance=1e-8,denominator_limit=10**8,
                translation_shape=(4,1),translation_algebra="fermion" if car else "qubit")[0]
        assert row["certified"] and row["exact"]["problem"] == strong
        assert "hopping_stars=4 charge_blocks=8 largest_local_block=7" in stream.getvalue()
        assert "charge-to-Pauli family=18/18 done" in stream.getvalue()
        assert "exact repair: charge family=18/18 done" in stream.getvalue()
        assert row["certificate_repair"]["psd_repair_cap_scope"] == "charge-complete-family"
    # On a six-site control the star cross-entries themselves tighten the
    # path level. The fixed seven-word local blocks are not a full-sector
    # construction, and the remaining ED gap must not be hidden.
    h = _hard_core_boson_ring(6,1,2)
    scope = SDP.u1_sector_scope(h,3)
    bases = (SDP.u1_charge_graded_gram_bases(6,1,tuple(range(6))) + C.occupation_pair_gram_bases(6)
             + C.bond_coherence_gram_bases(6,C.particle_coherence_edges(h,distance=2)))
    bounds = []
    for extra in ([],C.star_coherence_gram_bases(h)):
        p = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=bases+extra,
                                     u1_charge_graded=True,number_localizing=True)
        r = NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-8,solver_max_iterations=10000,
                               translation_shape=(6,1))
        _, receipt, log = NB.exact_certificate_from_proposal(p,h,r,denominator_limit=10**8)
        assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        bounds.append(log["certified_lower_bound_float"])
    assert bounds[1] > bounds[0]+0.5 and bounds[1] < _ground(h,scope)-0.1
    # Local corner cones remain separate from the retained global triangle
    # basis during projection, PSD repair, and exact replay.
    h = C.heisenberg_square(2,2,boundary="open")
    scope = SDP.u1_sector_scope(h,2)
    base = C.triangle_augmented_u1_gram_bases(h)
    local = C.heisenberg_corner_gram_bases(h)
    weak = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=base,u1_charge_graded=True,number_localizing=True)
    strong = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=base+local,u1_charge_graded=True,number_localizing=True)
    old = NB.solve_relaxation(weak,h,real_gram=True,solver_tolerance=1e-8)
    new = NB.solve_relaxation(strong,h,real_gram=True,solver_tolerance=1e-8)
    assert new["objective"] >= old["objective"]-2e-6
    cert, receipt, _ = NB.exact_certificate_from_proposal(strong,h,new,denominator_limit=10**8)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    assert PH.parse_scalar(receipt["body"]["lower_bound"],PH.hamiltonian_field(h)).to_float() <= _ground(h,scope)+1e-9
    assert len(NB._charge_projection_groups(strong)) == 5
    # Exercise the actual comparison-level routing and progress path before
    # launching the larger torus. Injected solver failure remains nonterminal.
    from contextlib import redirect_stderr
    from io import StringIO
    stream = StringIO()
    with redirect_stderr(stream):
        row = C.run_sos(h,scope=scope,levels=["sdp-u1-triangle-corners"],
                        solver="CLARABEL",solver_tolerance=1e-8,denominator_limit=10**8)[0]
    assert row["certified"] and row["exact"]["problem"] == strong
    assert "corner triples=4" in stream.getvalue() and "charge-to-Pauli family=5/5 done" in stream.getvalue()
    h = _hard_core_boson_ring(4,1,2)
    scope = SDP.u1_sector_scope(h,2)
    original_solver = NB.solve_relaxation
    try:
        def injected_failure(*args, **kwargs):
            raise NB.SDPSolverUnavailable("injected local-enrichment solver failure")
        NB.solve_relaxation = injected_failure
        for level in ("sdp-u1-path-coherence", "sdp-u1-star-coherence"):
            stream = StringIO()
            with redirect_stderr(stream):
                row = C.run_sos(h,scope=scope,levels=[level])[0]
            assert not row["certified"] and row["exact"] is None
            assert "hopping_distance=2 pairs=6" in stream.getvalue() and "failed type=SDPSolverUnavailable" in stream.getvalue()
            if level.endswith("star-coherence"):
                assert "hopping_stars=4" in stream.getvalue()
    finally:
        NB.solve_relaxation = original_solver


def _shared_correlation_control():
    """Exact inclusion with overlapping old cones, and matched reduced solves."""
    from contextlib import redirect_stderr
    from io import StringIO
    particles = [(False, _hard_core_boson_ring(4,1,2))]
    fermion = FH.spinless_fermion_graph([str(i) for i in range(4)],
        [(i,(i+1)%4,(-1,0)) for i in range(4)],densities=[(i,(i+1)%4,2) for i in range(4)])
    particles.append((True,FH.jordan_wigner_hamiltonian(fermion)[0]))
    cases = []
    for car,h in particles:
        old = ((C.fermion_linear_u1_gram_bases(4) if car else SDP.u1_charge_graded_gram_bases(4,1,tuple(range(4))))
               +C.occupation_pair_gram_bases(4)
               +C.bond_coherence_gram_bases(4,C.particle_coherence_edges(h,fermionic=car,distance=2),fermionic=car)
               +C.star_coherence_gram_bases(h,fermionic=car))
        cases.append((h,old,"sdp-u1-car-shared-particle" if car else "sdp-u1-shared-particle",(4,1),car))
        # A complete certificate on the old shared span must inject into
        # every higher density level, including the unchanged localizers.
        shared = C.shared_particle_gram_bases(h, fermionic=car)
        for degree in (3, 4):
            prefix = "sdp-u1-car" if car else "sdp-u1"
            cases.append((h, shared, prefix+"-shared-particle-density-"+str(degree), (4,1), car))
    h = C.heisenberg_square(2,2,boundary="periodic")
    cases.append((h,C.triangle_augmented_u1_gram_bases(h)+C.heisenberg_corner_gram_bases(h),
                  "sdp-u1-connected-triples",(2,2),False))
    for h,old,level,shape,car in cases:
        scope = SDP.u1_sector_scope(h,2)
        weak = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=old,u1_charge_graded=True,number_localizing=True)
        old_result = NB.certify_numerically(h,energy_scope=scope,gram_bases=old,u1_charge_graded=True,
            number_localizing=True,solver="SCS",solver_tolerance=1e-8)
        stream = StringIO()
        with redirect_stderr(stream):
            row = C.run_sos(h,scope=scope,levels=[level],solver="SCS",solver_tolerance=1e-8,
                solver_max_iterations=10000,denominator_limit=10**8,translation_shape=shape,
                translation_algebra="fermion" if car else "qubit")[0]
        assert row["certified"] and row["lower_bound"] <= _ground(h,scope)+1e-9
        assert row["numerical_objective"] >= old_result["log"]["numerical_objective"]-3e-6
        assert row["solver_status"] in ("optimal","optimal_inaccurate")
        assert row["solver_iterations"] > 0 and all(v >= 0 for v in row["native_residuals"].values())
        assert "shared " in stream.getvalue() and "exact replay done status=CERTIFIED_LOWER_BOUND" in stream.getvalue()
        strong = row["exact"]["problem"]
        field = PH.hamiltonian_field(h)
        parse = lambda v: PH.parse_scalar(v,field)
        blocks = strong["body"]["gram_blocks"]
        real = [[[field.zero() for _ in b["basis_words"]] for _ in b["basis_words"]] for b in blocks]
        imag = [[[field.zero() for _ in b["basis_words"]] for _ in b["basis_words"]] for b in blocks]
        targets = {SDP.u1_charge(b["basis_words"][0]):(i,{w:j for j,w in enumerate(b["basis_words"])})
                   for i,b in enumerate(blocks)}
        body = old_result["certificate"]["body"]
        for block,gram in zip(weak["body"]["gram_blocks"],body["gram_matrices"]):
            target,indices = targets[SDP.u1_charge(block["basis_words"][0])]
            for r,w in enumerate(block["basis_words"]):
                for c,v in enumerate(block["basis_words"]):
                    real[target][indices[w]][indices[v]] += parse(gram["real_part"][r][c])
                    imag[target][indices[w]][indices[v]] += parse(gram["imaginary_part"][r][c])
        multipliers = [parse(v) for v in body["multipliers"]]
        assert strong["body"]["constraint_operators"][:len(multipliers)] == weak["body"]["constraint_operators"]
        multipliers += [field.zero()]*(len(strong["body"]["constraint_operators"])-len(multipliers))
        injected = SDP.build_gram_certificate(h,strong,parse(body["lower_bound"]),real,
            imaginary_parts=imag,multipliers=multipliers,method="shared-overlapping-cone-injection-control")
        assert SDP.verify_sdp_certificate(h,strong,injected)["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        direct = NB.solve_relaxation(strong,h,solver="SCS",solver_tolerance=1e-8,
                                    solver_max_iterations=10000,real_gram=level.endswith("triples"))
        assert abs(direct["objective"]-row["numerical_objective"]) < 3e-6
    original = NB.solve_relaxation
    try:
        def failed(*args,**kwargs):
            raise NB.SDPSolverUnavailable("injected shared-correlation solver failure")
        NB.solve_relaxation = failed
        stream = StringIO()
        with redirect_stderr(stream):
            row = C.run_sos(h,scope=scope,levels=["sdp-u1-connected-plaquettes"])[0]
        assert not row["certified"] and row["exact"] is None and "failed type=SDPSolverUnavailable" in stream.getvalue()
    finally:
        NB.solve_relaxation = original
    # A different filling: improvement must not rest only on N=2 tests.
    h = _hard_core_boson_ring(6,1,2)
    scope = SDP.u1_sector_scope(h,3)
    with redirect_stderr(StringIO()):
        row = C.run_sos(h,scope=scope,levels=["sdp-u1-shared-particle"],solver="SCS",solver_tolerance=1e-8,
            solver_max_iterations=10000,denominator_limit=10**8,translation_shape=(6,1),real_gram=True)[0]
    assert row["certified"] and 0 <= _ground(h,scope)-row["lower_bound"] < 1e-4
    assert row["basis_word_count"] == 142 < 4**6


def _sparse_multiplier_control():
    h = _hard_core_boson_ring(4,1,2)
    scope = SDP.u1_sector_scope(h,2)
    bases = C.shared_particle_gram_bases(h)
    common = dict(energy_scope=scope,gram_bases=bases,u1_charge_graded=True,number_localizing=True,
                  number_hopping_localizing="hard-core-boson")
    dense = SDP.compile_sdp_problem(h,**common)
    sparse = SDP.compile_sdp_problem(h,**common,sparse_multipliers=True)
    a = NB.solve_relaxation(dense,h,solver="SCS",solver_tolerance=1e-8,translation_shape=(4,1))
    b = NB.solve_relaxation(sparse,h,solver="SCS",solver_tolerance=1e-8,translation_shape=(4,1))
    timing = {"wall_seconds","preparation_wall_seconds"}
    assert {k:v for k,v in a.items() if k not in timing} == {k:v for k,v in b.items() if k not in timing}
    first = NB.exact_certificate_from_proposal(dense,h,a,denominator_limit=10**8)
    second = NB.exact_certificate_from_proposal(sparse,h,b,denominator_limit=10**8)
    assert first[1]["body"]["status"] == second[1]["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    for key in ("gram_matrices","multipliers","lower_bound"):
        assert first[0]["body"][key] == second[0]["body"][key]
    from contextlib import redirect_stderr
    from io import StringIO
    with redirect_stderr(StringIO()):
        row = C.run_sos(h,scope=scope,levels=["sdp-u1-shared-particle"],solver="SCS",solver_tolerance=1e-8,
                       denominator_limit=10**8,translation_shape=(4,1),sparse_multipliers=True)[0]
    assert row["certified"] and row["exact"]["problem"] == sparse


def _shared_density_optimality_control():
    from contextlib import redirect_stderr
    from io import StringIO
    for car in (False,True):
        h = _hard_core_boson_ring(4,1,2)
        if car:
            f = FH.spinless_fermion_graph([str(i) for i in range(4)],
                [(i,(i+1)%4,(-1,F(1,3))) for i in range(4)],
                densities=[(i,(i+1)%4,2) for i in range(4)])
            h,_ = FH.jordan_wigner_hamiltonian(f)
        scope = SDP.u1_sector_scope(h,2)
        probes,old_bases = C.particle_optimality_probes(h,fermionic=car)
        same,bases = C.particle_optimality_probes(h,fermionic=car,shared_density=True)
        assert same == probes and len(bases) == 1 and len(bases[0]) == 4
        assert all(set(b) <= set(bases[0]) for b in old_bases)
        assert all(SDP.u1_charge(w) == 0 for w in bases[0])
        common = dict(energy_scope=scope,gram_bases=C.shared_particle_gram_bases(h,fermionic=car),
            u1_charge_graded=True,number_localizing=True,
            number_hopping_localizing="jordan-wigner-fermion" if car else "hard-core-boson",
            stationarity_probes=probes,sparse_multipliers=True)
        old = SDP.compile_sdp_problem(h,**common,ground_state_psd_bases=old_bases)
        new = SDP.compile_sdp_problem(h,**common,ground_state_psd_bases=bases)
        # Each arbitrary Hermitian bond matrix embeds by word injection into
        # the common density matrix. Compare the exact D expansions, including
        # imaginary entries; overlaps add, rather than duplicating coordinates.
        field = PH.hamiltonian_field(h)
        old_real,old_imag = [],[]
        new_real = [[field.zero() for _ in bases[0]] for _ in bases[0]]
        new_imag = [[field.zero() for _ in bases[0]] for _ in bases[0]]
        for b in old_bases:
            re = [[field.embed(2),field.one()],[field.one(),field.embed(3)]]
            im = [[field.zero(),field.one()],[-field.one(),field.zero()]]
            assert SDP.exact_hermitian_psd(re,im)
            old_real.append(re); old_imag.append(im)
            for i,w in enumerate(b):
                for j,v in enumerate(b):
                    new_real[bases[0].index(w)][bases[0].index(v)] += re[i][j]
                    new_imag[bases[0].index(w)][bases[0].index(v)] += im[i][j]
        def extra(problem):
            return {"body":dict(problem["body"],gram_blocks=problem["body"]["gram_blocks"][SDP.ordinary_gram_block_count(problem):])}
        assert SDP.exact_hermitian_psd(new_real,new_imag)
        assert SDP._expand_grams(extra(old),list(zip(old_real,old_imag)),field,hamiltonian=h) == \
               SDP._expand_grams(extra(new),[(new_real,new_imag)],field,hamiltonian=h)
        weak = NB.solve_relaxation(old,h,solver="SCS",solver_tolerance=1e-8,solver_max_iterations=10000)
        full = NB.solve_relaxation(new,h,solver="SCS",solver_tolerance=1e-8,solver_max_iterations=10000)
        with redirect_stderr(StringIO()):
            entry = C.run_sos(h,scope=scope,levels=["sdp-u1-car-shared-particle-optimality" if car
                             else "sdp-u1-shared-particle-optimality"],solver="SCS",solver_tolerance=1e-8,
                             solver_max_iterations=10000,translation_shape=(4,1),
                             translation_algebra="fermion" if car else "qubit",sparse_multipliers=True,
                             denominator_limit=10**8,sector_diagonal_repair=True)[0]
        assert entry["certified"] and entry["exact"]["problem"] == new
        assert abs(entry["numerical_objective"]-full["objective"]) < 2e-6
        assert entry["numerical_objective"] >= weak["objective"]-2e-6
        assert entry["lower_bound"] <= _ground(h,scope)+1e-9
        assert entry["exact"]["receipt"] == SDP.verify_sdp_certificate(h,new,entry["exact"]["certificate"])
    original = NB.solve_relaxation
    try:
        def failed(*args,**kwargs):
            raise NB.SDPSolverUnavailable("injected shared-density-optimality failure")
        NB.solve_relaxation = failed
        stream = StringIO()
        with redirect_stderr(stream):
            row = C.run_sos(h,scope=scope,levels=["sdp-u1-car-shared-particle-optimality"],
                            sparse_multipliers=True,sector_diagonal_repair=True)[0]
        assert not row["certified"] and row["exact"] is None
        assert "shared density optimality:" in stream.getvalue() and "failed type=SDPSolverUnavailable" in stream.getvalue()
    finally:
        NB.solve_relaxation = original


def _local_hopping_optimality_control():
    from contextlib import redirect_stderr
    from io import StringIO
    from itertools import combinations, product
    h = _hard_core_boson_ring(4,1,2)
    scope = SDP.u1_sector_scope(h,2)
    probes, old = C.particle_optimality_probes(h,shared_density=True)
    same, bases = C.particle_optimality_probes(h,local_hopping=True)
    assert same == probes and bases[:1] == old
    bare_probes,bare=C.particle_optimality_probes(h,local_hopping=True,dressed_hopping=False)
    assert bare_probes==probes and bare[:1]==old
    assert all(len(b)==9 and set(b)<set(full) for b,full in zip(bare[1:],bases[1:]))
    edges=set(C.particle_hopping_edges(h))
    triples=[s for s in combinations(range(4),3) if sum(e in edges for e in combinations(s,2))>=2]
    assert len(bases)==1+len(triples)
    for sites,basis in zip(triples,bases[1:]):
        expected={"".join(letters[sites.index(i)] if i in sites else "I" for i in range(4))
                  for letters in product("IZ+-",repeat=3)
                  if letters!=("I","I","I") and letters.count("+")==letters.count("-")}
        assert set(basis)==expected and len(basis)==19
    with redirect_stderr(StringIO()):
        entry=C.run_sos(h,scope=scope,levels=["sdp-u1-shared-hopping-optimality"],solver="SCS",
            solver_tolerance=1e-8,solver_max_iterations=10000,translation_shape=(4,1),
            sparse_multipliers=True,denominator_limit=10**8,sector_diagonal_repair=True)[0]
    assert entry["certified"] and entry["lower_bound"] <= _ground(h,scope)+1e-9
    with redirect_stderr(StringIO()):
        smaller=C.run_sos(h,scope=scope,levels=["sdp-u1-shared-bare-hopping-optimality"],solver="SCS",
            solver_tolerance=1e-8,solver_max_iterations=10000,translation_shape=(4,1),
            sparse_multipliers=True,denominator_limit=10**8,sector_diagonal_repair=True)[0]
    assert smaller["certified"] and smaller["lower_bound"]<=_ground(h,scope)+1e-9
    assert entry["numerical_objective"]>=smaller["numerical_objective"]-2e-6
    assert smaller["exact"]["receipt"]==SDP.verify_sdp_certificate(h,smaller["exact"]["problem"],smaller["exact"]["certificate"])
    assert entry["exact"]["receipt"]==SDP.verify_sdp_certificate(h,entry["exact"]["problem"],entry["exact"]["certificate"])
    # Affine correction must see the complete D offset in the ordinary span.
    problem=entry["exact"]["problem"]
    ordinary_count=len(SDP.u1_charge_graded_gram_bases(4,2,tuple(range(4))))
    for row in problem["body"]["coefficient_constraints"]:
        if any(t["block"]>=ordinary_count for t in row["gram_terms"]):
            assert any(t["block"]<ordinary_count for t in row["gram_terms"])
    # Exact local support assertion with an external fifth site and complex
    # hopping quadratures: a two-local commutator adds at most one site.
    f=PH.RATIONAL_FIELD
    external=PH.make_hamiltonian(list(map(str,range(5))),
        [(F(1,3),"IIXYI"),(-F(1,3),"IIYXI"),(F(2,5),"ZIIIZ")],
        family="local-hopping-support",geometry={},boundary="open",parameters={})
    hs=PH.hamiltonian_pauli_sum(external)
    words=[w[:3]+"II" for w in bases[1]]
    qs=[SDP.gram_basis_operator(w,f,charge_graded=True) for w in words]
    for q in qs:
        for r in qs:
            d=SDP.gram_quadratic_entry(q,r,f,hamiltonian_sum=hs)
            assert all(SDP.pauli_weight(w)<=4 for w in d)
    try: C.particle_optimality_probes(h,fermionic=True,local_hopping=True)
    except ValueError: pass
    else: raise AssertionError("unsupported CAR local D admitted")
    original=NB.solve_relaxation
    try:
        def failed(*args,**kwargs): raise NB.SDPSolverUnavailable("injected local hopping failure")
        NB.solve_relaxation=failed
        stream=StringIO()
        with redirect_stderr(stream):
            row=C.run_sos(h,scope=scope,levels=["sdp-u1-shared-hopping-optimality"],
                          sparse_multipliers=True,sector_diagonal_repair=True)[0]
        assert not row["certified"] and row["exact"] is None
        assert "failed type=SDPSolverUnavailable" in stream.getvalue()
    finally: NB.solve_relaxation=original


def _sector_diagonal_repair_control():
    from copy import deepcopy
    h = _hard_core_boson_ring(4,1,2)
    field = PH.hamiltonian_field(h)
    identity_h = PH.make_hamiltonian([str(i) for i in range(4)],[(1,"IIII")],
        family="sector-diagonal-cost-control",geometry={},boundary="open",parameters={})
    for car in (False,True):
        for number in range(5):
            p = SDP.compile_sdp_problem(identity_h,energy_scope=SDP.u1_sector_scope(identity_h,number),
                gram_bases=C.particle_quadratic_u1_gram_bases(4,fermionic=car),u1_charge_graded=True,
                number_localizing=True,sparse_multipliers=True)
            assert [s for s,c in NB._sector_diagonal_costs(p,identity_h)] == [
                F(number*(number-1),2),number,5+number*(4-number),4-number,F((4-number)*(3-number),2)]
    scope = SDP.u1_sector_scope(h,2)
    bases = C.particle_quadratic_u1_gram_bases(4)
    p = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=bases,u1_charge_graded=True,number_localizing=True)
    real = [[[field.embed(-1 if b == 0 else 1) if i == j else field.zero() for j in range(len(block))]
             for i in range(len(block))] for b,block in enumerate(bases)]
    imaginary = [[[field.zero() for _ in row] for row in block] for block in real]
    expansion = SDP._expand_grams(p,list(zip(real,imaginary)),field)
    test_h = PH.make_hamiltonian([str(i) for i in range(4)],[(r,w) for w,(r,i) in expansion.items()],
        family="sector-diagonal-repair-control",geometry={},boundary="open",parameters={})
    p = SDP.compile_sdp_problem(test_h,energy_scope=SDP.u1_sector_scope(test_h,2),gram_bases=bases,
                                u1_charge_graded=True,number_localizing=True)
    before = deepcopy(real)
    result = NB._repair_sector_charge_psd(p,test_h,real,imaginary,[field.zero()]*5,
                                         field.zero(),field,10**8,2)
    real,imaginary,multipliers,lower,paid,iterations = result
    epsilon = real[0][0][0]+field.one()
    assert paid == epsilon and lower == -epsilon and iterations == 1
    assert real[1:] == before[1:]   # No shift paid on unrelated charge blocks.
    cert = SDP.build_gram_certificate(test_h,p,lower,real,imaginary_parts=imaginary,multipliers=multipliers,
                                     method="exact-sector-diagonal-isolated-defect-control")
    assert SDP.verify_sdp_certificate(test_h,p,cert)["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    # Full actual rounding and refinement paths preserve complete certificate
    # replay and never allow an unphysical target to replace the incumbent.
    p = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=bases,u1_charge_graded=True,number_localizing=True)
    proposal = NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-8)
    try:
        NB.exact_certificate_from_proposal(p,h,dict(proposal,multipliers=proposal["multipliers"][:-1]))
    except NB.SDPCertificateRepairFailed as exc:
        assert "multiplier count" in str(exc)
    else:
        raise AssertionError("missing proposal multiplier silently treated as zero")
    cert,receipt,log = NB.exact_certificate_from_proposal(p,h,proposal,denominator_limit=10**8,
                                                       sector_diagonal_repair=True)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    assert log["psd_repair_cap_scope"] == "sector-charge-block"
    def failed_observer(message): raise OSError("injected sector-repair observer failure")
    same = NB.exact_certificate_from_proposal(p,h,proposal,denominator_limit=10**8,
                                             sector_diagonal_repair=True,progress=failed_observer)
    assert same[:2] == (cert,receipt)
    target = F(str(proposal["objective"]))
    if target < PH.parse_scalar(cert["body"]["lower_bound"],field).as_rational():
        target = PH.parse_scalar(cert["body"]["lower_bound"],field).as_rational()
    new,replay,info = NB.refine_charge_certificate(h,p,cert,target_lower_bound=target,sector_diagonal_repair=True)
    assert replay["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    assert PH.parse_scalar(new["body"]["lower_bound"],field) >= PH.parse_scalar(cert["body"]["lower_bound"],field)
    assert info["psd_repair_cap_scope"] == "sector-charge-block"
    from contextlib import redirect_stderr
    from io import StringIO
    with redirect_stderr(StringIO()):
        entry = C.run_sos(h,scope=scope,levels=["sdp-u1-particle-degree-2"],solver="SCS",
                          solver_tolerance=1e-8,denominator_limit=10**8,sector_diagonal_repair=True)[0]
    assert entry["certified"] and entry["exact"]["receipt"]["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    assert entry["certificate_repair"]["psd_repair_cap_scope"] == "sector-charge-block"
    # An individual pair occupation block is actually scalar (4 I); this
    # control instead supplies one local star, whose weighted occupations
    # are not scalar on the sector. Do not invent a scalar price for it.
    unsupported = SDP.compile_sdp_problem(h,energy_scope=scope,
        gram_bases=SDP.u1_charge_graded_gram_bases(4,1,tuple(range(4)))+C.star_coherence_gram_bases(h),
        u1_charge_graded=True,number_localizing=True)
    try: NB._sector_diagonal_costs(unsupported,h)
    except NB.SDPCertificateRepairFailed: pass
    else: raise AssertionError("nonconstant sector diagonal silently assigned a scalar price")


def _real_momentum_irrep_control():
    from contextlib import redirect_stderr
    from io import StringIO
    sizes,pairs = [1,4,3,6],{1,3}
    mapping, dimensions = NB._real_momentum_irrep_map(sizes,pairs)
    packed, expected = [], []
    for k,m in enumerate(dimensions):
        factor = np.arange(1,m*m+1).reshape(m,m).astype(complex)
        if k in pairs:
            factor += 1j*np.eye(m)
        matrix = factor @ factor.conj().T
        packed.extend(matrix[i,j].real for i in range(m) for j in range(i,m))
        if k in pairs:
            packed.extend(matrix[i,j].imag for i in range(m) for j in range(i+1,m))
            real = NB._realify_momentum_matrix(matrix)
            rotation = np.kron(np.eye(m),np.array([[0,-1],[1,0]]))
            assert np.array_equal(rotation @ real,real @ rotation)
            # Exact integer factorization: this tests PSD and all imaginary
            # multiplicity directions, not just a diagonal/real subfamily.
            factor_real = NB._realify_momentum_matrix(factor)
            assert np.array_equal(real,factor_real @ factor_real.T)
        else:
            real = matrix.real
        expected.extend(real[i,j] for i in range(len(real)) for j in range(i,len(real)))
    assert np.array_equal(mapping @ packed,expected)
    for n in (3,4,6):
        h = _hard_core_boson_ring(n,1,2)
        scope = SDP.u1_sector_scope(h,n//2)
        p = SDP.compile_sdp_problem(h,energy_scope=scope,pauli_weight_max=2,u1_charge_graded=True,
                                   number_localizing=True,sparse_multipliers=True)
        kwargs = dict(solver="SCS",solver_tolerance=1e-8,solver_max_iterations=10000,
                      real_gram=True,translation_shape=(n,1))
        old = NB.solve_relaxation(p,h,**kwargs)
        new = NB.solve_relaxation(p,h,**kwargs,real_momentum_irreps=True)
        assert abs(old["objective"]-new["objective"]) < 3e-6,(n,old["objective"],new["objective"])
        cert,receipt,_ = NB.exact_certificate_from_proposal(p,h,new,denominator_limit=10**8)
        assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        assert PH.parse_scalar(cert["body"]["lower_bound"],PH.hamiltonian_field(h)).to_float() <= _ground(h,scope)+1e-9
        assert new["real_momentum_irrep_pairs"]
    with redirect_stderr(StringIO()):
        row = C.run_sos(h,scope=scope,levels=["sdp-u1-shared-particle"],solver="SCS",solver_tolerance=1e-8,
            solver_max_iterations=10000,denominator_limit=10**8,translation_shape=(6,1),real_gram=True,
            real_momentum_irreps=True,sparse_multipliers=True)[0]
    assert row["certified"] and row["real_momentum_irrep_pairs"]
    for options in ({"real_gram":False,"translation_shape":(6,1)}, {"real_gram":True},
                    {"real_gram":True,"translation_shape":(6,1),"su2_graded":True}):
        try:
            NB.solve_relaxation(p,h,real_momentum_irreps=True,**options)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid real momentum irrep scope accepted")


def _momentum_reduction_control():
    h = C.heisenberg_square(3, 1)
    scope = SDP.u1_sector_scope(h, 1)
    p = SDP.compile_sdp_problem(h, energy_scope=scope, pauli_weight_max=2,
                               u1_charge_graded=True, number_localizing=True)
    for real in (True, False):
        groups, _ = NB._translation_congruences(p, h, (3, 1), real_gram=real)
        for group in groups:
            u = np.hstack([matrix.toarray() for matrix in group])
            u = u / np.linalg.norm(u, axis=0)
            assert np.max(np.abs(u.conj().T @ u - np.eye(u.shape[0]))) < 1e-12
        general = NB.solve_relaxation(p, h, real_gram=real)
        reduced = NB.solve_relaxation(p, h, real_gram=real, translation_shape=(3, 1))
        assert abs(general["objective"] - reduced["objective"]) < 1e-7
        cert, receipt, log = NB.exact_certificate_from_proposal(p, h, reduced)
        _certified({"problem": p, "certificate": cert, "receipt": receipt, "log": log},
                   h, _ground(h, scope), 1e-5)
        assert sum(v ** 2 for v in reduced["cone_dimensions"]) < sum(v ** 2 for v in general["cone_dimensions"])
    # Non-real hopping selects a nonzero momentum. It must NOT be discarded
    # or tied to the opposite momentum by an assumed time-reversal symmetry.
    terms = []
    for i in range(3):
        j = (i + 1) % 3
        for coefficient, letters in ((F(-1, 2), "XX"), (F(-1, 2), "YY"), (F(3, 2), "XY"), (F(-3, 2), "YX")):
            terms.append((coefficient, PH.pauli_word(3, {i: letters[0], j: letters[1]})))
    chiral = PH.make_hamiltonian(["0", "1", "2"], terms, family="chiral-momentum-control",
                                 geometry={}, boundary="periodic", parameters={})
    cp = SDP.compile_sdp_problem(chiral, energy_scope=SDP.u1_sector_scope(chiral, 1),
                                 pauli_weight_max=2, u1_charge_graded=True, number_localizing=True)
    general = NB.solve_relaxation(cp, chiral, solver_tolerance=1e-10)
    reduced = NB.solve_relaxation(cp, chiral, translation_shape=(3, 1), solver_tolerance=1e-10)
    assert abs(general["objective"] - reduced["objective"]) < 1e-7
    assert abs(reduced["objective"] - (1 - 3 * np.sqrt(3))) < 1e-6
    # Odd-Y Pauli basis phases must also be inverted correctly after the
    # real momentum congruence, not only for real ladder basis operators.
    tfim = PH.transverse_field_ising_chain(3, boundary="periodic")
    tp = SDP.compile_sdp_problem(tfim, gram_bases=C.x_parity_graded_gram_bases(3, 2))
    general = NB.solve_relaxation(tp, tfim, real_gram=True)
    reduced = NB.solve_relaxation(tp, tfim, real_gram=True, translation_shape=(3, 1))
    assert abs(general["objective"] - reduced["objective"]) < 1e-7
    cert, receipt, log = NB.exact_certificate_from_proposal(tp, tfim, reduced)
    _certified({"problem": tp, "certificate": cert, "receipt": receipt, "log": log},
               tfim, _ground(tfim), 1e-5)
    # Multiple sites per cell are preserved, not flattened into a different
    # one-site translation. Every basis dimension must still be accounted for.
    ring = _hard_core_boson_ring(6, 1, 2)
    rp = SDP.compile_sdp_problem(ring, energy_scope=SDP.u1_sector_scope(ring, 3),
                                 pauli_weight_max=1, u1_charge_graded=True, number_localizing=True)
    for real in (True, False):
        groups, _ = NB._translation_congruences(rp, ring, (3, 1, 2), real_gram=real)
        for block, group in zip(rp["body"]["gram_blocks"], groups):
            u = np.hstack([matrix.toarray() for matrix in group])
            u = u / np.linalg.norm(u, axis=0)
            assert u.shape[1] == len(block["basis_words"])
            assert np.max(np.abs(u.conj().T @ u - np.eye(u.shape[0]))) < 1e-12
    # Valid SDP, but deliberately non-invariant selected span.
    bases = [list(block["basis_words"]) for block in p["body"]["gram_blocks"]]
    next(block for block in bases if "ZZI" in block).remove("ZZI")
    broken = SDP.compile_sdp_problem(h, energy_scope=scope, gram_bases=bases, u1_charge_graded=True)
    open_h = C.heisenberg_square(3, 1, boundary="open")
    open_p = SDP.compile_sdp_problem(open_h, pauli_weight_max=1)
    for problem, operator, shape in ((broken, h, (3, 1)), (open_p, open_h, (3, 1)), (p, h, (2, 2))):
        try:
            NB._translation_congruences(problem, operator, shape)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid translation reduction accepted")


def _fermionic_translation_and_local_orbits_control():
    from itertools import permutations, product
    # Independent Fock-space permutation signs, used ONLY in this four-mode
    # qualification control. The production operator action enumerates no states.
    n = 4
    matrices = {"I": np.eye(2), "Z": np.diag([1, -1]), "X": np.array([[0, 1], [1, 0]]),
                "Y": np.array([[0, -1j], [1j, 0]]), "+": np.array([[0, 0], [1, 0]]),
                "-": np.array([[0, 1], [0, 0]])}
    dense = {}
    for alphabet in ("IXYZ", "IZ+-"):
        for letters in product(alphabet, repeat=n):
            value = np.ones((1, 1))
            for letter in letters:
                value = np.kron(value, matrices[letter])
            dense["".join(letters)] = value
    for permutation in permutations(range(n)):
        unitary = np.zeros((2 ** n, 2 ** n))
        for state in range(2 ** n):
            occupied = [i for i in range(n) if state & (1 << (n - i - 1))]
            moved = [permutation[i] for i in occupied]
            inversions = sum(a > b for i, a in enumerate(moved) for b in moved[i + 1:])
            target = sum(1 << (n - i - 1) for i in moved)
            unitary[target, state] = (-1) ** inversions
        for word, value in dense.items():
            sign, moved = NB.lattice_word_permutation(word, permutation, fermionic=True)
            assert np.array_equal(unitary @ value @ unitary.T, sign * dense[moved]), (word, permutation)
    for fermionic in (False, True):
        if fermionic:
            f = FH.spinless_fermion_graph([str(i) for i in range(n)],
                [(i, (i + 1) % n, (-1, F(1, 3))) for i in range(n)],
                densities=[(i, (i + 1) % n, 2) for i in range(n)])
            h, _ = FH.jordan_wigner_hamiltonian(f)
            base = C.fermion_linear_u1_gram_bases(n)
        else:
            h = _hard_core_boson_ring(n, 1, 2)
            base = SDP.u1_charge_graded_gram_bases(n, 1, tuple(range(n)))
        scope = SDP.u1_sector_scope(h, 2)
        p = SDP.compile_sdp_problem(h, energy_scope=scope,
            gram_bases=base + C.occupation_pair_gram_bases(n),
            u1_charge_graded=True, number_localizing=True)
        groups, ids = NB._translation_congruences(p, h, (4, 1), real_gram=False,
                                                        fermionic=fermionic)
        # Six pair blocks become two shared local cones: nearest and opposite.
        assert len(set(i for block in ids[3:] for i in block)) == 2
        for group in groups:
            transform = np.hstack([m.toarray() for m in group])
            transform = transform / np.linalg.norm(transform, axis=0)
            assert np.max(np.abs(transform.conj().T @ transform - np.eye(transform.shape[0]))) < 1e-12
        general = NB.solve_relaxation(p, h)
        reduced = NB.solve_relaxation(p, h, translation_shape=(4, 1),
                                     translation_algebra="fermion" if fermionic else "qubit")
        assert abs(general["objective"] - reduced["objective"]) < 1e-7
        assert sum(d*d for d in reduced["cone_dimensions"]) < sum(d*d for d in general["cone_dimensions"])
        cert, receipt, log = NB.exact_certificate_from_proposal(p, h, reduced)
        assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        assert PH.parse_scalar(receipt["body"]["lower_bound"], PH.hamiltonian_field(h)).to_float() <= _ground(h, scope) + 1e-9
        if not fermionic:
            real_reduced = NB.solve_relaxation(p, h, real_gram=True, translation_shape=(4, 1))
            assert abs(real_reduced["objective"] - general["objective"]) < 1e-7
            _, real_receipt, _ = NB.exact_certificate_from_proposal(p, h, real_reduced)
            assert real_receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        if fermionic:
            try:
                NB._translation_congruences(p, h, (4, 1), real_gram=False)
            except ValueError:
                pass
            else:
                raise AssertionError("ordinary qubit permutation accepted as fermion translation")
        # Quadratic charged sectors have nontrivial signed stabilizers (a
        # translated pair can reverse its order). Every character is retained.
        dqg = SDP.compile_sdp_problem(h, energy_scope=scope,
            gram_bases=C.particle_quadratic_u1_gram_bases(n, fermionic=fermionic),
            u1_charge_graded=True, number_localizing=True)
        groups, _ = NB._translation_congruences(dqg, h, (4, 1), real_gram=False, fermionic=fermionic)
        for group in groups:
            transform = np.hstack([m.toarray() for m in group])
            transform = transform / np.linalg.norm(transform, axis=0)
            assert np.max(np.abs(transform.conj().T @ transform - np.eye(transform.shape[0]))) < 1e-12
        if fermionic:
            plain = NB.solve_relaxation(dqg, h)
            momentum = NB.solve_relaxation(dqg, h, translation_shape=(4, 1), translation_algebra="fermion")
            assert abs(plain["objective"] - momentum["objective"]) < 1e-7


def _exact_fourier_assembly_control():
    import scipy.sparse as sparse
    # Nonbinary coefficients must be recovered from exact source rows, not
    # floats; field elements also cancel before Fourier normalization.
    for field in (PH.RATIONAL_FIELD, RF.quadratic_field(2), RF.quadratic_field(3)):
        h = PH.make_hamiltonian(["0"],[(field.one(),"Z")],family="field-assembly",
            geometry={},boundary="open",parameters={},coefficient_field=field)
        keys = {(0,i,i,SDP.GRAM_PART_REAL):i for i in range(4)}
        factor = field.one() if field.depth == 0 else field.sqrt_of_radicand(1)
        def term(i,coefficient):
            return {"block":0,"row":i,"column":i,"part":SDP.GRAM_PART_REAL,
                    "coefficient":coefficient.to_json()}
        rows = [{"gram_terms":[term(0,factor/10),term(1,factor/5),term(2,-3*factor/10)]},
                {"gram_terms":[term(3,field.embed(F(1,10**40)))]}]
        q = sparse.csr_matrix([[4,0],[4,0],[4,0],[0,4]],dtype=np.int64)
        zero = sparse.csr_matrix(q.shape,dtype=np.int64)
        out = NB._assemble_field_translation_system({"body":{"coefficient_constraints":rows}},h,keys,(q,zero))
        assert out[0,0] == 0 and out[1,1] == 1e-40 and out.nnz == 1
        if field.depth and factor*factor == 3:
            # sqrt(3) already belongs to H's field: A and B are not independent.
            rows = [{"gram_terms":[term(0,factor/7),term(1,-field.one()/7)]}]
            q = sparse.csr_matrix([[4],[0],[0],[0]],dtype=np.int64)
            r = sparse.csr_matrix([[0],[4],[0],[0]],dtype=np.int64)
            out = NB._assemble_field_translation_system({"body":{"coefficient_constraints":rows}},h,keys,(q,r))
            assert out.nnz == 0
    # Integer accumulation proves the first entry is ZERO. The second small
    # but genuinely nonzero entry must remain: there is no zero threshold.
    a = sparse.csr_matrix([[0.75, -0.25, -0.5, 0], [0, 0, 0, 2.**-60]])
    q = sparse.csr_matrix([[4, 0], [4, 0], [4, 0], [0, 4]], dtype=np.int64)
    zero = sparse.csr_matrix(q.shape, dtype=np.int64)
    # The deliberately enormous common denominator triggers the safe float
    # fallback instead of overflowing int64. It must not silently zero data.
    out, method = NB._assemble_translation_system(a, (q, zero))
    assert out[0, 0] == 0 and out[1, 1] == 2.**-60
    assert method == "floating-overflow-fallback"
    a = sparse.csr_matrix([[0.75, -0.25, -0.5, 0], [0, 0, 0, 2.**-30]])
    out, method = NB._assemble_translation_system(a, (q, zero))
    assert out[0, 0] == 0 and out[1, 1] == 2.**-30 and method == "exact-QQ-sqrt3"
    out, method = NB._assemble_translation_system(a, (zero, q))
    assert out[0, 0] == 0 and abs(out[1, 1] - np.sqrt(3)*2.**-30) < 1e-24
    assert method == "exact-QQ-sqrt3"
    # Restoring orthonormal coordinates must preserve exact cancellations,
    # shared-cone coordinates, and BOTH parts of a complex Gram matrix.
    character = sparse.csr_matrix([[1, 0], [0, 1], [0, -1], [0, 1j]])
    groups = [[character], [character[[2, 0, 3, 1], :]]]
    for real_gram in (False, True):
        selected = groups if not real_gram else [[matrix.real for matrix in group] for group in groups]
        normalized, scale = NB._normalize_translation_coordinates(selected, [[0], [0]], real_gram=real_gram)
        gram = np.array([[2, 0.2 if real_gram else 0.2+0.3j],
                         [0.2 if real_gram else 0.2-0.3j, 1]])
        packed = [gram[0, 0].real, gram[0, 1].real, gram[1, 1].real]
        if not real_gram:
            packed += [gram[0, 1].imag]
        scaled = scale * packed
        equivalent = np.array([[scaled[0], scaled[1]+(0 if real_gram else 1j*scaled[3])],
                               [scaled[1]-(0 if real_gram else 1j*scaled[3]), scaled[2]]])
        for before, after in zip(selected, normalized):
            f, u = before[0].toarray(), after[0].toarray()
            assert np.max(np.abs(u.conj().T @ u - np.eye(2))) < 1e-12
            assert np.max(np.abs(u @ gram @ u.conj().T - f @ equivalent @ f.conj().T)) < 1e-12
        exact_zero = sparse.csr_matrix((1, len(scale))) @ sparse.diags(scale)
        assert exact_zero.nnz == 0
    # A fifth root lies outside this quadratic kernel; all its characters
    # remain in the numerical fallback and still span the full basis.
    h = _hard_core_boson_ring(5, 1, 2)
    p = SDP.compile_sdp_problem(h, energy_scope=SDP.u1_sector_scope(h, 2),
                               pauli_weight_max=1, u1_charge_graded=True)
    groups, _ = NB._translation_congruences(p, h, (5, 1), real_gram=False)
    for group in groups:
        u = np.hstack([matrix.toarray() for matrix in group])
        u = u / np.linalg.norm(u, axis=0)
        assert np.max(np.abs(u.conj().T @ u - np.eye(u.shape[0]))) < 1e-12


def _native_solver_progress_control():
    from contextlib import redirect_stdout
    from io import StringIO
    h = PH.heisenberg_chain(2)
    p = SDP.compile_sdp_problem(h)
    quiet = NB.solve_relaxation(p, h, solver="SCS")
    output = StringIO()
    with redirect_stdout(output):
        observed = NB.solve_relaxation(p, h, solver="SCS", solver_progress=True)
    assert "iter" in output.getvalue() and "status" in output.getvalue()
    class BrokenObserver:
        def write(self, value):
            raise OSError("observer disconnected")
        def flush(self):
            raise OSError("observer disconnected")
    with redirect_stdout(BrokenObserver()):
        disconnected = NB.solve_relaxation(p, h, solver="SCS", solver_progress=True)
    def fail(message):
        raise RuntimeError("injected exact-observer failure")
    baseline = NB.exact_certificate_from_proposal(p, h, quiet)
    failed_observer = NB.solve_relaxation(p, h, solver="SCS", progress=fail)
    assert NB.exact_certificate_from_proposal(p, h, failed_observer)[:2] == baseline[:2]
    for proposal in (observed, disconnected):
        result = NB.exact_certificate_from_proposal(p, h, proposal, progress=fail)
        assert result[:2] == baseline[:2]
    assert SDP.verify_sdp_certificate(h, p, baseline[0], progress=fail) == baseline[1]
    from contextlib import redirect_stderr
    ring = _hard_core_boson_ring(4, 1, 8)
    options = {"scope": SDP.u1_sector_scope(ring, 2), "levels": ["sdp-u1-particle-degree-2"],
               "solver": "SCS", "solver_tolerance": 1e-9, "solver_progress": True,
               "denominator_limit": 10 ** 9}
    output = StringIO()
    with redirect_stdout(output), redirect_stderr(output):
        observed = C.run_sos(ring, **options)[0]
    assert observed["certified"] and "verify PSD block=" in output.getvalue()
    assert "verify full operator identity done" in output.getvalue()
    with redirect_stdout(BrokenObserver()), redirect_stderr(BrokenObserver()):
        disconnected = C.run_sos(ring, **options)[0]
    assert observed["exact"] == disconnected["exact"]
    original = NB.solve_relaxation
    try:
        def fail_solver(*args, **kwargs):
            raise NB.SDPSolverUnavailable("injected particle solver failure")
        NB.solve_relaxation = fail_solver
        with redirect_stdout(output), redirect_stderr(output):
            failed = C.run_sos(ring, **options)[0]
        assert not failed["certified"] and failed["exact"] is None
        assert "failed type=SDPSolverUnavailable" in output.getvalue()
    finally:
        NB.solve_relaxation = original


def _particle_quadratic_control():
    h = _hard_core_boson_ring(4, 1, 8)
    scope = SDP.u1_sector_scope(h, 2)
    kwargs = {"energy_scope": scope, "gram_bases": C.particle_quadratic_u1_gram_bases(4),
              "u1_charge_graded": True, "number_localizing": True,
              "number_hopping_localizing": "hard-core-boson"}
    general = NB.certify_numerically(h, **kwargs, solver_tolerance=1e-10)
    real = NB.certify_numerically(h, **kwargs, real_gram=True, solver_tolerance=1e-10)
    assert abs(general["log"]["numerical_objective"] - real["log"]["numerical_objective"]) < 1e-7
    _certified(general, h, _ground(h, scope), 1e-4)
    _certified(real, h, _ground(h, scope), 1e-4)
    # Same fixed degree on a larger-particle sector; no degree=N selection.
    h6 = _hard_core_boson_ring(6, 1, 2)
    scope6 = SDP.u1_sector_scope(h6, 3)
    result = NB.certify_numerically(h6, energy_scope=scope6,
        gram_bases=C.particle_quadratic_u1_gram_bases(6), u1_charge_graded=True,
        number_localizing=True, number_hopping_localizing="hard-core-boson",
        real_gram=True, solver_tolerance=1e-9)
    _certified(result, h6, _ground(h6, scope6), 1.0)  # soundness control, not a precision claim
    # Non-real CAR model: both hopping quadratures and the JW strings matter.
    fermion = FH.spinless_fermion_graph([str(i) for i in range(4)],
        [(i, (i + 1) % 4, (-1, F(1, 3))) for i in range(4)],
        densities=[(i, (i + 1) % 4, 3) for i in range(4)])
    fh, _ = FH.jordan_wigner_hamiltonian(fermion)
    fs = SDP.u1_sector_scope(fh, 2)
    result = NB.certify_numerically(fh, energy_scope=fs,
        gram_bases=C.particle_quadratic_u1_gram_bases(4, fermionic=True),
        u1_charge_graded=True, number_localizing=True,
        number_hopping_localizing="jordan-wigner-fermion", solver_tolerance=1e-10)
    _certified(result, fh, _ground(fh, fs), 1e-4)


def _distributed_projection_control():
    h = PH.make_hamiltonian(["0"], [(1, "X")], family="projection-control",
                            geometry={}, boundary="open", parameters={})
    p = SDP.compile_sdp_problem(h, gram_bases=[["I", "X", "Y", "Z"]])
    proposal = {"solver": "control", "solver_status": "untrusted-control", "objective": -3.0,
                "multipliers": [], "gram_real_parts": [np.zeros((4, 4)).tolist()],
                "gram_imaginary_parts": [np.zeros((4, 4)).tolist()]}
    cert, receipt, log = NB.exact_certificate_from_proposal(p, h, proposal)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    assert log["psd_repair_iterations"] == 0
    gram = cert["body"]["gram_matrices"][0]
    field = PH.hamiltonian_field(h)
    real = [[PH.parse_scalar(v, field) for v in row] for row in gram["real_part"]]
    imaginary = [[PH.parse_scalar(v, field) for v in row] for row in gram["imaginary_part"]]
    assert all(real[i][i] == field.embed(F(3, 4)) for i in range(4))
    assert real[0][1] == field.embed(F(1, 4))
    assert imaginary[2][3] == field.embed(F(-1, 4))
    for control in ({"solver_tolerance": 0}, {"solver_tolerance": float("nan")},
                    {"solver_max_iterations": 0}, {"solver_max_iterations": True}):
        try:
            NB.solve_relaxation(p, h, **control)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid solver control accepted")


def _real_triangle_control():
    # One complete three-site operator algebra, but separate U(1) charges.
    h = C.heisenberg_square(3, 1)
    scope = SDP.u1_sector_scope(h, 1)
    bases = C.triangle_augmented_u1_gram_bases(h)
    assert sum(map(len, bases)) == 64
    problem = SDP.compile_sdp_problem(h, energy_scope=scope, gram_bases=bases,
                                      u1_charge_graded=True, number_localizing=True)
    hermitian = NB.solve_relaxation(problem, h)
    real = NB.solve_relaxation(problem, h, real_gram=True)
    assert abs(real["objective"] - hermitian["objective"]) < 1e-6
    assert all(not np.any(block) for block in real["gram_imaginary_parts"])
    cert, receipt, log = NB.exact_certificate_from_proposal(problem, h, real)
    _certified({"problem": problem, "certificate": cert, "receipt": receipt, "log": log},
               h, _ground(h, scope), 1e-5)
    assert {"name": "real_gram", "semantic_role": "lossless_transform", "value": True} in log["controls"]
    # Imaginary Pauli basis words are allowed after an exact i phase gauge.
    xz = PH.make_hamiltonian(["0"], [(1, "X"), (1, "Z")], family="real-control",
                             geometry={}, boundary="open", parameters={})
    result = NB.certify_numerically(xz, gram_bases=[["I", "X", "Z"]], real_gram=True)
    _certified(result, xz, -np.sqrt(2), 1e-6)
    result = NB.certify_numerically(xz, gram_bases=[["I", "X", "Y", "Z"]], real_gram=True)
    _certified(result, xz, -np.sqrt(2), 1e-6)
    tfim = PH.transverse_field_ising_chain(3)
    p = SDP.compile_sdp_problem(tfim, gram_bases=C.x_parity_graded_gram_bases(3, 2))
    phased = NB.solve_relaxation(p, tfim, real_gram=True, solver_tolerance=1e-10)
    general = NB.solve_relaxation(p, tfim, solver_tolerance=1e-10)
    assert abs(phased["objective"] - general["objective"]) < 1e-7
    assert any(np.any(block) for block in phased["gram_imaginary_parts"])
    cert, receipt, log = NB.exact_certificate_from_proposal(p, tfim, phased)
    _certified({"problem": p, "certificate": cert, "receipt": receipt, "log": log},
               tfim, _ground(tfim), 1e-5)
    imaginary_h = PH.make_hamiltonian(["0"], [(1, "Y")], family="imaginary-control",
                                      geometry={}, boundary="open", parameters={})
    for operator, gram in ((imaginary_h, [["I", "X", "Z"]]), (imaginary_h, [["I", "X", "Y", "Z"]])):
        p = SDP.compile_sdp_problem(operator, gram_bases=gram)
        try:
            NB.solve_relaxation(p, operator, real_gram=True)
        except ValueError as exc:
            assert "requires real" in str(exc)
        else:
            raise AssertionError("invalid real-Gram reduction accepted")


def _triangle_progress_control():
    from contextlib import redirect_stderr
    from io import StringIO
    h = C.heisenberg_square(3, 1)
    kwargs = {"scope": SDP.u1_sector_scope(h, 1), "levels": ["sdp-u1-triangle-weight-3"]}
    log = StringIO()
    with redirect_stderr(log):
        observed = C.run_sos(h, **kwargs)[0]
    assert observed["certified"] and "compile done equations=" in log.getvalue()
    assert "real_gram=True" in log.getvalue()
    assert "solve done objective=" in log.getvalue() and "exact replay done status=" in log.getvalue()
    class BrokenObserver:
        def write(self, value):
            raise OSError("observer disconnected")
        def flush(self):
            raise OSError("observer disconnected")
    with redirect_stderr(BrokenObserver()):
        disconnected = C.run_sos(h, **kwargs)[0]
    assert disconnected["exact"] == observed["exact"]
    original = NB.solve_relaxation
    try:
        def fail(*args, **options):
            raise NB.SDPSolverUnavailable("injected triangle control failure")
        NB.solve_relaxation = fail
        log = StringIO()
        with redirect_stderr(log):
            failed = C.run_sos(h, **kwargs)[0]
        assert not failed["certified"] and failed["exact"] is None
        assert "failed type=SDPSolverUnavailable" in log.getvalue()
    finally:
        NB.solve_relaxation = original


def _free_operator_translation_control():
    from copy import deepcopy
    for algebraic in (False, True):
        h = C.honeycomb_hardcore_boson(2,1) if algebraic else _hard_core_boson_ring(4,1,2)
        shape = (2,1,2) if algebraic else (4,1)
        scope = SDP.u1_sector_scope(h,1 if algebraic else 2)
        probes, ground = C.particle_optimality_probes(h,shared_density=True,
                                                     local_hopping=True,dressed_hopping=False)
        bases = SDP.u1_charge_graded_gram_bases(4,2,tuple(range(4)))
        # Opposite pair blocks have a nontrivial stabilizer; keeping only a
        # coset representative would fail the literal invariance check below.
        bases += C.occupation_pair_gram_bases(4)
        p = SDP.compile_sdp_problem(h,energy_scope=scope,gram_bases=bases,u1_charge_graded=True,
            number_localizing=True,number_hopping_localizing="hard-core-boson",
            stationarity_probes=probes,ground_state_psd_bases=ground,sparse_multipliers=True)
        blocks = p["body"]["gram_blocks"]
        groups, ids = NB._translation_congruences(p,h,shape,real_gram=False,invariant_local_blocks=True)
        variable_index = {}
        for b,block in enumerate(blocks):
            n = len(block["basis_words"])
            for r in range(n):
                for c in range(r,n):variable_index[b,r,c,SDP.GRAM_PART_REAL]=len(variable_index)
            for r in range(n):
                for c in range(r+1,n):variable_index[b,r,c,SDP.GRAM_PART_IMAGINARY]=len(variable_index)
        parities = [[w.count("Y")%2 for w in b["basis_words"]] for b in blocks]
        packed, sizes = NB._translation_gram_map(blocks,variable_index,parities,groups,ids,
                                                real_gram=False,exact_roots=True)
        full = NB._assemble_field_translation_system(p,h,variable_index,packed)
        orbits, coefficients, lift = NB._qubit_translation_equations(p,h,shape)
        assert len(orbits["representatives"]) < len(p["body"]["coefficient_constraints"])
        assert lift.shape[1] < lift.shape[0]
        folded = full[orbits["representatives"]]
        for row,(target,sign) in enumerate(orbits["membership"]):
            assert (full.getrow(row) != folded.getrow(target)).nnz == 0
        # Replay every multiplier column exactly in the original operator
        # span, then compare every original coefficient (not just orbit reps).
        operators = SDP.problem_constraint_operators(p,h)
        f = PH.hamiltonian_field(h)
        for col in range(lift.shape[1]):
            exact = {}
            for j,v in enumerate(lift.getcol(col).toarray().ravel()):
                for word,coefficient in operators[j].items():
                    exact[word] = exact.get(word,f.zero())+F(float(v))*coefficient
            for row,(target,sign) in enumerate(orbits["membership"]):
                word = p["body"]["coefficient_constraints"][row]["pauli_word"]
                assert exact.get(word,f.zero()).to_float() == coefficients[target,col]
        rng = np.random.default_rng(731)
        cones = []
        for m in sizes:
            z = rng.normal(size=(m,m))+1j*rng.normal(size=(m,m))
            cones.append(z @ z.conj().T)
        grams = [sum((t @ cones[k] @ t.conj().T for t,k in zip(group,cone_ids)))
                 for group,cone_ids in zip(groups,ids)]
        fingerprints = {(b.get("quadratic_form"),tuple(sorted(b["basis_words"]))): i for i,b in enumerate(blocks)}
        step = [2*((i//2+1)%2)+i%2 for i in range(4)] if algebraic else [1,2,3,0]
        for b,block in enumerate(blocks):
            images = [NB.lattice_word_permutation(w,step)[1] for w in block["basis_words"]]
            target = fingerprints[block.get("quadratic_form"),tuple(sorted(images))]
            positions = [blocks[target]["basis_words"].index(w) for w in images]
            assert np.max(np.abs(grams[b]-grams[target][np.ix_(positions,positions)])) < 1e-11
        general = NB.solve_relaxation(p,h,solver="CLARABEL",solver_tolerance=1e-9)
        reduced = NB.solve_relaxation(p,h,solver="CLARABEL",solver_tolerance=1e-9,translation_shape=shape)
        assert abs(general["objective"]-reduced["objective"]) < 2e-6
        assert reduced["equation_orbits"]["retained_rows"] == len(orbits["representatives"])
        certificate,receipt,log = NB.exact_certificate_from_proposal(p,h,reduced,denominator_limit=10**9)
        assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        assert receipt == SDP.verify_sdp_certificate(h,p,certificate)
        assert PH.parse_scalar(receipt["body"]["lower_bound"],f).to_float() <= _ground(h,scope)+1e-9
        def failed_observer(message): raise OSError("injected translation-row observation failure")
        same = NB.solve_relaxation(p,h,solver="CLARABEL",solver_tolerance=1e-9,translation_shape=shape,
                                   progress=failed_observer)
        assert same["gram_real_parts"] == reduced["gram_real_parts"]
        assert same["multipliers"] == reduced["multipliers"]
        missing = deepcopy(p)
        removed = next(i for i,(target,sign) in enumerate(orbits["membership"]) if orbits["sizes"][target]>1)
        missing["body"]["coefficient_constraints"].pop(removed)
        try: NB._qubit_translation_equations(missing,h,shape)
        except ValueError: pass
        else: raise AssertionError("incomplete translation equation table accepted")


def _independent_free_operator_control():
    field=PH.RATIONAL_FIELD
    operators=[{}, {"XI":field.coerce(2),"IZ":field.coerce(4)},
               {"XI":field.coerce(-3),"IZ":field.coerce(-6)},
               {"XI":field.coerce(1),"ZZ":field.coerce(3)},
               {"XI":field.coerce(5),"IZ":field.coerce(4),"ZZ":field.coerce(9)}]
    reduced,lift=NB._independent_operators(operators)
    assert len(reduced)==2 and lift.shape==(5,2)
    assert reduced==[{"XI":field.coerce(F(1,2)),"IZ":field.one()},
                     {"XI":field.coerce(F(1,3)),"ZZ":field.one()}]
    # Every discarded column has a known exact representation in the retained
    # span; every retained column lifts to the full original operator equation.
    for op,weights in zip(operators,[(0,0),(4,0),(-6,0),(0,3),(4,9)]):
        assert {w:sum((weight*q.get(w,field.zero()) for weight,q in zip(weights,reduced)),field.zero())
                for w in ("XI","IZ","ZZ") if any(weight*q.get(w,field.zero()) for weight,q in zip(weights,reduced))}==op
    for j,q in enumerate(reduced):
        for word in ("XI","IZ","ZZ"):
            actual=sum(float(op.get(word,field.zero()).as_rational())*lift[k,j] for k,op in enumerate(operators))
            assert abs(actual-q.get(word,field.zero()).to_float())<1e-15


def _algebraic_free_operator_control():
    field=RF.quadratic_field(2);root=field.embed(2).square_root()
    operators=[{"XI":root,"IZ":field.one()},{"XI":2*root,"IZ":field.embed(2)}]
    reduced,lift=NB._independent_operators(operators)
    assert len(reduced)==1 and lift.shape==(2,1)
    assert reduced==[{"XI":field.one(),"IZ":1/root}]
    for op,factor in zip(operators,(root,2*root)):
        assert op=={w:factor*v for w,v in reduced[0].items()}


def _krylov_sos_control():
    from copy import deepcopy
    from contextlib import redirect_stderr
    from io import StringIO
    # Independent dense tensor products qualify every column of the reduced
    # Jordan map on three small sizes; no dense operation enters production.
    local={"I":np.eye(2),"X":np.array([[0,1],[1,0]]),
           "Y":np.array([[0,-1j],[1j,0]]),"Z":np.diag([1,-1])}
    def tensor(word):
        matrix=np.array([[1]],dtype=complex)
        for a in word:matrix=np.kron(matrix,local[a])
        return matrix
    for lx,ly in ((2,2),(5,1),(3,2)):
        h=C.heisenberg_square(lx,ly,boundary="periodic");shape=(lx,ly);n=lx*ly
        system=SDP.krylov_pauli_jordan_system(h,shape)
        dimension=len(system["rows"])
        basis=np.zeros((dimension,2**n,2**n),dtype=complex)
        for word,(i,sign) in system["membership"].items():
            if i>=0:basis[i]+=sign*tensor(word)
        a=sum((int(PH.parse_scalar(t["coefficient"],PH.RATIONAL_FIELD).as_rational()*system["scale"])*tensor(t["pauli_word"])
               for t in h["body"]["subject"]["terms"]),np.zeros((2**n,2**n),dtype=complex))
        matrix=np.zeros((dimension,dimension),dtype=np.int64)
        for i,row in enumerate(system["rows"]):
            for j,v in row:matrix[i,j]=v
        acted=(np.einsum("ab,ibc->iac",a,basis)+np.einsum("iab,bc->iac",basis,a))/2
        combined=np.einsum("ij,ikl->jkl",matrix,basis)
        assert np.array_equal(acted,combined),(n,dimension)
        assert not np.any(a.imag)
        exact_a=a.real.astype(np.int64).astype(object)
        power=np.eye(2**n,dtype=object);vector=[0]*dimension;vector[system["identity"]]=1
        for k in range(7):
            assert sum(power[i,i] for i in range(2**n))==2**n*vector[system["identity"]]
            power=exact_a @ power
            vector=[sum(v*vector[j] for j,v in row) for row in system["rows"]]
        polynomial,diagnostics=NB.propose_krylov_annihilator(system)
        value=np.zeros_like(exact_a)
        for coefficient in reversed(polynomial):value=exact_a @ value+coefficient*np.eye(2**n,dtype=object)
        assert not np.any(value),"independent full integer matrix annihilator failed"
        diagonal,lower,bound,diagnostics=NB.krylov_sos_multiplier_proposal(system)
        p=SDP.compile_krylov_sos_problem(h,shape,energy_scope=SDP.u1_sector_scope(h,n//2))
        cert=SDP.build_krylov_sos_certificate(h,p,system["scale"],diagonal,lower,bound)
        receipt=SDP.verify_krylov_sos_certificate(h,p,cert)
        assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
        reference=float(np.linalg.eigvalsh(a)[0])/system["scale"]
        assert -1e-12<=reference-float(bound)<1.1e-6
        if n==4:
            # Extra real roots are allowed: an annihilator need not be minimal.
            extra=[0]*(len(polynomial)+1)
            for j,v in enumerate(polynomial):extra[j]+=100*v;extra[j+1]+=v
            da,db=NB.krylov_jacobi_recurrence(extra)
            weak=SDP.build_krylov_sos_certificate(h,p,system["scale"],da,db,F(-101,system["scale"]))
            assert SDP.verify_krylov_sos_certificate(h,p,weak)["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
            def failed(message):raise OSError("injected Krylov proposer observer failure")
            same=NB.krylov_sos_multiplier_proposal(system,progress=failed)
            assert same==(diagonal,lower,bound,diagnostics)
        print("Krylov independent dense qualification sites=%d coordinates=%d degree=%d" % (n,dimension,len(polynomial)-1),flush=True)
    log=StringIO()
    with redirect_stderr(log):
        entry=C.run_sos(C.heisenberg_square(2,2,boundary="periodic"),
            levels=["sdp-krylov-sos-multiplier"],translation_shape=(2,2))[0]
    assert entry["certified"] and entry["numerical_objective"] is None
    assert "candidate complete" in log.getvalue() and "full replay done status=CERTIFIED_LOWER_BOUND" in log.getvalue()
    assert entry["method_kind"]=="exact-spectral-algebra-with-positive-SOS-multiplier"
    try:NB.propose_krylov_annihilator(system,max_primes=1)
    except NB.SDPCertificateRepairFailed:pass
    else:raise AssertionError("incomplete modular reconstruction became an annihilator")
    # A recurrence with a transient prefix retains implicit zero coefficients.
    for sequence,expected in (([0,0,1,0,0,0,0],[0,0,0,1]),([1,0,0,0,0],[0,1])):
        assert NB._modular_berlekamp_massey(sequence,101)==expected


def _complete_particle_sos_control():
    import sos_dmrg_comparison_candidate as C
    from itertools import combinations
    controls=[(C.heisenberg_square(3,1),2),(C.heisenberg_square(2,2),3),
              (C.honeycomb_hardcore_boson(3,1),3),(C.checkerboard_hardcore_boson(2,1),2)]
    paulis={"I":np.eye(2),"X":np.array([[0,1],[1,0]]),
            "Y":np.array([[0,-1j],[1j,0]]),"Z":np.diag([1,-1])}
    for h,k in controls:
        n=len(h["body"]["subject"]["site_labels"]);scope=SDP.u1_sector_scope(h,k)
        original_eigh,original_eigvalsh=np.linalg.eigh,np.linalg.eigvalsh
        try:
            def forbidden(*a,**kw):raise AssertionError("ED entered the particle SOS constructor")
            np.linalg.eigh=np.linalg.eigvalsh=forbidden
            bound,diagnostics=NB.complete_particle_sos_proposal(h,energy_scope=scope)
            p=SDP.compile_particle_sos_problem(h,energy_scope=scope)
            cert=SDP.build_particle_sos_certificate(h,p,bound)
            receipt=SDP.verify_particle_sos_certificate(h,p,cert)
        finally:np.linalg.eigh,np.linalg.eigvalsh=original_eigh,original_eigvalsh
        assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
        # Independent dense Pauli action, with explicit tensor annihilators.
        field=PH.hamiltonian_field(h);matrix=np.zeros((2**n,2**n),dtype=complex)
        for term in h["body"]["subject"]["terms"]:
            m=np.ones((1,1))
            for letter in term["pauli_word"]:m=np.kron(m,paulis[letter])
            matrix+=PH.parse_scalar(term["coefficient"],field).to_float()*m
        subsets=list(combinations(range(n),k));indices=[sum(1<<(n-1-i) for i in sites) for sites in subsets]
        real,imaginary=SDP.complete_particle_sos_gram(h,energy_scope=scope)
        gram=np.array([[complex(a.to_float(),b.to_float()) for a,b in zip(ar,br)] for ar,br in zip(real,imaginary)])
        assert np.allclose(gram,matrix[np.ix_(indices,indices)],atol=1e-12,rtol=0)
        annihilators=[]
        for word in p["body"]["basis_words"]:
            a=np.ones((1,1))
            for letter in word:a=np.kron(a,np.array([[0,1],[0,0]]) if letter=="-" else np.eye(2))
            annihilators.append(a)
        for i,a in enumerate(annihilators):
            for j,b in enumerate(annihilators):
                unit=(a.conj().T@b)[np.ix_(indices,indices)]
                expected=np.zeros_like(unit);expected[i,j]=1
                assert np.array_equal(unit,expected)
        ref=np.linalg.eigvalsh(matrix[np.ix_(indices,indices)])[0]
        assert 0<ref-float(bound)<2.1e-6,(n,k,bound,ref)
        def failed(_):raise OSError("injected particle SOS observer failure")
        assert NB.complete_particle_sos_proposal(h,energy_scope=scope,progress=failed)==(bound,diagnostics)
    row=C.run_sos(controls[2][0],scope=SDP.u1_sector_scope(controls[2][0],3),levels=["sdp-complete-particle-sos"])[0]
    assert row["certified"] and row["method_kind"]=="complete-fixed-particle-SOS-equivalent-to-full-sector"
    original=NB.complete_particle_sos_proposal
    try:
        def broken(*a,**kw):raise NB.SDPCertificateRepairFailed("injected complete particle proposal failure")
        NB.complete_particle_sos_proposal=broken
        row=C.run_sos(controls[0][0],scope=SDP.u1_sector_scope(controls[0][0],2),levels=["sdp-complete-particle-sos"])[0]
        assert not row["certified"] and row["exact"] is None
    finally:NB.complete_particle_sos_proposal=original
    print("complete particle SOS independent controls PASS sites=3,4,6 full_entries_and_matrix_units=true")


def _number_kernel_control():
    from copy import deepcopy
    from contextlib import redirect_stderr
    from io import StringIO
    # Third-order characters exercise exact sqrt(3) cancellation. No sector
    # vectors enter construction; dense checks below are tiny qualifications.
    for n,shape in ((4,(2,2)),(6,(3,1,2))):
        h=_hard_core_boson_ring(n,1,2) if n==6 else C.heisenberg_square(2,2,boundary="periodic")
        scope=SDP.u1_sector_scope(h,n//2)
        probes,ground=C.particle_optimality_probes(h,shared_density=True)
        p=SDP.compile_sdp_problem(h,energy_scope=scope,pauli_weight_max=2,u1_charge_graded=True,
            number_neutral_degree=3,stationarity_probes=probes,ground_state_psd_bases=ground,sparse_multipliers=True)
        groups,ids=NB._translation_congruences(p,h,shape,real_gram=False,number_kernel=True)
        original,_=NB._translation_congruences(p,h,shape,real_gram=False)
        total=lambda gs:sum(m.shape[1] for g in gs for m in g)
        assert total(original)-total(groups)==2+3*n
        for quotient,full in zip(groups,original):
            original_columns=[m.getcol(c).toarray() for m in full for c in range(m.shape[1])]
            assert all(any(np.array_equal(m.getcol(c).toarray(),column) for column in original_columns)
                       for m in quotient for c in range(m.shape[1]))
        for mutation in ("closure","density_stationarity","basis"):
            bad=deepcopy(p)
            if mutation=="closure":bad["body"]["number_neutral_degree"]=2
            if mutation=="density_stationarity":
                bad["body"]["constraint_operators"]=[r for r in bad["body"]["constraint_operators"] if r["role"]!=SDP.STATIONARITY_ROLE]
            if mutation=="basis":bad["body"]["gram_blocks"][0]["basis_words"].pop()
            try:NB._number_kernel_columns(bad,h)
            except ValueError:pass
            else:raise AssertionError("unqualified number kernel accepted: "+mutation)
        if n==4:
            values=[]
            for kernel in (False,True):
                q=NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-9,solver_max_iterations=10000,
                    translation_shape=shape,number_kernel=kernel)
                values.append(q["objective"])
            assert abs(values[0]-values[1])<3e-6,values
            cert,receipt,_=NB.exact_certificate_from_proposal(p,h,q,denominator_limit=10**9,sector_diagonal_repair=True)
            assert receipt==SDP.verify_sdp_certificate(h,p,cert)
            assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
            assert PH.parse_scalar(receipt["body"]["lower_bound"],PH.RATIONAL_FIELD).to_float()<=_ground(h,scope)+1e-9
    h=C.honeycomb_hardcore_boson(2,1);scope=SDP.u1_sector_scope(h,2)
    log=StringIO()
    with redirect_stderr(log):
        row=C.run_sos(h,scope=scope,levels=["sdp-u1-shared-hopping-number-kernel-optimality"],
            solver="SCS",solver_tolerance=1e-9,solver_max_iterations=10000,translation_shape=(2,1,2),
            sparse_multipliers=True,denominator_limit=10**9,sector_diagonal_repair=True)[0]
    assert row["number_kernel"] and row["certified"],row["note"]
    p=row["exact"]["problem"]
    assert p["body"]["number_neutral_degree"]==3
    assert all(len(b["basis_words"])==19 for b in p["body"]["gram_blocks"][SDP.ordinary_gram_block_count(p)+1:])
    assert row["exact"]["receipt"]==SDP.verify_sdp_certificate(h,p,row["exact"]["certificate"])
    assert row["lower_bound"]<=_ground(h,scope)+1e-9
    assert "solve done objective=" in log.getvalue() and "exact replay done" in log.getvalue()


def _scalar_kernel_stationarity_control():
    import sdp_su2_reduction_candidate as SU2
    from contextlib import redirect_stderr
    from io import StringIO
    from copy import deepcopy
    base=C.heisenberg_square(2,2,boundary="periodic")
    h=PH.make_hamiltonian(base["body"]["subject"]["site_labels"],[(F(2,7),"IIII")]+
        [(PH.parse_scalar(t["coefficient"],PH.RATIONAL_FIELD),t["pauli_word"]) for t in base["body"]["subject"]["terms"]],
        family="scalar-kernel-control",geometry={},boundary="periodic",parameters={})
    probes=C.heisenberg_scalar_pair_stationarity_probes(h)
    p=SDP.compile_sdp_problem(h,pauli_weight_max=2,u1_charge_graded=True,
        stationarity_probes=probes,ground_state_psd_bases=[C.heisenberg_scalar_pair_ground_basis(4)])
    results=[]
    for shape,kernel in ((None,False),(None,True),((2,2),True)):
        q=NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-9,solver_max_iterations=20000,
            su2_graded=True,scalar_ground_probes=True,scalar_ground_kernel=kernel,translation_shape=shape)
        assert len(q["multipliers"])==len(p["body"]["constraint_operators"])
        assert q["solver_status"]=="optimal" and q["native_residuals"]["res_pri"]<5e-9, (
            shape,kernel,q["objective"],q["solver_status"],q["native_residuals"])
        results.append(q)
    assert max(q["objective"] for q in results)-min(q["objective"] for q in results)<1e-7, [
        (q["objective"],q["solver_status"],q["native_residuals"]) for q in results]
    _,_,original_sizes,_=SU2.su2_congruences(p,h,translation_shape=(2,2),scalar_ground_probes=True)
    conserved=SU2.scalar_pair_commutant(h)
    assert len(conserved)==2
    assert sum(results[-1]["cone_dimensions"])==2*sum(original_sizes)-2*len(conserved)
    certificate,receipt,log=NB.exact_certificate_from_proposal(p,h,results[-1],denominator_limit=10**9)
    assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
    assert receipt==SDP.verify_sdp_certificate(h,p,certificate)
    def failed_observer(message):raise OSError("injected stationary-kernel observer failure")
    same=NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-9,solver_max_iterations=20000,
        su2_graded=True,scalar_ground_probes=True,scalar_ground_kernel=True,translation_shape=(2,2),progress=failed_observer)
    assert same["gram_real_parts"]==results[-1]["gram_real_parts"] and same["multipliers"]==results[-1]["multipliers"]
    bad=deepcopy(p);bad["body"]["constraint_operators"]=[]
    try:SU2.su2_congruences(bad,h,translation_shape=(2,2),scalar_ground_probes=True,scalar_ground_kernel=True)
    except ValueError:pass
    else:raise AssertionError("Hamiltonian kernel quotient without its exact multiplier lift accepted")
    # Removing the entire one-dimensional pair cone must retain the original
    # ambient zero Gram shape. This also exercises a constant Hamiltonian term.
    h2=PH.make_hamiltonian(["0","1"],[(F(1,3),"II"),(1,"XX"),(1,"YY"),(1,"ZZ")],
                          family="zero-scalar-cone",geometry={},boundary="periodic",parameters={})
    p2=SDP.compile_sdp_problem(h2,pauli_weight_max=1,u1_charge_graded=True,
        stationarity_probes=C.heisenberg_scalar_pair_stationarity_probes(h2),
        ground_state_psd_bases=[C.heisenberg_scalar_pair_ground_basis(2)])
    q=NB.solve_relaxation(p2,h2,solver="SCS",solver_tolerance=1e-9,su2_graded=True,scalar_ground_probes=True,
                         scalar_ground_kernel=True,translation_shape=(1,1,2))
    assert q["gram_real_parts"][-1]==[[0.]*3 for _ in range(3)]
    assert abs(q["objective"]+F(8,3))<1e-7
    with redirect_stderr(StringIO()):
        row=C.run_sos(h,scope=SDP.u1_sector_scope(h,2),levels=["sdp-su2-weight-3-stationary-optimality"],
            solver="SCS",solver_tolerance=1e-9,solver_max_iterations=20000,translation_shape=(2,2),
            denominator_limit=10**9,sparse_multipliers=True)[0]
    assert row["certified"] and row["scalar_ground_kernel"]
    original=row["exact"]["problem"]
    assert len(original["body"]["constraint_operators"])==1+len(p["body"]["constraint_operators"])
    assert original["body"]["constraint_operators"][1:]==p["body"]["constraint_operators"]
    assert row["exact"]["receipt"]==SDP.verify_sdp_certificate(h,original,row["exact"]["certificate"])
    assert row["lower_bound"]<=_ground(h,SDP.u1_sector_scope(h,2))+1e-9


def _scalar_plaquette_ground_control():
    import sdp_su2_reduction_candidate as SU2
    from contextlib import redirect_stderr
    from io import StringIO
    from copy import deepcopy
    h=C.heisenberg_square(2,2,boundary="periodic")
    local=C.heisenberg_scalar_plaquette_ground_bases(h)
    assert len(local)==1 and len(local[0])==69
    p=SDP.compile_sdp_problem(h,pauli_weight_max=3,u1_charge_graded=True,
        ground_state_psd_bases=[C.heisenberg_scalar_pair_ground_basis(4)]+local)
    exact,ids,sizes,spins=SU2.su2_congruences(p,h,translation_shape=(2,2),scalar_ground_probes=True)
    assert sizes[ids[-1][0]]==13 and len(exact[-1])==4
    variable_index={}
    for b,block in enumerate(p["body"]["gram_blocks"]):
        n=len(block["basis_words"])
        for r in range(n):
            for c in range(r,n):variable_index[b,r,c,SDP.GRAM_PART_REAL]=len(variable_index)
        for r in range(n):
            for c in range(r+1,n):variable_index[b,r,c,SDP.GRAM_PART_IMAGINARY]=len(variable_index)
    packed,count=SU2.packed_gram_map(p["body"]["gram_blocks"],variable_index,exact,ids,sizes)
    full=SU2.assemble_system(p,h,variable_index,packed,count)
    orbits=SU2.invariant_row_orbits(p,h,(2,2))
    folded=SU2.assemble_joint_system(p,h,variable_index,exact,ids,sizes,row_orbits=orbits)
    for row,(target,sign) in enumerate(orbits["membership"]):
        if target<0:assert full.getrow(row).nnz==0
        else:assert (full.getrow(row)!=sign*folded.getrow(target)).nnz==0
    # Independent Pauli commutators verify every reconstructed scalar column;
    # exact rational rank separates all 13 channels, including chirality.
    field=PH.hamiltonian_field(h)
    columns=exact[-1][0][0]
    for i,left in enumerate(columns):
        for j,right in enumerate(columns):
            inner=sum(value[0]*right.get(r,(F(0),F(0)))[0]*F(1,2**(local[0][r].count("+")+local[0][r].count("-")))
                      for r,value in left.items())
            assert inner>0 if i==j else inner==0
    for column in columns:
        operator={}
        for r,(a,b) in column.items():
            assert b==0
            for word,(re,im) in SDP.gram_basis_operator(local[0][r],field,charge_graded=True).items():
                x,y=operator.get(word,(field.zero(),field.zero()))
                operator[word]=(x+a*re,y+a*im)
        operator={w:z for w,z in operator.items() if any(z)}
        SU2.require_invariant_operator(operator,4,field)
    ungrouped=NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-9,solver_max_iterations=20000,
                                 su2_graded=True,scalar_ground_probes=True)
    grouped=NB.solve_relaxation(p,h,solver="SCS",solver_tolerance=1e-9,solver_max_iterations=20000,
                               su2_graded=True,scalar_ground_probes=True,translation_shape=(2,2))
    assert abs(ungrouped["objective"]-grouped["objective"])<1e-7
    with redirect_stderr(StringIO()):
        row=C.run_sos(h,scope=SDP.u1_sector_scope(h,2),levels=["sdp-su2-weight-3-plaquette-optimality"],
            solver="SCS",solver_tolerance=1e-9,solver_max_iterations=20000,
            translation_shape=(2,2),denominator_limit=10**9)[0]
    assert row["certified"] and row["scalar_ground_probes"]
    assert len(row["exact"]["problem"]["body"]["gram_blocks"])==len(p["body"]["gram_blocks"])
    assert row["lower_bound"]<=_ground(h,SDP.u1_sector_scope(h,2))+1e-9
    assert row["exact"]["receipt"]==SDP.verify_sdp_certificate(h,row["exact"]["problem"],row["exact"]["certificate"])
    bad=deepcopy(p);bad["body"]["gram_blocks"][-1]["basis_words"].pop()
    try:SU2.su2_congruences(bad,h,translation_shape=(2,2),scalar_ground_probes=True)
    except ValueError:pass
    else:raise AssertionError("incomplete local scalar ambient span accepted")
    # A translated family with a nontrivial support stabilizer: triangular
    # prism has three four-cycles and six translations. Qualify the local map
    # directly, including the full invariant family image for arbitrary PSDs.
    h6=C.heisenberg_square(3,2,boundary="periodic")
    bases=C.heisenberg_scalar_plaquette_ground_bases(h6)
    blocks=[dict(basis_words=b,quadratic_form=SDP.GROUND_STATE_FORM) for b in bases]
    local_exact,local_ids,local_sizes=SU2._local_scalar_ground_congruences(blocks,6,(3,2),0)
    assert len(bases)==3 and local_sizes==[13]
    transforms,_=SU2.numerical_congruences(local_exact,local_ids,local_sizes)
    rng=np.random.default_rng(842)
    z=rng.normal(size=(13,13))+1j*rng.normal(size=(13,13));g=z @ z.conj().T
    grams=[sum(t @ g @ t.conj().T for t in group) for group in transforms]
    for step in ([1,2,0,4,5,3],[3,4,5,0,1,2]):
        for b,basis in enumerate(bases):
            images=[NB.lattice_word_permutation(w,step)[1] for w in basis]
            target=next(i for i,other in enumerate(bases) if set(other)==set(images))
            positions=[bases[target].index(w) for w in images]
            assert np.max(np.abs(grams[b]-grams[target][np.ix_(positions,positions)]))<1e-10
    try:SU2._local_scalar_ground_congruences(blocks[:-1],6,(3,2),0)
    except ValueError:pass
    else:raise AssertionError("incomplete translated local D family accepted")


def _scalar_pair_ground_control():
    import sdp_su2_reduction_candidate as SU2
    from itertools import combinations
    from contextlib import redirect_stderr
    from io import StringIO
    h=C.heisenberg_square(2,2,boundary="periodic")
    ambient=C.heisenberg_scalar_pair_ground_basis(4)
    assert len(ambient)==18 and all(SDP.u1_charge(w)==0 for w in ambient)
    p=SDP.compile_sdp_problem(h,pauli_weight_max=2,u1_charge_graded=True,ground_state_psd_bases=[ambient])
    exact,ids,sizes,spins=SU2.su2_congruences(p,h,translation_shape=(2,2),scalar_ground_probes=True)
    assert sum(sizes[k] for k in ids[-1])==6
    variable_index={}
    for b,block in enumerate(p["body"]["gram_blocks"]):
        n=len(block["basis_words"])
        for r in range(n):
            for c in range(r,n):variable_index[b,r,c,SDP.GRAM_PART_REAL]=len(variable_index)
        for r in range(n):
            for c in range(r+1,n):variable_index[b,r,c,SDP.GRAM_PART_IMAGINARY]=len(variable_index)
    packed,count=SU2.packed_gram_map(p["body"]["gram_blocks"],variable_index,exact,ids,sizes)
    full=SU2.assemble_system(p,h,variable_index,packed,count)
    orbits=SU2.invariant_row_orbits(p,h,(2,2))
    folded=SU2.assemble_joint_system(p,h,variable_index,exact,ids,sizes,row_orbits=orbits)
    for row,(target,sign) in enumerate(orbits["membership"]):
        if target<0:assert full.getrow(row).nnz==0
        else:assert (full.getrow(row)!=sign*folded.getrow(target)).nnz==0
    ungrouped=NB.solve_relaxation(p,h,solver="CLARABEL",su2_graded=True,scalar_ground_probes=True)
    grouped=NB.solve_relaxation(p,h,solver="CLARABEL",su2_graded=True,scalar_ground_probes=True,translation_shape=(2,2))
    assert abs(ungrouped["objective"]-grouped["objective"])<1e-7
    # Independent dense scalar-pair D expectations in the selected ground
    # sector. Dense states appear only in this tiny qualification oracle.
    f=PH.hamiltonian_field(h);hs=PH.hamiltonian_pauli_sum(h);dh=_dense(h)
    sector=[i for i in range(16) if i.bit_count()==2]
    values,vectors=np.linalg.eigh(dh[np.ix_(sector,sector)])
    psi=np.zeros(16,dtype=complex);psi[sector]=vectors[:,0]
    qs=[];dense_qs=[]
    for i,j in combinations(range(4),2):
        q=PH.make_hamiltonian(list(map(str,range(4))),
            [(1,PH.pauli_word(4,{i:a,j:a})) for a in "XYZ"],
            family="scalar-pair-control",geometry={},boundary="open",parameters={})
        qs.append(PH.hamiltonian_pauli_sum(q));dense_qs.append(_dense(q))
    expected=np.empty((6,6),dtype=complex)
    for i,left in enumerate(qs):
        for j,right in enumerate(qs):
            d=SDP.gram_quadratic_entry(left,right,f,hamiltonian_sum=hs)
            actual=np.zeros((16,16),dtype=complex)
            for w,(a,b) in d.items():
                term=PH.make_hamiltonian(list(map(str,range(4))),[(1,w)],
                    family="D-entry-control",geometry={},boundary="open",parameters={})
                actual+=complex(a.to_float(),b.to_float())*_dense(term)
            q,r=dense_qs[i],dense_qs[j]
            direct=q @ dh @ r-(q @ r @ dh+dh @ q @ r)/2
            assert np.max(np.abs(actual-direct))<1e-12
            expected[i,j]=np.vdot(psi,actual @ psi)
    assert np.linalg.eigvalsh(expected)[0]>-1e-11
    with redirect_stderr(StringIO()):
        entry=C.run_sos(h,scope=SDP.u1_sector_scope(h,2),levels=["sdp-su2-weight-3-scalar-optimality"],
            solver="SCS",solver_tolerance=1e-8,solver_max_iterations=12000,translation_shape=(2,2),
            sparse_multipliers=True,denominator_limit=10**8)[0]
    assert entry["certified"] and entry["energy_scope"]==SDP.u1_sector_scope(h,2)
    assert entry["lower_bound"]<=values[0]+1e-9
    assert entry["exact"]["problem"]["body"]["gram_blocks"][-1]["basis_words"]==ambient
    assert entry["exact"]["receipt"]==SDP.verify_sdp_certificate(h,entry["exact"]["problem"],entry["exact"]["certificate"])
    def failed_observer(message):raise OSError("injected scalar-pair observation failure")
    same=NB.solve_relaxation(p,h,solver="CLARABEL",su2_graded=True,scalar_ground_probes=True,
                            translation_shape=(2,2),progress=failed_observer)
    assert same["gram_real_parts"]==grouped["gram_real_parts"]
    try:SU2.su2_congruences(p,h,translation_shape=(2,2))
    except ValueError:pass
    else:raise AssertionError("undeclared scalar restriction admitted")
    nonlocal_h=PH.make_hamiltonian(list(map(str,range(4))),
        [(1,a+a+b+b) for a in "XYZ" for b in "XYZ"],
        family="four-local-scalar-control",geometry={},boundary="open",parameters={})
    try:
        with redirect_stderr(StringIO()):
            C.run_sos(nonlocal_h,scope=SDP.u1_sector_scope(nonlocal_h,2),
                      levels=["sdp-su2-weight-3-scalar-optimality"])
    except ValueError as exc:assert "two-local" in str(exc)
    else:raise AssertionError("unqualified higher-locality scalar profile admitted")


def _joint_su2_translation_control():
    import sdp_su2_reduction_candidate as SU2
    from itertools import combinations
    from math import comb
    # The complete operator space is compared, not a ground-state sector basis.
    for n in (3,4):
        h=PH.make_hamiltonian([str(i) for i in range(n)],
            [(F(1,4),PH.pauli_word(n,{i:a,j:a})) for i,j in combinations(range(n),2) for a in "XYZ"],
            family="joint-su2-translation",geometry={},boundary="periodic",parameters={})
        p=SDP.compile_sdp_problem(h,pauli_weight_max=2,u1_charge_graded=True)
        exact,ids,sizes,spins=SU2.su2_congruences(p,h,translation_shape=(n,1))
        assert sum((2*j+1)*m for j,m in zip(spins,sizes)) == 1+3*n+9*comb(n,2)
        assert max(sizes) < max(SU2.su2_congruences(p,h)[2])
        numerical,scale=SU2.numerical_congruences(exact,ids,sizes)
        for block,columns in zip(p["body"]["gram_blocks"],numerical):
            full=np.concatenate([v.toarray() for v in columns],axis=1)
            assert np.linalg.matrix_rank(full,tol=1e-9) == len(block["basis_words"])
        # Exact coefficient assembly versus direct complex congruences with
        # generic off-diagonal imaginary multiplicities, including k and -k.
        variable_index={}
        for b,block in enumerate(p["body"]["gram_blocks"]):
            m=len(block["basis_words"])
            for r in range(m):
                for c in range(r,m): variable_index[b,r,c,SDP.GRAM_PART_REAL]=len(variable_index)
            for r in range(m):
                for c in range(r+1,m): variable_index[b,r,c,SDP.GRAM_PART_IMAGINARY]=len(variable_index)
        packed,count=SU2.packed_gram_map(p["body"]["gram_blocks"],variable_index,exact,ids,sizes)
        reference=SU2.assemble_system(p,h,variable_index,packed,count)
        streamed=SU2.assemble_joint_system(p,h,variable_index,exact,ids,sizes)
        assert reference.shape==streamed.shape
        assert (reference!=streamed).nnz==0
        orbits=SU2.invariant_row_orbits(p,h,(n,1))
        folded=SU2.assemble_joint_system(p,h,variable_index,exact,ids,sizes,row_orbits=orbits)
        assert folded.shape[0]<reference.shape[0]
        for row,(representative,sign) in enumerate(orbits["membership"]):
            if representative<0:assert reference.getrow(row).nnz==0
            else:assert (reference.getrow(row)!=sign*folded.getrow(representative)).nnz==0
        rng=np.random.default_rng(804+n);matrices=[];coordinates=[]
        for m in sizes:
            z=rng.normal(size=(m,m))+1j*rng.normal(size=(m,m));g=z @ z.conj().T;matrices.append(g)
            coordinates.extend(g[r,c].real for r in range(m) for c in range(r,m))
            coordinates.extend(g[r,c].imag for r in range(m) for c in range(r+1,m))
        coordinates=np.array(coordinates)*np.array(scale)
        grams=[]
        for b,(columns,cones) in enumerate(zip(numerical,ids)):
            gram=sum(t @ matrices[k] @ t.conj().T for t,k in zip(columns,cones))
            grams.append(gram)
            for (block,r,c,part),i in variable_index.items():
                if block != b: continue
                actual=sum((v.to_float() if isinstance(v,RF.Scalar) else float(v))*coordinates[j]
                           for j,v in packed[i].items())
                expected=gram[r,c].real if part==SDP.GRAM_PART_REAL else gram[r,c].imag
                assert abs(actual-expected)<1e-9
        if n==3:
            # Independently rotate the reconstructed generic Pauli Gram form.
            pwords,pg=NB._charge_group_in_pauli_basis(p,h,{
                "gram_real_parts":[g.real.tolist() for g in grams],
                "gram_imaginary_parts":[g.imag.tolist() for g in grams]},list(range(len(grams))))
            positions=[sum("IXYZ".index(a)*4**(n-i-1) for i,a in enumerate(w)) for w in pwords]
            for axis in range(3):
                rotation=np.eye(4); a,b=[i+1 for i in range(3) if i!=axis]
                rotation[a,a]=rotation[b,b]=np.cos(.371)
                rotation[a,b]=-np.sin(.371);rotation[b,a]=np.sin(.371)
                action=rotation
                for _ in range(n-1):action=np.kron(action,rotation)
                action=action[np.ix_(positions,positions)]
                assert np.max(np.abs(action @ pg @ action.T-pg))<1e-9
        proposals=[NB.solve_relaxation(p,h,solver="CLARABEL",**options) for options in
                   ({},{"su2_graded":True},{"su2_graded":True,"translation_shape":(n,1)})]
        assert max(v["objective"] for v in proposals)-min(v["objective"] for v in proposals)<1e-7
        for proposal in proposals:
            cert,receipt,log=NB.exact_certificate_from_proposal(p,h,proposal)
            assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
        def failed_observer(message): raise OSError("injected joint observation failure")
        observed=NB.solve_relaxation(p,h,solver="CLARABEL",su2_graded=True,
                                   translation_shape=(n,1),progress=failed_observer)
        assert NB.exact_certificate_from_proposal(p,h,observed)[0]==cert
        if n==3:
            shape=[n,1]
            def mutate_external_shape(message):
                if "SU(2) decomposition start" in message:shape[:]=[2,2]
            stable=NB.solve_relaxation(p,h,solver="CLARABEL",su2_graded=True,
                                      translation_shape=shape,progress=mutate_external_shape)
            assert shape==[2,2] and NB.exact_certificate_from_proposal(p,h,stable)[0]==cert
            from copy import deepcopy
            missing=deepcopy(p)
            rows=missing["body"]["coefficient_constraints"]
            rows.pop(next(i for i,r in enumerate(rows) if r["right_hand_side"]["numerator"]))
            try:SU2.invariant_row_orbits(missing,h,(n,1))
            except ValueError as exc:assert "omits a Hamiltonian word" in str(exc)
            else:raise AssertionError("incomplete original equation table accepted")
        for bad_shape in ((2,2),(5,1)) if n==3 else ((3,1),(2,3)):
            try: SU2.su2_congruences(p,h,translation_shape=bad_shape)
            except ValueError: pass
            else: raise AssertionError("invalid joint translation shape accepted")
    h,scope,_,_=C.build_case("heisenberg_square","2x2")
    row=C.run_sos(h,scope=scope,levels=("sdp-su2-weight-3",),solver="SCS",
                  translation_shape=(2,2),solver_tolerance=1e-8,solver_max_iterations=12000,
                  denominator_limit=10**9,sparse_multipliers=True)[0]
    assert row["certified"] and row["energy_scope"]==scope
    assert row["optimization_scope"]==SDP.global_scope()
    assert row["exact"]["receipt"]["body"]["energy_scope"]==scope


def _su2_optimality_control():
    import sdp_su2_reduction_candidate as SU2
    from itertools import product
    from math import cos, sin
    # Exact dimensions/ranks and finite rotations on a nontrivial 3-site
    # operator span. This dense matrix lives in operator coordinates only.
    basis = ["".join(w) for w in product("XYZ", repeat=3)]
    irreps = SU2.operator_irreps(basis)
    assert {j:len(channels) for j, channels in irreps.items()} == {0:1, 1:3, 2:2, 3:1}
    columns = [np.array([complex(*column.get(i, (0, 0))) for i in range(len(basis))])
               for channels in irreps.values() for channel in channels for column in channel]
    assert np.linalg.matrix_rank(np.stack(columns, axis=1), tol=1e-10) == 27
    # A generic PSD multiplicity matrix includes off-diagonal multiplicities.
    rng = np.random.default_rng(734)
    gram = np.zeros((27, 27), dtype=complex)
    from math import comb
    for j, channels in irreps.items():
        z = rng.normal(size=(len(channels), len(channels)))+1j*rng.normal(size=(len(channels), len(channels)))
        g = z @ z.conj().T
        for r in range(2*j+1):
            transform = np.array([[complex(*c[r].get(i, (0, 0))) for c in channels] for i in range(27)])
            gram += transform @ g @ transform.conj().T / comb(2*j, r)
    for axis in (0, 1, 2):
        rotation = np.eye(3)
        a, b = [i for i in range(3) if i != axis]
        rotation[a, a] = rotation[b, b] = cos(0.371)
        rotation[a, b], rotation[b, a] = -sin(0.371), sin(0.371)
        action = np.kron(np.kron(rotation, rotation), rotation)
        assert np.max(np.abs(action @ gram @ action.T - gram)) < 1e-11
    # Reduced and unreduced are the SAME relaxation, including PSD optimality.
    h = PH.make_hamiltonian(["0","1"], [(1,"XX"),(1,"YY"),(1,"ZZ")],
                           family="su2-test",geometry={},boundary="open",parameters={})
    problem = SDP.compile_sdp_problem(h,pauli_weight_max=1,ground_state_psd_bases=[["XI","YI","ZI"]])
    results = [NB.solve_relaxation(problem,h,su2_graded=flag,solver="CLARABEL") for flag in (False,True)]
    assert abs(results[0]["objective"]-results[1]["objective"]) < 1e-7
    assert results[1]["su2_multiplicity_blocks"] == [
        {"spin":0,"multiplicity":1},{"spin":1,"multiplicity":2},{"spin":1,"multiplicity":1}]
    for proposal in results:
        certificate, receipt, log = NB.exact_certificate_from_proposal(problem,h,proposal)
        _certified(dict(problem=problem,certificate=certificate,receipt=receipt,log=log), h, -3, 1e-6)
    def broken_observer(message):
        raise OSError("observation failure control")
    silent = NB.solve_relaxation(problem,h,su2_graded=True,solver="CLARABEL",progress=broken_observer)
    quiet_cert = NB.exact_certificate_from_proposal(problem,h,silent,progress=broken_observer)[0]
    assert quiet_cert == certificate
    non_su2 = PH.make_hamiltonian(["0"],[(1,"Z")],family="non-su2",geometry={},boundary="open",parameters={})
    for invalid_h, invalid_p in (
        (h,SDP.compile_sdp_problem(h,energy_scope=SDP.u1_sector_scope(h,1),pauli_weight_max=1)),
        (h,SDP.compile_sdp_problem(h,gram_bases=[["II","XX","YY","ZZ"]])),
        (non_su2,SDP.compile_sdp_problem(non_su2,pauli_weight_max=1))):
        try:
            SU2.su2_congruences(invalid_p,invalid_h)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid SU(2) scope/span accepted")
    # Independent dense expectation check on a noncommuting, frustrated ring.
    n = 4
    terms = [(F(1,4),PH.pauli_word(n,{i:a,j:a}))
             for i,j in ((0,1),(1,2),(2,3),(3,0),(0,2)) for a in "XYZ"]
    h = PH.make_hamiltonian(list(map(str,range(n))),terms,family="frustrated-control",geometry={},boundary="open",parameters={})
    probes, psd = C.heisenberg_optimality_probes(h)
    # Independent dense evaluation of EVERY local-optimality matrix in a
    # true ground state; this check does not use coefficient compilation.
    dense_h = _dense(h)
    energies, states = np.linalg.eigh(dense_h)
    psi = states[:,0]
    matrices = {"I":np.eye(2),"X":np.array([[0,1],[1,0]]),
                "Y":np.array([[0,-1j],[1j,0]]),"Z":np.diag([1,-1])}
    def dense_operator(operator):
        value = np.zeros_like(dense_h)
        for word,(re,im) in operator.items():
            term = np.array([[1]],dtype=complex)
            for a in word:
                term = np.kron(term,matrices[a])
            value += complex(re.to_float(),im.to_float())*term
        return value
    field = PH.hamiltonian_field(h)
    for basis_words in psd:
        qs = [SDP.gram_basis_operator(w,field,charge_graded=False) for w in basis_words]
        dense_qs = [dense_operator(q) for q in qs]
        expectation = np.zeros((len(qs),len(qs)),dtype=complex)
        for r,q in enumerate(qs):
            for c,u in enumerate(qs):
                entry = dense_operator(SDP.gram_quadratic_entry(q,u,field,hamiltonian_sum=PH.hamiltonian_pauli_sum(h)))
                direct = dense_qs[r].conj().T@dense_h@dense_qs[c]
                product_q = dense_qs[r].conj().T@dense_qs[c]
                direct -= (dense_h@product_q+product_q@dense_h)/2
                assert np.max(np.abs(entry-direct)) < 1e-12
                expectation[r,c] = np.vdot(psi,entry@psi)
        assert np.linalg.eigvalsh(expectation)[0] > -1e-12
    base = SDP.compile_sdp_problem(h,pauli_weight_max=2)
    strong = SDP.compile_sdp_problem(h,pauli_weight_max=2,stationarity_probes=probes,ground_state_psd_bases=psd)
    # Redundant optimality cones put this fixture on a degenerate PSD face.
    # Clarabel can fail there before returning a proposal; use SCS for this
    # control in both formulations. Keep exact replay and accuracy checks below.
    old = NB.solve_relaxation(base,h,su2_graded=True,solver="SCS")
    new = NB.solve_relaxation(strong,h,su2_graded=True,solver="SCS")
    assert new["objective"] >= old["objective"]-1e-7
    # Redundant ground-optimality cones can return optimal_inaccurate; this
    # numerical tolerance is NOT the certified-bound soundness check below.
    assert new["objective"] <= _ground(h)+1e-6
    certificate, receipt, log = NB.exact_certificate_from_proposal(strong,h,new)
    _certified(dict(problem=strong,certificate=certificate,receipt=receipt,log=log),h,_ground(h),1e-5)
    # U(1) optimality remains sector-preserving through charge projection and
    # translation cone sharing, including CAR signs on hopping probes.
    for fermionic in (False, True):
        if fermionic:
            model = FH.spinless_fermion_graph(list(map(str,range(4))),
                [(i,(i+1)%4,(-1,0)) for i in range(4)],densities=[(i,(i+1)%4,2) for i in range(4)])
            particle, _ = FH.jordan_wigner_hamiltonian(model)
        else:
            particle = _hard_core_boson_ring(4,1,2)
        scope = SDP.u1_sector_scope(particle,2)
        stationary, psd = C.particle_optimality_probes(particle,fermionic=fermionic)
        bases = (C.fermion_linear_u1_gram_bases(4) if fermionic else SDP.u1_charge_graded_gram_bases(4,1,range(4)))
        bases += C.occupation_pair_gram_bases(4)
        bases += C.bond_coherence_gram_bases(4,C.particle_coherence_edges(particle,fermionic=fermionic,distance=2),fermionic=fermionic)
        bases += C.star_coherence_gram_bases(particle,fermionic=fermionic)
        problem = SDP.compile_sdp_problem(particle,energy_scope=scope,gram_bases=bases,
            u1_charge_graded=True,number_localizing=True,stationarity_probes=stationary,ground_state_psd_bases=psd)
        proposal = NB.solve_relaxation(problem,particle,solver="SCS",solver_tolerance=1e-7,translation_shape=(4,1),
                                      translation_algebra="fermion" if fermionic else "qubit")
        certificate, receipt, log = NB.exact_certificate_from_proposal(problem,particle,proposal)
        assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, receipt["body"]["rejection_reason"]
        value = SDP.replay_lower_bound_receipt(receipt,particle,problem,certificate).to_float()
        assert value <= _ground(particle,scope)+1e-9
        assert proposal["objective"]-value < 1e-5
        baseline = SDP.compile_sdp_problem(particle,energy_scope=scope,gram_bases=bases,
            u1_charge_graded=True,number_localizing=True)
        old = NB.solve_relaxation(baseline,particle,solver="SCS",solver_tolerance=1e-7,translation_shape=(4,1),
                                  translation_algebra="fermion" if fermionic else "qubit")
        assert proposal["objective"] >= old["objective"]-1e-6


def main() -> int:
    if not NB.solver_available():
        print("sdp_numerical_backend_candidate_test: DEPENDENCY_MISSING cvxpy (install requirements-sdp-solver.txt); "
              "this is an operational state, not a pass")
        return 3
    _shared_density_optimality_control()
    _local_hopping_optimality_control()
    _sector_diagonal_repair_control()
    _real_momentum_irrep_control()
    _sparse_multiplier_control()
    _shared_correlation_control()
    _joint_su2_translation_control()
    _scalar_pair_ground_control()
    _scalar_plaquette_ground_control()
    _independent_free_operator_control()
    _algebraic_free_operator_control()
    _scalar_kernel_stationarity_control()
    _number_kernel_control()
    _krylov_sos_control()
    _complete_particle_sos_control()
    _free_operator_translation_control()
    _su2_optimality_control()
    solvers_used = set()
    _local_enrichment_control()
    _momentum_reduction_control()
    _fermionic_translation_and_local_orbits_control()
    _exact_fourier_assembly_control()
    _native_solver_progress_control()
    _particle_quadratic_control()
    _distributed_projection_control()
    _real_triangle_control()
    _triangle_progress_control()
    _occupation_positivity_control()
    # 1. Two-site Heisenberg XX+YY+ZZ: the support relaxation is exact (-3).
    heisenberg = PH.heisenberg_chain(2)
    result = NB.certify_numerically(heisenberg)
    _certified(result, heisenberg, _ground(heisenberg), 1e-6)
    solvers_used.add(result["log"]["solver"])
    # 2. Single qubit X + Z: weight-one basis reaches -sqrt 2 (irrational optimum, rational certificate).
    xz = PH.make_hamiltonian(["0"], [(1, "X"), (1, "Z")], family="x-plus-z", geometry={}, boundary="open", parameters={})
    result = NB.certify_numerically(xz, pauli_weight_max=1)
    value = _certified(result, xz, -np.sqrt(2), 1e-6)
    termwise = PH.parse_rational(SDP.build_termwise_certificate(xz)[1]["body"]["lower_bound"])
    assert value > float(termwise)
    # 3. TFIM chain of three sites, weight-two hierarchy, both solvers.
    tfim = PH.transverse_field_ising_chain(3)
    for solver in ("CLARABEL", "SCS"):
        result = NB.certify_numerically(tfim, pauli_weight_max=2, solver=solver, solver_tolerance=1e-8 if solver == "CLARABEL" else 1e-7)
        _certified(result, tfim, _ground(tfim), 1e-4)
        solvers_used.add(solver)
    # 4. Fixed particle number: hard-core boson ring, N = 2 of 4, multiplier as a free variable.
    ring = _hard_core_boson_ring(4, 1, 2)
    global_ground = _ground(ring)
    scope = next(SDP.u1_sector_scope(ring, number) for number in range(5)
                 if _ground(ring, SDP.u1_sector_scope(ring, number)) > global_ground + 0.05)
    result = NB.certify_numerically(ring, energy_scope=scope, pauli_weight_max=2)
    sector_ground = _ground(ring, scope)
    sector_value = _certified(result, ring, sector_ground, 5e-2)
    assert len(result["certificate"]["body"]["multipliers"]) == 1
    assert sector_value > global_ground + 1e-3            # the sector bound exceeds the global ground energy
    # 4b. The identical weight-two relaxation in a U(1)-charge eigenoperator
    #     basis has smaller PSD blocks and survives exact twirling and repair.
    charged = NB.certify_numerically(
        ring, energy_scope=scope, pauli_weight_max=2, u1_charge_graded=True)
    charged_value = _certified(charged, ring, sector_ground, 5e-2)
    block_sizes = [len(block["basis_words"])
                   for block in charged["problem"]["body"]["gram_blocks"]]
    assert block_sizes == [6, 16, 23, 16, 6]
    assert max(block_sizes) < result["problem"]["body"]["basis_policy"]["basis_word_count"]
    assert abs(charged["log"]["numerical_objective"] - result["log"]["numerical_objective"]) < 1e-5
    assert abs(charged_value - sector_value) < 5e-3
    assert charged["log"]["u1_charge_twirling_replayed"] is True
    # 5. Real quadratic field: H = (X + Z)/sqrt 2 with exact ground energy -1.
    K = RF.quadratic_field(2)
    r2 = K.sqrt_of_radicand(1)
    field_model = PH.make_hamiltonian(["0"], [(r2 / 2, "X"), (r2 / 2, "Z")], family="x-plus-z-over-sqrt2",
                                      geometry={}, boundary="open", parameters={}, coefficient_field=K)
    result = NB.certify_numerically(field_model, pauli_weight_max=1)
    _certified(result, field_model, -1.0, 1e-6)
    assert result["certificate"]["body"]["coefficient_field"] == K.to_json()
    # 6. Spinless fermions through Jordan--Wigner, fixed N = 2 of 4, weight-two basis.
    fermion = FH.spinless_fermion_chain(4, hopping_amplitude=1, density_coupling="1/2")
    pauli, _ = FH.jordan_wigner_hamiltonian(fermion)
    fermion_scope = SDP.u1_sector_scope(pauli, 2)
    result = NB.certify_numerically(pauli, energy_scope=fermion_scope, pauli_weight_max=2)
    _certified(result, pauli, _ground(pauli, fermion_scope), 5e-2)
    car_bases = [
        ["-III", "Z-II", "ZZ-I", "ZZZ-"],
        ["IIII", "IIIZ", "IIZI", "IZII", "ZIII"],
        ["+III", "Z+II", "ZZ+I", "ZZZ+"],
    ]
    charged_car = NB.certify_numerically(
        pauli, energy_scope=fermion_scope, gram_bases=car_bases,
        u1_charge_graded=True)
    _certified(charged_car, pauli, _ground(pauli, fermion_scope), 2e-1)
    assert charged_car["problem"]["body"]["basis_policy"]["kind"] == SDP.BASIS_POLICY_U1_CHARGE_EXPLICIT
    assert charged_car["log"]["u1_charge_twirling_replayed"] is True
    # 7. Coarse rounding of the irrational X + Z optimum forces residual absorption and the
    #    positivity repair path; the result is still exactly certified and still sound.
    coarse = NB.certify_numerically(xz, pauli_weight_max=1, denominator_limit=7)
    receipt = coarse["receipt"]
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, receipt["body"]["rejection_reason"]
    assert coarse["log"]["residual_absorptions"] >= 1
    coarse_value = PH.parse_rational(receipt["body"]["lower_bound"])
    assert float(coarse_value) <= -np.sqrt(2) + 1e-9
    assert coarse["log"]["psd_repair_iterations"] >= 1 or coarse["log"]["residual_absorptions"] >= 1
    # 7b. Many blocks, each needing its own positivity shift: the repair cap applies per block,
    #     so a problem with more blocks than the cap is still repaired and certified.
    many_blocks = SDP.compile_sdp_problem(heisenberg, gram_bases=[["II", "XX"], ["II", "YY"], ["II", "ZZ"]] * 25)
    assert len(many_blocks["body"]["gram_blocks"]) == 75 > NB.MAX_REPAIR_ITERATIONS
    # Above the exact optimum: even minimum-norm affine projection leaves
    # all 75 identical blocks indefinite, so every block must be repaired.
    fabricated = {"solver": "fabricated", "solver_status": "n/a", "objective": -3.0 + 0.02,
                  "multipliers": [],
                  "gram_real_parts": [[[1.0 / 75, 1.0 / 75 + 0.01], [1.0 / 75 + 0.01, 1.0 / 75]]] * 75,   # slightly indefinite blocks
                  "gram_imaginary_parts": [[[0.0, 0.0], [0.0, 0.0]]] * 75, "controls": []}
    certificate, receipt, log = NB.exact_certificate_from_proposal(many_blocks, heisenberg, fabricated, denominator_limit=10 ** 6)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, receipt["body"]["rejection_reason"]
    assert log["psd_repair_iterations"] > NB.MAX_REPAIR_ITERATIONS
    assert float(PH.parse_rational(receipt["body"]["lower_bound"])) <= -3.0 + 1e-9
    # 8. Tampered proposals cannot pass: the exact replayer rejects a bound above the optimum.
    problem = SDP.compile_sdp_problem(heisenberg)
    proposal = NB.solve_relaxation(problem, heisenberg)
    proposal["objective"] = proposal["objective"] + 0.5
    certificate, receipt, _ = NB.exact_certificate_from_proposal(problem, heisenberg, proposal)
    assert receipt["body"]["status"] == SDP.STATUS_REJECTED or float(PH.parse_rational(receipt["body"]["lower_bound"])) <= -3 + 1e-9
    # 9. Typed operational errors.
    try:
        NB.solve_relaxation(problem, heisenberg, solver="MOSEK")
    except NB.SDPSolverUnavailable:
        pass
    else:
        raise AssertionError("unsupported solver was accepted")
    try:
        NB.exact_certificate_from_proposal(problem, heisenberg, proposal, denominator_limit=0)
    except NB.SDPCertificateRepairFailed:
        pass
    else:
        raise AssertionError("invalid denominator limit was accepted")
    print("sdp_numerical_backend_candidate_test: PASS solvers=%s heisenberg_exact=true irrational_optimum_rational_certificate=true "
          "tfim_weight2=true u1_sector_multiplier_variable=true u1_charge_blocks=true real_field=true jordan_wigner_sector=true "
          "coarse_rounding_repaired=true solver_output_trusted=false" % ",".join(sorted(solvers_used)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
