"""Whole representation categories and the nontrivial V4 cocycle control.

Restriction to an order-two subgroup gives omega(g,g,g)=-1, whereas the four
formal normalized 2-cochain factors in every coboundary cancel there. This
obstructs all U(1)-valued coboundaries, not just a finite cochain search.
The optional native driver retains the independent exact matrix and pivotal
checks alongside full legacy Rep(A4) reproduction and the S4 controls.
"""
from itertools import permutations, product
from pathlib import Path
import argparse
import copy
import os
import subprocess
import json
from unittest.mock import patch

import sympy as S
from autotqft.evidence import category_contract as db_schema
from autotqft.backends import exact_algebraic as ALGEBRAIC
from autotqft.completion import ConstructionUnsupported, representations as REP
import solver_verifier_causal_product_modular_projection_independent as INDEPENDENT

FIXTURE = Path(__file__).resolve().parent/"fixtures"/"mult_control_a4.spec.json"


ZERO = (0, 0)
V4 = ((0,0),(1,0),(0,1),(1,1))


def v4_add(x, y):
    return (x[0]^y[0], x[1]^y[1])


def v4_action(x):
    return (x[1], x[0]^x[1])


EXPECTED_CHANGED_F_SIGNATURES = {
    "3|3|3|1pp|3|3|1|1|1|1":
        ("alg", (1, -1, 1), 1, -1),
    "3|3|3|1pp|3|3|2|1|2|1":
        ("alg", (1, -1, 1), 1, 1),
    "3|3|3|1p|3|3|1|1|1|1":
        ("alg", (1, -1, 1), 1, 1),
    "3|3|3|1p|3|3|2|1|2|1":
        ("alg", (1, -1, 1), 1, -1),
    "3|3|3|1|3|3|1|1|1|1": ("rat", -1, 1),
    "3|3|3|1|3|3|2|1|2|1": ("rat", -1, 1),
    "3|3|3|3|1pp|1pp|1|1|1|1": ("rat", -1, 3),
    "3|3|3|3|1pp|1p|1|1|1|1": ("rat", -1, 3),
    "3|3|3|3|1pp|1|1|1|1|1":
        ("alg", (-1, 0, 27), -1, 0),
    "3|3|3|3|1pp|3|1|1|2|1":
        ("alg", (1, -1, 1), 1, 1),
    "3|3|3|3|1p|1pp|1|1|1|1": ("rat", -1, 3),
    "3|3|3|3|1p|1p|1|1|1|1": ("rat", -1, 3),
    "3|3|3|3|1p|1|1|1|1|1":
        ("alg", (-1, 0, 27), -1, 0),
    "3|3|3|3|1p|3|1|1|2|1":
        ("alg", (1, -1, 1), 1, -1),
    "3|3|3|3|1|1pp|1|1|1|1":
        ("alg", (-1, 0, 3), -1, 0),
    "3|3|3|3|1|1p|1|1|1|1":
        ("alg", (-1, 0, 3), -1, 0),
    "3|3|3|3|1|1|1|1|1|1": ("rat", -1, 3),
    "3|3|3|3|1|3|1|1|2|1":
        ("alg", (-3, 0, 1), -1, 0),
    "3|3|3|3|3|1pp|1|2|1|1":
        ("alg", (1, -3, 9), 1, -1),
    "3|3|3|3|3|1p|1|2|1|1":
        ("alg", (1, -3, 9), 1, 1),
    "3|3|3|3|3|1|1|2|1|1":
        ("alg", (-1, 0, 27), -1, 0),
    "3|3|3|3|3|3|1|1|2|2": ("rat", -1, 1),
}


def _exact_selector_signature(value):
    if "rat" in value:
        return ("rat", *value["rat"])
    exact = ALGEBRAIC.decode(value)
    return ("alg", tuple(value["coeffs"]), int(S.sign(S.re(exact))), int(S.sign(S.im(exact))))


def _normalized_delta2_formal_exponents(x, y, z):
    """Formal exponent vector of d(beta)(x,y,z) for normalized beta."""
    exponents = {}

    def add(pair, exponent):
        # A normalized 2-cochain is one on pairs containing the identity.
        if ZERO in pair:
            return
        exponents[pair] = exponents.get(pair, 0) + exponent
        if exponents[pair] == 0:
            del exponents[pair]

    add((y, z), 1)
    add((x, v4_add(y, z)), 1)
    add((v4_add(x, y), z), -1)
    add((x, y), -1)
    return exponents


def _check_cocycle():
    triples = product(V4, repeat=3)
    assert all(
        REP.a4_cocycle(x, y, z) == 1
        for x, y, z in triples
        if ZERO in (x, y, z))

    for x, y, z, t in product(
            V4, repeat=4):
        delta = (
            REP.a4_cocycle(y, z, t) *
            REP.a4_cocycle(v4_add(x, y), z, t) *
            REP.a4_cocycle(
                x, v4_add(y, z), t) *
            REP.a4_cocycle(
                x, y, v4_add(z, t)) *
            REP.a4_cocycle(x, y, z))
        assert delta == 1

    assert all(
        v4_action(
            v4_action(
                v4_action(x))) == x
        for x in V4)
    assert all(
        REP.a4_cocycle(
            v4_action(x),
            v4_action(y),
            v4_action(z)) ==
        REP.a4_cocycle(x, y, z)
        for x, y, z in product(
            V4, repeat=3))

    generator = (1, 0)
    assert REP.a4_cocycle(
        generator, generator, generator) == -1
    assert _normalized_delta2_formal_exponents(
        generator, generator, generator) == {}


def _check_exact_parent(ordinary):
    generated = db_schema.validate_spec_v3(REP.alternating_four(twisted=True))

    assert generated["labels"] == ordinary["labels"]
    assert generated["unit"] == ordinary["unit"]
    assert generated["N"] == ordinary["N"]
    assert generated["R"] == {}
    assert not generated["unrecognised"]
    assert len(generated["F"]) == 123
    assert set(generated["F"]) == set(ordinary["F"])

    changed = {
        key: _exact_selector_signature(value)
        for key, value in generated["F"].items()
        if _exact_selector_signature(value) !=
        _exact_selector_signature(ordinary["F"][key])
    }
    assert changed == EXPECTED_CHANGED_F_SIGNATURES
    return generated


def _run_twisted_julia(generated):
    from autotqft.backends import julia_process as BACKEND
    runtime = BACKEND.JuliaProcessRuntime.from_environment(os.environ)
    tampered = copy.deepcopy(generated)
    tampered["F"]["3|3|3|3|1|1|1|1|1|1"] = {"rat": [1,3]}
    # Keep the original exact input serialization and independent driver.
    inputs = {"a4-twisted.json": json.dumps(generated,sort_keys=True).encode(),
              "a4-twisted-tampered.json": json.dumps(tampered,sort_keys=True).encode()}
    with BACKEND.staged_julia_inputs(inputs,prefix="a4-independent-") as root:
        subprocess.run(runtime.command(
            FIXTURE.parents[1]/"jl"/"a4_neargroup_classification_test.jl",
            Path(root)/"a4-twisted.json", Path(root)/"a4-twisted-tampered.json"),
            cwd=FIXTURE.parents[2],check=True)


def cyclic_evaluation_controls():
    # Cyclicity is checked, not inferred from a family name or irreducibility.
    # These Jordan modules are reducible but have a cyclic first covector.
    for field in (S.QQ, S.QQ.algebraic_field(S.I)):
        def matrix(rows):
            return REP.DM.from_Matrix(S.Matrix(rows)).convert_to(field).to_sparse()
        scalar = 1 if field == S.QQ else S.I
        action = matrix([[1, scalar], [0, 1]])
        REP._assert_cyclic_covector([action])
        target = S.diag(action.to_Matrix(), action.to_Matrix())
        equation = S.kronecker_product(S.eye(4), action.to_Matrix()) - S.kronecker_product(target.T, S.eye(2))
        basis = REP.DM.from_Matrix(equation).convert_to(field).nullspace().to_list()
        maps = [REP._dm([[row[i+2*j] for j in range(4)] for i in range(2)], field) for row in basis]
        assert len(maps) == 4
        assert all(action*t == t*REP.DM.from_Matrix(target).convert_to(field).to_sparse() for t in maps)
        # Every full intertwiner remains distinguishable after row evaluation.
        assert REP.DM.vstack(*(t.extract([0], list(range(4))) for t in maps)).rank() == len(maps)
        # The same statement dualizes to first-column evaluation of injections.
        assert REP.DM.hstack(*(t.transpose().extract(list(range(4)), [0]) for t in maps)).rank() == len(maps)
        for noncyclic in (matrix([[1, 0], [0, 1]]), action.transpose()):
            try:
                REP._assert_cyclic_covector([noncyclic])
            except ValueError:
                pass
            else:
                raise AssertionError("noncyclic row was admitted")
        lost = matrix([[0, 0], [1, 0]])
        assert not lost.extract([0], [0, 1]).to_dok() and action*lost != lost*action

    complete, rank = REP._complete, REP.DM.rank
    rank_checks = []
    def checked_rank(matrix):
        value = rank(matrix)
        if matrix.shape[0] == matrix.shape[1]:
            assert (value == matrix.shape[0]) == (matrix.det() != matrix.domain.zero)
            rank_checks.append(matrix.shape[0])
        return value
    def full_matrix(*args, **kwargs):
        kwargs["cyclic_evaluation"] = False
        return complete(*args, **kwargs)
    for kind, parameter in (("dihedral", 3), ("dihedral", 4), ("dicyclic", 2),
                            ("dicyclic", 3), ("a4", None), ("affine", 3),
                            ("affine", 5), ("affine", 7)):
        observed = []
        full_observed = []
        with patch.object(REP.DM, "rank", checked_rank):
            reduced = REP.group_representation(kind, parameter, stage_observer=lambda *row: observed.append(row))
            with patch.object(REP, "_complete", full_matrix):
                expected = REP.group_representation(kind, parameter, stage_observer=lambda *row: full_observed.append(row))
        assert reduced == expected and observed == full_observed
    for group in ("C2","C3","S3","A4"):
        reduced = REP.quantum_double(group=group,with_construction_data=True)
        with patch.object(REP, "_complete", full_matrix):
            assert REP.quantum_double(group=group,with_construction_data=True) == reduced
    # Nontrivial associators do not make evaluation injective by themselves:
    # each projective module must still pass the exact cyclic-span premise.
    # Compare ALL coefficients, not a few channels or only the fusion ring.
    for group,power in (("C2",1),("C3",1),("C3",2),("S3",1),("A4",1),("A4",2)):
        observed,full_observed = [],[]
        reduced = REP.quantum_double(group=group,cyclic_cocycle=power,
                                     stage_observer=lambda *row:observed.append(row))
        with patch.object(REP, "_complete", full_matrix):
            expected = REP.quantum_double(group=group,cyclic_cocycle=power,
                                          stage_observer=lambda *row:full_observed.append(row))
        assert reduced == expected and observed == full_observed
    for field in (S.QQ, S.QQ.algebraic_field(S.I)):
        for rows in ([[0, 0], [0, 0]], [[1, 2], [2, 4]], [[0, 1], [-1, 0]]):
            checked_rank(REP._dm([[field(value) for value in row] for row in rows], field))
    assert rank_checks
    print("CYCLIC_EVALUATION_CONTROLS_PASS complete coefficients, cyclic/intertwining premises and",
          len(rank_checks), "exact rank/determinant comparisons", flush=True)


def matrix_centralizer_controls():
    """Complete rank-21 fusion and matrix-centralizer premise checks."""
    group,field,modules,dimensions = source = REP._double_modules("S4")
    assert len(group) == 24 and len(modules) == 21
    assert sorted(dimensions.values()) == [1,1,2,3,3,3,3,3,3]+[6]*9+[8]*3
    fusion = REP._double_fusion(*source,lambda *_: None)
    assert max(fusion.values()) == 2 and sum(n>0 for n in fusion.values()) == 1731
    for a,b,c,d in product(modules,repeat=4):
        assert sum(fusion[a,b,e]*fusion[e,c,d] for e in modules) == sum(fusion[b,c,e]*fusion[a,e,d] for e in modules)
    # Independently solve every grade-preserving commutant. In particular the
    # dimension-six double-transposition module needs the D8 matrix irrep;
    # scalar centralizer characters alone miss one simple and global dimension.
    conjugates={v:field.from_sympy(S.conjugate(field.to_sympy(v)))
                for module in modules.values() for m in module["actions"].values() for v in m.to_dok().values()}
    for name,module in modules.items():
        size = dimensions[name]
        metric = (REP._dm([[field(1+int(i==j)) for j in range(size)] for i in range(size)],field)
                  if name in ("0:C","0:D","0:E") else REP._eye(size,field))
        for action in module["actions"].values():
            adjoint=REP.DM.from_dok({(j,i):conjugates[v] for (i,j),v in action.to_dok().items()},action.shape,field)
            assert adjoint*metric*action == metric
        positions = [(i,j) for i,j in product(range(size),repeat=2)
                     if module["grades"][i] == module["grades"][j]]
        equations = []
        for action in module["actions"].values():
            values = action.to_list()
            for i,j in product(range(size),repeat=2):
                row = [(values[i][u] if v == j else field.zero)-
                       (values[v][j] if u == i else field.zero) for u,v in positions]
                if any(row): equations.append(row)
        assert not equations or len(positions)-REP._dm(equations,field).rank() == 1
        assert equations or len(positions) == 1
        REP._assert_cyclic_covector([m.transpose() for m in module["actions"].values()])
    assert dimensions["3:4"] == 6 and len(set(modules["3:4"]["grades"])) == 3
    representative = modules["3:4"]["grades"][0]
    for matrix in (REP.DM.zeros((2,2),field), REP.DM.zeros((2,1),field)):
        try:
            REP._induced_graded_module(group,field,representative,lambda _:matrix)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid centralizer representation admitted")
    bad = dict(modules)
    bad["3:4"] = bad["3:0"]
    try:
        REP._double_fusion(group,field,bad,{a:len(m["grades"]) for a,m in bad.items()},lambda *_:None)
    except AssertionError:
        pass
    else:
        raise AssertionError("duplicated centralizer simple admitted")
    try:
        REP._cyclic_double_twist(source,"S4",1,lambda *_:None)
    except ValueError:
        pass
    else:
        raise AssertionError("unqualified twisted S4 was admitted")
    print("MATRIX_CENTRALIZER_CONTROLS_PASS 21 exact graded commutants, complete fusion and adverse premises",flush=True)


def reynolds_controls():
    # Independent full elementary-matrix averaging: no cyclic evaluation or
    # reconstruction. Both gauges must select the same ordered seeds, including
    # noncyclic modules and complex nonunitary coordinates.
    def full_basis(target, source, inverses, dimension, *, projections, inner=None, seeds=None,
                   inverse_actions=None):
        field, rows, columns = target[0].domain, target[0].shape[0], source[0].shape[0]
        # Invert the actual matrices independently of either the group's
        # inverse index or the proposed projective inverse weights.
        inverse_target = [matrix.inv() for matrix in target]
        basis = []
        for i,j in (product(range(rows),range(columns)) if seeds is None else seeds):
            seed = REP.DM.from_dok({(i,j):field.one},(rows,columns),field)
            t = REP.DM.zeros((rows,columns),field)
            for g in range(len(inverses)):
                t += inverse_target[g]*seed*source[g]
            t = t*(field.one/field(len(inverses)))
            if not t.to_dok() or (basis and REP.DM.hstack(*map(REP.TENSOR.column,basis+[t])).rank() == len(basis)):
                continue
            if inner is not None:
                def product_inner(a,b):
                    return field.from_sympy(sum(x*S.conjugate(y) for x,y in zip(a.to_Matrix(),b.to_Matrix())))
                for previous in basis:
                    t -= previous*product_inner(t,previous)
                t = t*field.from_sympy(1/S.sqrt(field.to_sympy(product_inner(t,t))))
            else:
                t = t*(field.one/next(v for row in t.to_list() for v in row if v != field.zero))
            basis.append(t)
        assert len(basis) == dimension
        return basis
    group, _, modules, _ = REP._double_modules()
    inverses = [group.index(REP._inverse(g)) for g in group]
    for field in (S.QQ, S.QQ.algebraic_field(S.I)):
        change = S.Matrix([[1,1 if field == S.QQ else S.I],[0,1]])
        simple = [REP.DM.from_Matrix(change.inv()*modules["C"]["actions"][g].to_Matrix()*change)
                  .convert_to(field).to_sparse() for g in group]
        repeated = [REP.TENSOR.kronecker(REP._eye(3,field),m) for m in simple]
        for projections in (True, False):
            target,source = (simple,repeated) if projections else (repeated,simple)
            expected = full_basis(target,source,inverses,3,projections=projections)
            actual = REP.TENSOR.reynolds_basis(target,source,inverses,3,projections=projections)
            assert actual == expected and len(actual) == 3
            assert all(a*t == t*b for t in actual for a,b in zip(target,source))
            # Whole linear intertwining equations independently give dim Hom=3.
            rows,columns = actual[0].shape
            equations = REP.DM.vstack(*(REP.TENSOR.kronecker(REP._eye(columns,field),a) -
                REP.TENSOR.kronecker(b.transpose(),REP._eye(rows,field)) for a,b in zip(target,source)))
            assert rows*columns-equations.rank() == 3
            try:
                REP.TENSOR.reynolds_basis(target,source,inverses,4,projections=projections)
            except AssertionError:
                pass
            else:
                raise AssertionError("incomplete Hom basis admitted")
            trivial = [REP._eye(2,field)]*2  # neither first row nor first column is cyclic
            assert REP.TENSOR.reynolds_basis(trivial,trivial,[0,1],4,projections=projections) == \
                full_basis(trivial,trivial,[0,1],4,projections=projections)
            assert REP.TENSOR.reynolds_basis(trivial,trivial,[0,1],2,projections=projections,
                seeds=[(0,0),(1,1)]) == full_basis(trivial,trivial,[0,1],2,
                projections=projections,seeds=[(0,0),(1,1)])
    # Every complete public output agrees with full averaging, including the
    # normalized multiplicity-two gauge, coherent tensor action and grading.
    for constructor,kwargs in ((REP.alternating_four,{}), (REP.symmetric_four,{}),
            (REP.symmetric_four,{"construction":"three-fermion-equivariantization"}),
            (REP.quantum_double,{"with_construction_data":True}),
            (REP.quantum_double,{"group":"C3","cyclic_cocycle":1}),
            (REP.quantum_double,{"group":"S3","cyclic_cocycle":1}),
            (REP.quantum_double,{"group":"A4","cyclic_cocycle":1})):
        actual = constructor(**kwargs)
        with patch.object(REP.TENSOR,"reynolds_basis",full_basis):
            assert constructor(**kwargs) == actual
    original = REP.TENSOR.reynolds_basis
    for constructor in (REP.alternating_four,REP.quantum_double):
        damaged = []
        def corrupt(*args, **kwargs):
            basis = original(*args,**kwargs)
            t = basis[0]
            coordinate = (1,0) if kwargs["projections"] else (0,1)
            if not damaged and all(i < n for i,n in zip(coordinate,t.shape)):
                damaged.append(coordinate)
                basis[0] = t + REP.DM.from_dok({coordinate:t.domain.one},t.shape,t.domain)
            return basis
        with patch.object(REP.TENSOR,"reynolds_basis",corrupt):
            try:
                constructor()
            except AssertionError:
                assert damaged
            else:
                raise AssertionError("unchecked reconstructed matrix entry admitted")
    print("REYNOLDS_CONTROLS_PASS full matrices, cyclic/noncyclic, multiplicities, gauges and grading", flush=True)


def cyclic_double_controls():
    from autotqft.verification import scalar as SCALAR
    from autotqft.evidence import exact_json as CI
    # Order three distinguishes omega from omega^-1; an order-two-only
    # control cannot expose a reversed associator convention.
    for group,power in (("C2",1),("C3",1),("C3",2)):
        spec = REP.quantum_double(group=group,cyclic_cocycle=power)
        fusion = {(a,b,c):n for a,b,c,n in spec["N"]}
        atoms = {CI.canonical_json(value):value for table in ("F","R") for value in spec[table].values()}
        decoded = {key:ALGEBRAIC.decode(value) for key,value in atoms.items()}
        selected = dict(schema_version="BraidedFusionCategoryPresentationSpec@v1-draft",
            convention_version="autotqft-braided-conventions@v0-draft",
            basis_labels=spec["labels"],unit_label=spec["unit"],
            dual={a:next(b for b in spec["labels"] if fusion.get((a,b,spec["unit"])) == 1)
                  for a in spec["labels"]},
            fusion_coefficients=[dict(a=a,b=b,c=c,n=n) for a,b,c,n in spec["N"]],
            f_symbols={key:decoded[CI.canonical_json(value)] for key,value in spec["F"].items()},
            r_symbols={key:decoded[CI.canonical_json(value)] for key,value in spec["R"].items()})
        assert SCALAR.check_braided(selected)["outcome"] == "PROVED"
        missing = copy.deepcopy(selected)
        del missing["f_symbols"][next(iter(missing["f_symbols"]))]
        assert SCALAR.check_braided(missing)["outcome"] == "INPUT_INCOMPLETE"
        if group == "C3":
            wrong = copy.deepcopy(selected)
            wrong["f_symbols"] = {key:1/value for key,value in selected["f_symbols"].items()}
            assert SCALAR.check_braided(wrong)["outcome"] == "DISPROVED"
    for value in (-1,2,True,1.0,"1"):
        try:
            REP.quantum_double(cyclic_cocycle=value)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid cyclic cocycle admitted")
    for kwargs in ({"orthonormal":True},{"with_construction_data":True}):
        try:
            REP.quantum_double(cyclic_cocycle=1,**kwargs)
        except ValueError as exc:
            assert "ordinary representation-data contract" in str(exc)
        else:
            raise AssertionError("projective modules mislabelled as ordinary representations")
    print("CYCLIC_DOUBLE_CONTROLS_PASS complete scalar pentagon/hexagon, convention and refusals",flush=True)


def graded_double_controls():
    """A non-conjugacy-invariant S3 coboundary exercises true vector-grade phases."""
    from autotqft.verification import scalar as SCALAR
    from autotqft.evidence import exact_json as CI
    group,field,original,dimensions = REP._double_modules("S3")
    mul,inv = REP._compose,REP._inverse
    neutral = tuple(range(3))
    positions = {g:i for i,g in enumerate(group)}
    phase = field.from_sympy((-1+S.sqrt(-3))/2)
    def cochain(g,h):
        i,j = positions[g],positions[h]
        return field.one if neutral in (g,h) else phase**((i+2*j+i*j*j)%3)
    def omega(g,h,k):
        return cochain(h,k)*cochain(g,mul(h,k))/(cochain(mul(g,h),k)*cochain(g,h))
    def theta(g,x,y):
        xy=mul(x,y)
        return omega(g,x,y)*omega(x,y,mul(inv(xy),mul(g,xy)))/omega(x,mul(inv(x),mul(g,x)),y)
    def gamma(x,g,h):
        return omega(g,h,x)*omega(x,mul(inv(x),mul(g,x)),mul(inv(x),mul(h,x)))/omega(g,x,mul(inv(x),mul(h,x)))
    # scientific-ref: Mason_Ng_twisted_double@arxiv_math_0002246v1_eq4_12
    assert all(omega(g,h,k)*omega(g,mul(h,k),l)*omega(h,k,l) ==
               omega(mul(g,h),k,l)*omega(g,h,mul(k,l)) for g,h,k,l in product(group,repeat=4))
    modules = {}
    for a,module in original.items():
        grades=module["grades"]
        actions={x:REP.DM.from_dok({(i,j):v*cochain(x,mul(inv(x),mul(grades[i],x)))/cochain(grades[i],x)
            for (i,j),v in m.to_dok().items()},m.shape,field) for x,m in module["actions"].items()}
        assert all(actions[x]*actions[y] == REP.DM.diag([theta(g,x,y) for g in grades],field)*actions[mul(x,y)]
                   for x,y in product(group,repeat=2))
        modules[a] = {"grades":grades,"actions":actions}
    assert any(len({theta(g,x,inv(x)) for g in module["grades"]}) > 1
               for module in modules.values() for x in group)
    twist=dict(name="S3-coboundary-control", theta=theta, gamma=gamma,
               associator=lambda g,h,k: field.one/omega(g,h,k))
    source=(group,field,modules,dimensions)
    spec=REP._complete_double(source,"S3",lambda *_:None,twist=twist)
    complete = REP._complete
    def full_matrix(*args,**kwargs):
        kwargs["cyclic_evaluation"] = False
        return complete(*args,**kwargs)
    with patch.object(REP,"_complete",full_matrix):
        assert REP._complete_double(source,"S3",lambda *_:None,twist=twist) == spec
    fusion={(a,b,c):n for a,b,c,n in spec["N"]}
    assert fusion == {(a,b,c):n for a,b,c,n in REP.quantum_double()["N"]}
    selected=SCALAR.selected_presentation(CI.canonical_bytes(spec))
    assert selected is not None
    assert SCALAR.check_braided(selected)["outcome"] == "PROVED"
    for operation in ("theta","gamma","associator"):
        bad=dict(twist, **{operation:lambda *_:field.one})
        try:
            wrong=REP._complete_double((group,field,modules,dimensions),"S3",lambda *_:None,twist=bad)
        except AssertionError:
            pass
        else:
            supplied=SCALAR.selected_presentation(CI.canonical_bytes(wrong))
            assert supplied is not None and SCALAR.check_braided(supplied)["outcome"] == "DISPROVED", operation
    print("GRADED_DOUBLE_PASS full_projective_action=true mixed_grade_recoupling=true complete_NFR=true",flush=True)


def group_controls():
    # Independent full linear systems qualify the monomial-orbit reduction.
    # vec(G*T-T*H)=(I tensor G-H^T tensor I)vec(T); no orbit/phase solver
    # or supplied fusion multiplicity is used by this small exact oracle.
    for kind,n in (("dihedral",3),("dihedral",4),("dicyclic",3),("a4",None),("affine",5)):
        if kind == "a4":
            labels,dims,images,field = REP._a4_generator_modules(n)
            weights,rotation = None,None
        else:
            labels,dims,images,field,weights,rotation = REP._charge_modules(kind,n)
        for column_major in (False,True):
            maps,fusion = REP._generator_intertwiners(labels,dims,images,field,lambda *_:None,
                weights,rotation,column_major=column_major)
            for a,b,c in product(labels,repeat=3):
                m,dc = dims[a]*dims[b],dims[c]
                coordinates = (product(range(dc),range(m)) if column_major else
                    ((j,i) for i,j in product(range(m),range(dc))))
                charge = None if weights is None else [(x+y)%rotation for x in weights[a] for y in weights[b]]
                allowed = [i+j*m for j,i in coordinates if charge is None or charge[i]==weights[c][j]]
                expected = []
                if allowed:
                    equations = []
                    for ga,gb,gc in zip(images[a],images[b],images[c]):
                        tensor = S.kronecker_product(ga.to_Matrix(),gb.to_Matrix())
                        equation = S.kronecker_product(S.eye(dc),tensor)-S.kronecker_product(gc.to_Matrix().T,S.eye(m))
                        equations.append(REP.DM.from_Matrix(equation).convert_to(field))
                    whole = REP.DM.vstack(*equations)
                    reduced = whole.extract(list(range(whole.shape[0])),allowed)
                    for vector in reduced.nullspace(divide_last=True).to_list():
                        expected.append(REP.DM.from_dok({(v%m,v//m):x for v,x in zip(allowed,vector) if x},(m,dc),field))
                assert fusion[a,b,c] == len(expected)
                assert maps.get((a,b,c),[]) == expected
    # Independent dense tensor products/row flattening qualify structural-zero
    # omission over both rational and algebraic fields, with rectangular and
    # all-zero factors. Matrix layout is not a change of vector or fusion basis.
    for domain in (S.QQ, S.QQ.algebraic_field(S.I)):
        scalar = domain.one if domain == S.QQ else domain.from_sympy(S.I)
        rows = [[domain.zero, scalar, domain.one], [domain.one, domain.zero, -scalar]]
        left = REP._dm(rows,domain)
        for factor in ([[domain.zero],[scalar]], [[domain.zero],[domain.zero]]):
            right = REP._dm(factor,domain)
            expected = S.kronecker_product(left.to_Matrix(),right.to_Matrix())
            assert REP.TENSOR.kronecker(left,right).to_Matrix() == expected
            assert REP.TENSOR.column(REP.TENSOR.kronecker(left,right)).to_Matrix() == S.Matrix(list(expected))
        assert REP._eye(3,domain).to_Matrix() == S.eye(3)
    # Full Hom bases in both retained variable orders. In a one-dimensional
    # nullspace the last nonzero free coordinate fixes the old exact gauge.
    for n in range(3,13):
        labels,dims,images,field,weights,rotation = REP._charge_modules("dihedral",n)
        for column_major in (False,True):
            maps,fusion = REP._generator_intertwiners(labels,dims,images,field,lambda *_:None,
                                                     weights,rotation,column_major=column_major)
            assert all(value in (0,1) for value in fusion.values())
            for basis in maps.values():
                entries = (basis[0].transpose() if column_major else basis[0]).to_list()
                assert [v for row in entries for v in row if v][-1] == field.one
    # Independent full matrix actions check the charge/Fourier reduction.
    for n in range(2,7):
        labels,dimensions,images,base,weights,order = REP._charge_modules("dicyclic",n)
        field_order = int(S.ilcm(order,4))
        primitive = S.exp(2*S.pi*S.I/field_order)
        field = S.QQ.algebraic_field(primitive)
        root = field.from_sympy(primitive)**(field_order//order)
        elements = list(product(range(order),range(2)))
        def multiply(g,h):
            return ((g[0]+(-1)**g[1]*h[0]+n*g[1]*h[1])%order,g[1]^h[1])
        inverse = {g:next(h for h in elements if multiply(g,h)==(0,0)) for g in elements}
        characters = {}
        for a in labels:
            s = [[field.from_sympy(base.to_sympy(v)) for v in row] for row in images[a][0].to_list()]
            group = {(k,e):REP._dm([[root**(k*weights[a][i])*(s[i][j] if e else field(int(i==j)))
                     for j in range(dimensions[a])] for i in range(dimensions[a])],field)
                     for k,e in elements}
            assert all(group[g]*group[h]==group[multiply(g,h)] for g,h in product(elements,repeat=2))
            characters[a] = {g:sum((m.to_list()[i][i] for i in range(dimensions[a])),field.zero)
                             for g,m in group.items()}
        assert all(sum((characters[a][g]*characters[b][inverse[g]] for g in elements),field.zero)
                   == field(4*n*int(a==b)) for a,b in product(labels,repeat=2))
    field = S.QQ.algebraic_field(S.I)
    matrix = lambda rows: REP._dm([[field.from_sympy(S.sympify(v)) for v in row] for row in rows],field)
    right,change = matrix([[0,1],[1,0],[1,2]]),matrix([[1,S.I],[0,-2]])
    left = right*change
    assert REP.TENSOR.basis_change(right,left)==change
    off_span = left.to_list()
    off_span[-1][1] += field.one
    for r,l in ((right.extract([0,1,2],[0,0]),left),
                (right,REP._dm(off_span,field)),(right,left.extract([0,1],[0,1]))):
        try:
            REP.TENSOR.basis_change(r,l)
        except (AssertionError,IndexError):
            pass
        else:
            raise AssertionError("rank, span or shape failure was accepted")
    for kind,p in (("a4",2),("affine",2),("affine",4),("affine",True),
                   ("dihedral",2),("dihedral",True),("dicyclic",1),("dicyclic",False),("unknown",None)):
        try:
            REP.group_representation(kind,p)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid representation source was accepted")
    spec = REP.group_representation("dicyclic",2)
    def broken(*_args):
        raise RuntimeError("intentional observation failure")
    assert REP.group_representation("dicyclic",2,stage_observer=broken)==spec
    for kind,n in (("a4",None),("affine",5),("dicyclic",2)):
        try:
            REP.group_representation(kind,n,with_construction_data=True)
        except ValueError as exc:
            assert "construction data" in str(exc)
        else:
            raise AssertionError("unimplemented construction metadata was promised")


def quotient_gauging_controls():
    """All split sections, complete relative fusion and adverse module premises."""
    H,K,parent,dimensions = parent_source = REP._double_modules("A4")
    E,L,output,output_dimensions = output_source = REP._double_modules("S4")
    sections = [list(g) for g in E if sum(i != x for i,x in enumerate(g)) == 2]
    assert len(sections) == 6
    for section in sections:
        lineage = REP._a4_quotient_lineage(parent_source,output_source,section,lambda *_:None)
        labels = tuple(lineage["relative_simple_dimensions"])
        fusion = {(a,b,c):n for a,b,c,n in lineage["relative_N"]}
        assert len(labels) == 18 and len(fusion) == 965 and max(fusion.values()) == 2
        assert all(sum(fusion.get((a,b,e),0)*fusion.get((e,c,d),0) for e in labels) ==
                   sum(fusion.get((b,c,e),0)*fusion.get((a,e,d),0) for e in labels)
                   for a,b,c,d in product(labels,repeat=4))
        assert {a for a in labels if lineage["relative_degrees"][a] == 0} == set(parent)
        assert len(lineage["equivariant_restriction"]) == 21
    for section in (None, [], [0,1,2,3], [1,2,3,0], [1,0,3,2], [True,0,2,3]):
        try:
            REP.a4_quotient_action(section)
        except ValueError:
            pass
        else:
            raise AssertionError("unsupported quotient section accepted")
    section = sections[0]
    # Keep exact dimensions, but damage an actual nonidentity H action or the
    # quotient action on an output. Neither may survive as lineage evidence.
    for which,source in ((0,parent_source),(1,output_source)):
        group,field,modules,dims = source
        broken = copy.deepcopy(modules)
        a = next(iter(modules))
        g = group[1] if which == 0 else tuple(section)
        broken[a]["actions"][g] = broken[a]["actions"][g]*field(2)
        sources = [parent_source,output_source]
        sources[which] = (group,field,broken,dims)
        try:
            REP._a4_quotient_lineage(*sources,section,lambda *_:None)
        except AssertionError:
            pass
        else:
            raise AssertionError("damaged module action accepted")
    with patch.object(REP,"a4_quotient_action",return_value={h:h for h in H}):
        try:
            REP._a4_quotient_lineage(parent_source,output_source,section,lambda *_:None)
        except AssertionError:
            pass
        else:
            raise AssertionError("wrong quotient action accepted")
    quotient_parent_encoding_controls()
    print("QUOTIENT_GAUGING_PASS all six sections, full relative fusion, adverse actions",flush=True)


def quotient_parent_encoding_controls():
    """Bind the actual full D(A4) parent, without constructing a second D(S4)."""
    parent_spec = REP.quantum_double(group="A4")
    saved = copy.deepcopy(parent_spec)
    section = [0, 1, 3, 2]
    class ReachedLineage(Exception):
        pass
    rows = parent_spec["N"]
    present = {tuple(row[:3]) for row in rows}
    zeros = [[*key, 0] for key in product(parent_spec["labels"], repeat=3) if key not in present]
    # Freeze the actually constructed reference, not a synthetic acceptance.
    # The test targets the N/F/R binding; full module/quotient checks are above.
    with patch.object(REP, "_complete_double", return_value=parent_spec), \
            patch.object(REP,"_a4_quotient_lineage",side_effect=ReachedLineage):
        for extra in ([], zeros[:1], zeros):
            changed = dict(parent_spec, ring="descriptive rename", cat="another note",
                           N=list(reversed(rows + extra)))
            original = copy.deepcopy(changed)
            try:
                REP.a4_quotient_gauging(changed, section)
            except ReachedLineage:
                pass
            else:
                raise AssertionError("gauging did not bind the same complete parent")
            assert changed == original
        zero = zeros[0]
        variants = [(dict(parent_spec, N=rows + extra), ValueError) for extra in (
            [zero, zero], [zero, [*zero[:3], 1]], [["unknown", *zero[1:]]],
            [[*zero[:3], False]], [[*zero[:3], 0.0]], [[*zero[:3], -1]])]
        for field in ("F", "R", "N"):
            bad = copy.deepcopy(parent_spec)
            if field == "N":
                bad[field][0][3] = 0
            else:
                bad[field][next(iter(bad[field]))] = {"rat":[17,1]}
            variants.append((bad, ConstructionUnsupported))
        for bad, rejection in variants:
            try:
                REP.a4_quotient_gauging(bad,section)
            except rejection:
                pass
            else:
                raise AssertionError("a different or malformed parent reached the quotient operation")
    assert parent_spec == saved
    print("QUOTIENT_PARENT_N_ENCODING_PASS full rank14/m2 N/F/R binding, zero rows and adverse controls", flush=True)


def twisted_quotient_controls():
    """Nonzero cocycle, all six actual sections and original-parent coordinates."""
    observe = lambda *_:None
    parent,_ = REP._cyclic_double_twist(REP._double_modules("A4"),"A4",1,observe)
    output,twist = REP._s4_quotient_twist(REP._double_modules("S4"),observe)
    G,q,w,lam,theta,gamma = coordinates = twist["coordinates"]
    # Deliberately break a nonunit cochain phase. This changes the crossed
    # identities, not an input hash or a source/version token.
    damaged = (G,q,w,lambda g,x:(lam(g,x)+int(g == G[1] and x == G[1])) % 9,theta,gamma)
    for s in G:
        if s != G[0] and REP._compose(s,s) == G[0]:
            REP._check_quotient_crossing(coordinates,s)
            try:
                REP._check_quotient_crossing(damaged,s)
            except AssertionError:
                pass
            else:
                raise AssertionError("a wrong crossed-braiding phase was accepted")
    sections = [list(s) for s in output[0] if sum(i!=x for i,x in enumerate(s)) == 2]
    for section in sections:
        lineage = REP._a4_quotient_lineage(parent,output,section,observe,twist=twist)
        transport = lineage["neutral_to_parent"]
        assert len(transport) == 14 and {row["parent_label"] for row in transport.values()} == set(parent[2])
        assert {a:row["parent_label"] for a,row in transport.items() if a != row["parent_label"]} == {
            "2:0":"2:2","2:1":"2:0","2:2":"2:1"}
        labels = tuple(lineage["relative_simple_dimensions"])
        fusion = {(a,b,c):n for a,b,c,n in lineage["relative_N"]}
        assert len(labels) == 18 and len(lineage["equivariant_restriction"]) == 21
        assert max(fusion.values()) == 2
        assert all(sum(fusion.get((a,b,x),0)*fusion.get((x,c,d),0) for x in labels) ==
                   sum(fusion.get((b,c,x),0)*fusion.get((a,x,d),0) for x in labels)
                   for a,b,c,d in product(labels,repeat=4))
    for which,source in enumerate((parent,output)):
        group,field,modules,dimensions = source
        broken = copy.deepcopy(modules)
        a = next(iter(modules))
        x = group[1] if which == 0 else tuple(sections[0])
        broken[a]["actions"][x] = broken[a]["actions"][x]*field(2)
        sources = [parent,output]
        sources[which] = (group,field,broken,dimensions)
        try:
            REP._a4_quotient_lineage(*sources,sections[0],observe,twist=twist)
        except AssertionError:
            pass
        else:
            raise AssertionError("damaged projective action accepted")
    for power in (True,False,-1,2,"1"):
        try:
            REP.a4_quotient_gauging({},sections[0],cyclic_cocycle=power)
        except ValueError:
            pass
        else:
            raise AssertionError("unsupported quotient power accepted")
    print("TWISTED_QUOTIENT_PASS complete phase/word/module controls and original-parent transport",flush=True)


def main(*, julia=False):
    twisted_quotient_controls()
    quotient_gauging_controls()
    matrix_centralizer_controls()
    _check_cocycle()
    reynolds_controls()
    cyclic_double_controls()
    graded_double_controls()
    cyclic_evaluation_controls()
    group_controls()
    raw = FIXTURE.read_bytes()
    exact = db_schema.loads_spec_document(raw)
    events = []
    generated = db_schema.validate_spec_v3(REP.alternating_four(
        stage_observer=lambda *event: events.append(event)))
    assert generated == exact
    twisted = _check_exact_parent(generated)
    if julia:
        _run_twisted_julia(twisted)
    assert events[0] == ("INTERTWINERS",0,16)
    assert events[-1] == ("BRAIDING_PAIRS",9,9)
    def broken_observer(*_event):
        raise RuntimeError("observation is not mathematical input")
    assert REP.alternating_four(stage_observer=broken_observer) == generated
    multiplicities = {(a,b,c):n for a,b,c,n in generated["N"]}
    assert multiplicities["3","3","3"] == 2
    assert len(generated["F"]) == 123 and len(generated["R"]) == 15
    assert {key:value for key,value in generated["R"].items()
            if key.startswith("3|3|3|")} == {
        "3|3|3|1|1":{"rat":[0,1]}, "3|3|3|1|2":{"rat":[1,1]},
        "3|3|3|2|1":{"rat":[1,1]}, "3|3|3|2|2":{"rat":[0,1]}}
    admitted = []
    for bits in product(range(2),repeat=4):
        try:
            result = REP.alternating_four(bicharacter=bits)
        except ValueError as exc:
            assert "not Z3 invariant" in str(exc)
            continue
        db_schema.validate_spec_v3(result)
        assert result["N"] == generated["N"] and result["F"] == generated["F"]
        assert len(result["R"]) == 15
        admitted.append(bits)
    assert admitted == [(0,0,0,0),(0,1,1,0),(1,0,1,1),(1,1,0,1)]
    for kwargs in ({"twisted":1},{"twisted":True,"bicharacter":(0,0,0,0)},
                   {"bicharacter":[False,0,0,0]},{"bicharacter":[0]*3},{"bicharacter":[2]*4}):
        try:
            REP.alternating_four(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError("malformed or unsupported construction was accepted")
    # A second finite-group representation consumer exercises the same Reynolds
    # and basis-change mathematics in a rational nonorthonormal scalar gauge.
    s4, data = REP.symmetric_four(with_construction_data=True)
    db_schema.validate_spec_v3(s4)
    assert [len(s4[key]) for key in ("N","F","R")] == [43,566,34]
    assert all("rat" in value for part in ("F","R") for value in s4[part].values())
    assert data["construction"] == "ordinary_group_representations"
    assert "fusion_basis" not in data
    group = data["group"]
    elements = [tuple(p) for p in group["elements"]]
    assert len(elements) == len(set(elements)) == group["order"] == 24
    assert set(elements) == set(permutations(range(4)))
    assert elements[group["identity_index"]] == tuple(range(4))
    table = group["multiplication_table"]
    assert table == [[elements.index(tuple(left[right[i]] for i in range(4)))
                      for right in elements] for left in elements]
    actions, characters = {}, {}
    for module in data["simple_modules"]:
        label, dimension = module["label"], module["vector_space_dimension"]
        assert "basis_grading_indices" not in module
        matrices = [S.Matrix([[S.Rational(*x["rat"]) for x in row] for row in matrix])
                    for matrix in module["group_action_matrices"]]
        assert len(matrices) == 24 and all(m.shape == (dimension,dimension) for m in matrices)
        assert matrices[group["identity_index"]] == S.eye(dimension)
        assert all(matrices[i]*matrices[j] == matrices[table[i][j]] for i,j in product(range(24),repeat=2))
        actions[label], characters[label] = matrices, [m.trace() for m in matrices]
    assert list(actions) == s4["labels"]
    assert sum(actions[a][0].rows**2 for a in actions) == 24
    assert all(sum(x*y for x,y in zip(characters[a],characters[b])) == 24*int(a == b)
               for a,b in product(actions,repeat=2))
    fusion = {(a,b,c): n for a,b,c,n in s4["N"]}
    assert all(sum(x*y*z for x,y,z in zip(characters[a],characters[b],characters[c])) ==
               24*fusion.get((a,b,c),0) for a,b,c in product(actions,repeat=3))
    coherent, coherent_data = REP.symmetric_four(
        construction="three-fermion-equivariantization", with_construction_data=True)
    assert coherent_data is None
    assert coherent["N"] == s4["N"] and coherent["F"] != s4["F"]
    for mode,document in (("representation",s4),("three-fermion-equivariantization",coherent)):
        assert REP.symmetric_four(construction=mode,stage_observer=broken_observer) == document
        assert [len(document[k]) for k in ("N","F","R")] == [43,566,34]
        central = [a for a in document["labels"] if all(
            ALGEBRAIC.decode(value)*ALGEBRAIC.decode(document["R"]["|".join((b,a,c))]) == 1
            for key,value in document["R"].items() for x,b,c in [key.split("|")] if x == a)]
        assert central == (document["labels"] if mode == "representation" else ["A","B","C"])
        try:
            INDEPENDENT.project(document)
        except INDEPENDENT.IndependentProductModularProjectionInapplicable as exc:
            assert str(exc) == "valid braided category has nontrivial Müger centre"
        else:
            raise AssertionError("nontrivial transparent sector was lost")
        for part in ("F","R"):
            changed = copy.deepcopy(document)
            changed[part][sorted(changed[part])[0]] = {"rat":[7,1]}
            try:
                INDEPENDENT.project(changed)
            except INDEPENDENT.IndependentProductModularProjectionRejected:
                pass
            else:
                raise AssertionError("changed complete S4 coordinates were accepted")
    for invalid in (None,True,"three-fermion-braiding-on-unchanged-F"):
        try:
            REP.symmetric_four(construction=invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("unsupported S4 construction was accepted")
    assert FIXTURE.read_bytes() == raw
    print("mult_control_test: complete A4/S4 representations, exact nontrivial V4 cocycle and twisted parent, four A4 braidings, independent S4 equations and negative/observer controls pass")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--julia",action="store_true",
                        help="also run the independent A4 classification checks")
    main(julia=parser.parse_args().julia)
