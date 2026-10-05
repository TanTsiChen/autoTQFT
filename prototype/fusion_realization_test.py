"""Regression tests for constructive fusion-category realization evidence."""
import copy
import hashlib
import json
import os
from unittest.mock import patch

import fusion_realization as FR


def _basis_change_controls():
    """Structural pivots propose all coefficients; every row still has to match."""
    import sympy as S
    from sympy.polys.matrices import DomainMatrix as DM
    for field in (S.QQ, S.QQ.algebraic_field(S.sqrt(-3))):
        def matrix(rows):
            return DM.from_Matrix(S.Matrix(rows)).convert_to(field).to_sparse()
        scalar = 2 if field == S.QQ else S.sqrt(-3)
        expected = matrix([[scalar,-1],[3,0]])
        for rows, structural in (([[scalar,0],[0,3],[scalar,6],[0,0]], True),
                                 ([[1,1],[1,2],[2,3],[0,0]], False)):
            right = matrix(rows)
            left = right*expected
            original = DM.rref
            calls = []
            def observed(value, *args, **kwargs):
                calls.append(value.shape)
                return original(value, *args, **kwargs)
            with patch.object(DM, "rref", observed):
                assert FR.REP.TENSOR.basis_change(right, left) == expected
            assert bool(calls) is not structural
            # The changed row is not used to determine any coefficient.
            # A check of pivot rows alone would accept this false equation.
            bad = left + matrix([[0,0],[0,0],[0,0],[1,0]])
            try:
                FR.REP.TENSOR.basis_change(right, bad)
            except AssertionError:
                pass
            else:
                raise AssertionError("basis change omitted a non-pivot equation")
        singular = matrix([[1,1],[2,2]])
        try:
            FR.REP.TENSOR.basis_change(singular, matrix([[1,0],[0,1]]))
        except AssertionError:
            pass
        else:
            raise AssertionError("dependent intertwiners were accepted as a basis")
    print("COMPLETE_BASIS_CHANGE_PASS structural and overlapping supports; every row checked", flush=True)


def _recorded_representation_controls():
    """Decode every supplied module and test its whole finite group action.

    These controls qualify the producing recipe, not a new runtime certificate
    or a claim that the exported vector bases are orthonormal fusion bases.
    """
    from itertools import product
    import sympy as S
    from sympy.polys.matrices import DomainMatrix as DM
    from autotqft.backends import exact_algebraic as EXACT
    from autotqft.evidence import exact_json as CI
    for n in range(3, 14):
        with patch.object(FR.REP, "_charge_modules", wraps=FR.REP._charge_modules) as modules:
            _, data = FR.REP.group_representation("dihedral", n, with_construction_data=True)
        assert modules.call_count == 1
        assert CI.loads_exact_json(CI.canonical_json(data)) == data
        assert data["group"]["order"] == 2*n and data["group"]["rotation_order"] == n
        elements = list(product(range(n), range(2)))
        multiply = lambda x,y: ((x[0]+(-1)**x[1]*y[0]) % n, (x[1]+y[1]) % 2)
        assert len(set(elements)) == 2*n
        assert all(multiply(multiply(x,y),z) == multiply(x,multiply(y,z))
                   for x,y,z in product(elements, repeat=3))
        field = S.QQ.algebraic_field(S.expand_complex(S.exp(2*S.pi*S.I/n)))
        zeta = field.from_sympy(S.expand_complex(S.exp(2*S.pi*S.I/n)))
        characters, inverses = {}, {x: next(y for y in elements if multiply(x,y) == (0,0))
                                   for x in elements}
        for module in data["simple_modules"]:
            d, recipe = module["vector_space_dimension"], module["rotation_recipe"]
            assert recipe["order"] == n and recipe["primitive_root"] == "exp(2*pi*i/n)"
            charges = recipe["diagonal_exponents"]
            assert len(charges) == d and all(type(k) is int and 0 <= k < n for k in charges)
            reflection = DM([[field.from_sympy(EXACT.decode(v)) for v in row]
                             for row in module["reflection_matrix"]], (d,d), field)
            identity = DM.eye(d,field).to_dense()
            rotation = DM([[zeta**charges[i] if i == j else field.zero for j in range(d)]
                           for i in range(d)], (d,d), field)
            assert rotation**n == identity and reflection**2 == identity
            assert reflection*rotation*reflection == rotation.inv()
            actions = {(k,e): rotation**k * (reflection if e else identity) for k,e in elements}
            assert all(actions[x]*actions[y] == actions[multiply(x,y)]
                       for x,y in product(elements,repeat=2))
            characters[module["label"]] = {x: sum((matrix.to_list()[i][i] for i in range(d)),field.zero)
                                             for x,matrix in actions.items()}
        assert sum(m["vector_space_dimension"]**2 for m in data["simple_modules"]) == 2*n
        # Full character inner products in a cyclotomic field, independently
        # of the producer's charge-count and intertwiner algorithms.
        labels = list(characters)
        assert all(sum((characters[a][x]*characters[b][inverses[x]] for x in elements),field.zero)
                   == field(2*n*int(a == b)) for a,b in product(labels,repeat=2))
        dense = FR.REP.dihedral_fusion(n)
        for a,b,c in product(labels,repeat=3):
            value = sum((characters[a][x]*characters[b][x]*characters[c][inverses[x]]
                         for x in elements),field.zero)/field(2*n)
            assert value == field(dense[a,b,c])
        print("RECORDED_MODULES_PASS", "dihedral", n, len(elements), len(labels), flush=True)
    with patch.object(FR.REP, "_double_modules", wraps=FR.REP._double_modules) as modules:
        _, data = FR.REP.quantum_double(with_construction_data=True)
    assert modules.call_count == 1
    assert CI.loads_exact_json(CI.canonical_json(data)) == data
    group = data["group"]
    elements, table, identity = group["elements"], group["multiplication_table"], group["identity_index"]
    assert len(elements) == group["order"] == 6 and elements[identity] == [0,1,2]
    assert len({tuple(x) for x in elements}) == 6
    for i,j in product(range(6),repeat=2):
        assert elements[table[i][j]] == [elements[i][elements[j][k]] for k in range(3)]
    inverse = {i: next(j for j in range(6) if table[i][j] == identity) for i in range(6)}
    field = S.QQ.algebraic_field(S.sqrt(3)*S.I)
    dimensions, decoded = {}, {}
    for module in data["simple_modules"]:
        d = module["vector_space_dimension"]
        dimensions[module["label"]] = d
        grades = module["basis_grading_indices"]
        assert len(grades) == d and all(type(g) is int and 0 <= g < 6 for g in grades)
        matrices = [DM([[field.from_sympy(EXACT.decode(v)) for v in row] for row in matrix],
                       (d,d),field) for matrix in module["group_action_matrices"]]
        decoded[module["label"]] = grades, matrices
        assert len(matrices) == 6 and matrices[identity] == DM.eye(d,field).to_dense()
        for i,j in product(range(6),repeat=2):
            assert matrices[i]*matrices[j] == matrices[table[i][j]]
        for g,matrix in enumerate(matrices):
            for i,row in enumerate(matrix.to_list()):
                for j,value in enumerate(row):
                    assert value == field.zero or grades[i] == table[table[g][grades[j]]][inverse[g]]
    assert dimensions == dict(A=1,B=1,C=2,D=3,E=3,F=2,G=2,H=2)
    assert sum(d*d for d in dimensions.values()) == 36 != group["order"]
    # Independent of both character products and Reynolds projection: solve
    # every grading-compatible intertwiner equation T*rho = sigma*T directly.
    # Two checked generators suffice because their closure is the whole group.
    generators = [elements.index(p) for p in ([1,0,2], [1,2,0])]
    generated = {identity}
    while True:
        enlarged = generated | {table[g][x] for g in generators for x in generated}
        if enlarged == generated:
            break
        generated = enlarged
    assert generated == set(range(6))
    def hom_dimension(source, target):
        source_grades, source_actions = source
        target_grades, target_actions = target
        positions = [(i,j) for i,g in enumerate(target_grades)
                     for j,h in enumerate(source_grades) if g == h]
        if not positions:
            return 0
        rows = []
        for g in generators:
            left, right = target_actions[g].to_list(), source_actions[g].to_list()
            for i,j in product(range(len(target_grades)), range(len(source_grades))):
                row = [(right[v][j] if i == u else field.zero) -
                       (left[i][u] if v == j else field.zero) for u,v in positions]
                if any(row):
                    rows.append(row)
        return len(positions) - (DM(rows, (len(rows),len(positions)), field).rank() if rows else 0)
    fusion = FR.REP.quantum_double_fusion()
    def check_module_fusion(modules):
        for a,b in product(modules, repeat=2):
            assert hom_dimension(modules[a], modules[b]) == int(a == b), (a,b)
        for a,b in product(modules, repeat=2):
            ga, ma = modules[a]
            gb, mb = modules[b]
            grades = [table[g][h] for g in ga for h in gb]
            actions = {}
            for g in generators:
                x,y = ma[g].to_list(), mb[g].to_list()
                rows = [[x[i][j]*y[k][l] for j in range(len(ga)) for l in range(len(gb))]
                        for i in range(len(ga)) for k in range(len(gb))]
                actions[g] = DM(rows, (len(grades),len(grades)), field)
            for c in modules:
                assert hom_dimension((grades,actions), modules[c]) == fusion[a,b,c], (a,b,c)
    check_module_fusion(decoded)
    # Replacing H by G still satisfies group laws, covariance and all dimension
    # sums; it is not the declared list of eight inequivalent simple modules.
    duplicate = {**decoded, "H": decoded["G"]}
    try:
        check_module_fusion(duplicate)
    except AssertionError:
        pass
    else:
        raise AssertionError("a repeated simple module was accepted")
    print("RECORDED_S3_HOM_PASS", "64 simple pairs; 512 fusion coefficients; duplicate rejected", flush=True)
    # C uses the nonorthonormal basis (1,0,-1),(0,1,-1). Its exact Gram
    # matrix is not identity and differs from the separately recorded vertex metric.
    c = next(m for m in data["simple_modules"] if m["label"] == "C")
    gram = S.Matrix([[2,1],[1,2]])
    matrices = [S.Matrix([[EXACT.decode(v) for v in row] for row in m])
                for m in c["group_action_matrices"]]
    assert all(m.T*gram*m == gram for m in matrices)
    assert any(m.T*m != S.eye(2) for m in matrices)
    original = CI.canonical_bytes(data)
    c["group_action_matrices"][0][0][0]["rat"][0] = 123
    assert CI.canonical_bytes(FR.REP.quantum_double(with_construction_data=True)[1]) == original
    print("RECORDED_MODULES_PASS", "s3-double", 6, 8, flush=True)


def _multiplicities(fusion, left, right):
    return {
        simple: fusion[(left, right, simple)]
        for simple in FR._SIMPLES
        if fusion[(left, right, simple)]
    }


def _check_fusion_basis(spec, data, field=None):
    """Check complete splitting, actual F/R reconstruction and weighted metrics.

    These qualify supplied construction data, not a new runtime certificate.
    Group/simple-module controls and direct category verification remain separate.
    """
    from itertools import product
    import sympy as S
    from sympy.polys.matrices import DomainMatrix as DM
    from autotqft.backends import exact_algebraic as EXACT
    from autotqft.evidence import exact_json as CI
    field = S.QQ.algebraic_field(S.sqrt(3)*S.I) if field is None else field
    decoded = {}
    def value(raw):
        key = CI.canonical_json(raw)
        if key not in decoded:
            decoded[key] = field.from_sympy(EXACT.decode(raw))
        return decoded[key]
    def matrix(raw):
        return DM([[value(v) for v in row] for row in raw], (len(raw),len(raw[0])),field)
    def tensor(left, right):
        rows = [[a*b for a in u for b in v] for u in left.to_list() for v in right.to_list()]
        return DM(rows, (left.shape[0]*right.shape[0],left.shape[1]*right.shape[1]),field)
    conjugates = {field.zero:field.zero,field.one:field.one}
    def dagger(m):
        for v in m.to_dok().values():
            if v not in conjugates:
                conjugates[v] = field.from_sympy(S.conjugate(field.to_sympy(v)))
        return DM.from_dok({(j,i):conjugates[v] for (i,j),v in m.to_dok().items()},
                           (m.shape[1],m.shape[0]),field).to_dense()
    basis = data["fusion_basis"]
    labels, unit = spec["labels"], spec["unit"]
    channels = {tuple(row["labels"]):row for row in basis["channels"]}
    n = {(a,b,c):v for a,b,c,v in spec["N"]}
    assert len(channels) == len(basis["channels"]) and set(channels) == set(n)
    assert set(basis["object_gram_matrices"]) == set(labels)
    h = {a:matrix(raw) for a,raw in basis["object_gram_matrices"].items()}
    modules = {row["label"]:row for row in data["simple_modules"]}
    assert len(modules) == len(data["simple_modules"]) and set(modules) == set(labels)
    dims = {a:modules[a]["vector_space_dimension"] for a in labels}
    identities = {a:DM.eye(dims[a],field).to_dense() for a in labels}
    matrix_basis = basis["indexing"] == "multiplicity@v2"
    injections = {key:list(map(matrix,row["injections"])) if matrix_basis else [matrix(row["injection"])]
                  for key,row in channels.items()}
    ordinary = data["construction"] == "ordinary_group_representations"
    if ordinary:
        assert data["group"]["kind"] == "dihedral"
        order = data["group"]["rotation_order"]
        charges = {a:modules[a]["rotation_recipe"]["diagonal_exponents"] for a in labels}
        actions = {a:[matrix(modules[a]["reflection_matrix"])] for a in labels}
    else:
        assert data["construction"] == "untwisted_quantum_double_graded_modules"
        multiplication = data["group"]["multiplication_table"]
        grades = {a:modules[a]["basis_grading_indices"] for a in labels}
        actions = {a:list(map(matrix,modules[a]["group_action_matrices"])) for a in labels}
        assert all(len(row) == len(multiplication) for row in actions.values())
    for a,b in product(labels,repeat=2):
        pair = [c for c in labels if (a,b,c) in n]
        whole = DM.hstack(*[m for c in pair for m in injections[a,b,c]])
        assert whole.shape == (dims[a]*dims[b],dims[a]*dims[b]) and whole.det() != field.zero
        for c in pair:
            assert len(injections[a,b,c]) == n[a,b,c]
            for injection in injections[a,b,c]:
                assert injection.shape == (dims[a]*dims[b],dims[c])
                for i,k in injection.to_dok():
                    left,right = divmod(i,dims[b])
                    if ordinary:
                        assert (charges[a][left]+charges[b][right]-charges[c][k]) % order == 0
                    else:
                        assert multiplication[grades[a][left]][grades[b][right]] == grades[c][k]
                assert all(tensor(x,y)*injection == injection*z
                           for x,y,z in zip(actions[a],actions[b],actions[c]))
    for a,metric in h.items():
        assert metric.shape == (dims[a],dims[a]) and metric == dagger(metric)
        assert all(field.to_sympy(metric.extract(list(range(k)),list(range(k))).det()).is_positive is True
                   for k in range(1,metric.shape[0]+1))
        assert all(dagger(action)*metric*action == metric for action in actions[a])
    g = {}
    for (a,b,c),row in channels.items():
        basis_maps = injections[a,b,c]
        gram = []
        for left in basis_maps:
            entries = []
            for right in basis_maps:
                pulled = dagger(left)*tensor(h[a],h[b])*right
                factor = (h[c].inv()*pulled).to_list()[0][0]
                assert pulled == h[c].scalarmul(factor).to_dense()
                entries.append(factor)
            gram.append(entries)
        count = n[a,b,c]
        g[a,b,c] = matrix(row["coordinate_metric"]) if matrix_basis else matrix([[row["coordinate_metric"]]])
        assert g[a,b,c] == dagger(g[a,b,c]) and g[a,b,c].shape == (count,count)
        assert all(field.to_sympy(g[a,b,c].extract(list(range(k)),list(range(k))).det()).is_positive is True
                   for k in range(1,count+1))
        assert DM(gram,(count,count),field)*g[a,b,c].transpose() == DM.eye(count,field).to_dense()
        if unit in (a,b):
            assert g[a,b,c] == DM.eye(1,field).to_dense() and basis_maps == [identities[c]]
    f = {tuple(key.split("|")):value(raw) for key,raw in spec["F"].items()}
    blocks = 0
    for a,b,c,d in product(labels,repeat=4):
        left = [(e,alpha,beta) for e in labels for alpha in range(n.get((a,b,e),0))
                for beta in range(n.get((e,c,d),0))]
        right = [(e,gamma,delta) for e in labels for gamma in range(n.get((b,c,e),0))
                 for delta in range(n.get((a,e,d),0))]
        assert len(left) == len(right)
        if not left:
            continue
        count = len(left)
        F = DM([[field(int(i == j)) if unit in (a,b,c) else
                 f[(a,b,c,d,e,q) + (tuple(str(k+1) for k in (alpha,beta,gamma,delta))
                   if spec["indexing"] == "multiplicity@v2" else ())]
                 for j,(q,gamma,delta) in enumerate(right)] for i,(e,alpha,beta) in enumerate(left)],(count,count),field)
        L = DM([[g[a,b,e].to_list()[alpha][other_alpha]*g[e,c,d].to_list()[beta][other_beta]
                 if e == q else field.zero for q,other_alpha,other_beta in left]
                for e,alpha,beta in left],(count,count),field)
        R = DM([[g[b,c,e].to_list()[gamma][other_gamma]*g[a,e,d].to_list()[delta][other_delta]
                 if e == q else field.zero for q,other_gamma,other_delta in right]
                for e,gamma,delta in right],(count,count),field)
        assert dagger(F)*L*F == R, (a,b,c,d)
        # Reconstruct the complete stored equality, not only F^dagger L F=R.
        # Each left injection tree is sum_j right_tree_j * F[i,j].
        right_trees = [tensor(identities[a],injections[b,c,q][gamma])*injections[a,q,d][delta]
                       for q,gamma,delta in right]
        for (e,alpha,beta),coefficients in zip(left,F.to_list()):
            actual = tensor(injections[a,b,e][alpha],identities[c])*injections[e,c,d][beta]
            expected = sum((tree.scalarmul(coefficient) for tree,coefficient in zip(right_trees,coefficients)),
                           DM.zeros(actual.shape,field).to_dense())
            assert actual == expected, ("F recoupling",a,b,c,d,e)
        blocks += 1
    braids = {}
    for a,b in product(labels,repeat=2):
        da,db = dims[a],dims[b]
        rows = [[field.zero for _ in range(da*db)] for _ in range(da*db)]
        for i,j in product(range(da),range(db)):
            action = (identities[b] if ordinary else actions[b][grades[a][i]]).to_list()
            for k in range(db):
                rows[k*da+i][i*db+j] = action[k][j]
        braids[a,b] = DM(rows,(da*db,da*db),field)
    for a,b,c in n:
        count = n[a,b,c]
        r = DM([[field(int(i == j)) if unit in (a,b) else
                 value(spec["R"]["|".join((a,b,c) + ((str(i+1),str(j+1))
                       if spec["indexing"] == "multiplicity@v2" else ()))])
                 for j in range(count)] for i in range(count)],(count,count),field)
        assert dagger(r)*g[a,b,c]*r == g[b,a,c]
        for injection,coefficients in zip(injections[a,b,c],r.to_list()):
            expected = sum((m.scalarmul(v) for m,v in zip(injections[b,a,c],coefficients)),
                           DM.zeros(injection.shape,field).to_dense())
            assert braids[a,b]*injection == expected, ("R intertwining",a,b,c)
    print("COMPLETE_FUSION_BASIS_PASS",len(labels),len(channels),blocks,flush=True)


def _dihedral_complete_controls():
    import solver_verifier_causal_product_modular_projection_independent as P
    for n in range(3, 13):
        print("COMPLETE_DIHEDRAL_START", n, flush=True)
        events = []
        spec, metadata = FR.REP.group_representation("dihedral", n, stage_observer=lambda *row: events.append(row),
                                        with_construction_data=True)
        assert len(spec["labels"]) == ((n+3)//2 if n % 2 else n//2+3)
        n_events = []
        dense = FR.REP.dihedral_fusion(n, stage_observer=lambda *row: n_events.append(row))
        sparse = {(a,b,c): m for a,b,c,m in spec["N"]}
        assert [row["label"] for row in metadata["simple_modules"]] == spec["labels"]
        _check_fusion_basis(spec,metadata)
        assert all(sparse.get(key, 0) == value for key, value in dense.items())
        assert n_events[0] == ("CHARACTER_PRODUCTS", 0, len(spec["labels"])**2)
        assert n_events[-1] == ("CHARACTER_PRODUCTS", len(spec["labels"])**2, len(spec["labels"])**2)
        assert {phase for phase, _, _ in events} == {"INTERTWINERS", "ASSOCIATOR_ROWS", "BRAIDING_PAIRS", "FUSION_METRICS"}
        for phase in {row[0] for row in events}:
            rows = [row for row in events if row[0] == phase]
            assert rows[0][1] == 0 and rows[-1][1] == rows[-1][2]
        try:
            P.project(spec)
        except P.IndependentProductModularProjectionInapplicable as exc:
            assert str(exc) == "valid braided category has nontrivial Müger centre"
        else:
            raise AssertionError("symmetric Rep(D_n) was called modular")
        for table in ("F", "R"):
            bad = copy.deepcopy(spec)
            key = next(key for key,value in bad[table].items() if value["rat"][0])
            bad[table][key] = {"rat": [0, 1]}
            try:
                P.project(bad)
            except P.IndependentProductModularProjectionRejected:
                pass
            else:
                raise AssertionError("bad dihedral " + table + " was accepted")
        if n == 3:
            double = next(row["label"] for row in metadata["simple_modules"] if row["vector_space_dimension"] == 2)
            channel = (double,double,spec["unit"])
            for alteration in ("F-block-phase", "R-phase", "injection-phase"):
                changed, data = copy.deepcopy(spec), copy.deepcopy(metadata)
                if alteration == "F-block-phase":
                    for key,v in changed["F"].items():
                        if key.split("|")[:4] == [double]*4:
                            v["rat"][0] *= -1
                elif alteration == "R-phase":
                    changed["R"]["|".join(channel)]["rat"][0] *= -1
                else:
                    row = next(row for row in data["fusion_basis"]["channels"] if tuple(row["labels"]) == channel)
                    for r in row["injection"]:
                        for v in r:
                            v["rat"][0] *= -1
                # Each alteration preserves every existing weighted metric.
                # It does not preserve the supplied F/R-to-basis relationship.
                try:
                    _check_fusion_basis(changed,data)
                except AssertionError as exc:
                    assert exc.args[0][0] == ("R intertwining" if alteration == "R-phase" else "F recoupling")
                else:
                    raise AssertionError("metric-compatible incorrect splitting data accepted")
                if alteration == "injection-phase":
                    # Transform F with the same channel gauge: this coherent
                    # non-default presentation must still pass every check.
                    for key,v in changed["F"].items():
                        a,b,c,d,e,f = key.split("|")
                        v["rat"][0] *= (-1)**sum(t == channel for t in ((a,b,e),(e,c,d),(b,c,f),(a,f,d)))
                    _check_fusion_basis(changed,data)
            print("METRIC_INSUFFICIENT_AND_COHERENT_GAUGE_PASS",flush=True)
    def broken_observer(*_row):
        raise RuntimeError("injected observation failure")
    assert (FR.REP.group_representation("dihedral", 3, stage_observer=broken_observer, with_construction_data=True)
            == FR.REP.group_representation("dihedral", 3, with_construction_data=True))
    ordinary, data = FR.REP.group_representation("dihedral", 3, with_construction_data=True)
    named, named_data = FR.REP.group_representation("dihedral", 3, name="chosen", with_construction_data=True)
    assert named == {**ordinary, "ring": "chosen-fusion-ring", "cat": "chosen-deterministic-CG-gauge"}
    assert named_data == data
    for n in (True, False, None, 2, 1, 0, -3, 3.0, "3"):
        try:
            FR.REP.group_representation("dihedral", n)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid dihedral order was accepted")


def _double_complete_controls():
    import solver_verifier_causal_product_modular_projection_independent as P
    n_events = []
    dense = FR.REP.quantum_double_fusion(stage_observer=lambda *row: n_events.append(row))
    assert n_events[0] == ("CHARACTER_PRODUCTS", 0, 64) and n_events[-1] == ("CHARACTER_PRODUCTS", 64, 64)
    for labels in (("A", "B", "C"), ("A", "B", "C", "F", "G", "H"), tuple("ABCDEFGH")):
        print("COMPLETE_S3_START", len(labels), flush=True)
        events = []
        spec, metadata = FR.REP.quantum_double(labels, stage_observer=lambda *row: events.append(row),
                                        with_construction_data=True)
        _check_fusion_basis(spec,metadata)
        sparse = {(a,b,c): m for a,b,c,m in spec["N"]}
        assert all(sparse.get((a,b,c), 0) == dense[a,b,c] for a in labels for b in labels for c in labels)
        for phase in ("CHARACTER_PRODUCTS", "INTERTWINERS", "CYCLIC_MODULES", "ASSOCIATOR_ROWS", "BRAIDING_PAIRS", "FUSION_METRICS"):
            rows = [row for row in events if row[0] == phase]
            assert rows[0][1] == 0 and rows[-1][1] == rows[-1][2]
            if phase == "INTERTWINERS":
                assert rows[0][2] == len(labels)**2
        try:
            P.project(spec)
        except P.IndependentProductModularProjectionInapplicable as exc:
            assert len(labels) < 8 and str(exc) == "valid braided category has nontrivial Müger centre"
        else:
            assert len(labels) == 8
        for table in ("F", "R"):
            bad = copy.deepcopy(spec)
            key = next(k for k, v in bad[table].items() if v != {"rat": [0, 1]})
            bad[table][key] = {"rat": [0, 1]}
            try:
                P.project(bad)
            except P.IndependentProductModularProjectionRejected:
                pass
            else:
                raise AssertionError("bad double S3 " + table + " was accepted")
    def broken_observer(*_row):
        raise RuntimeError("injected observation failure")
    labels = ("A", "B", "C")
    assert FR.REP.quantum_double_fusion(stage_observer=broken_observer) == dense
    assert (FR.REP.quantum_double(labels, stage_observer=broken_observer, with_construction_data=True)
            == FR.REP.quantum_double(labels, with_construction_data=True))
    spec, data = FR.REP.quantum_double(labels, with_construction_data=True)
    for alteration in ("missing", "inverse", "embedding", "indefinite"):
        changed = copy.deepcopy(data)
        rows = changed["fusion_basis"]["channels"]
        row = next(row for row in rows if row["coordinate_metric"] != {"rat":[1,1]})
        if alteration == "missing":
            rows.pop()
        elif alteration == "inverse":
            row["coordinate_metric"]["rat"].reverse()
        elif alteration == "embedding":
            row["injection"][0][0] = {"rat":[999,1]}
        else:
            row["coordinate_metric"]["rat"][0] *= -1
        try:
            _check_fusion_basis(spec,changed)
        except AssertionError:
            pass
        else:
            raise AssertionError("altered fusion basis was accepted: "+alteration)
    # A scalar constructor may stop at one Reynolds image only after the
    # exact Hom dimension is known. Wrong dimensions must not truncate or
    # silently remove a complete tensor channel.
    for wrong in (0, 2):
        changed = dict(dense)
        assert changed["C", "C", "A"] == 1
        changed["C", "C", "A"] = wrong
        with patch.object(FR.REP, "_double_fusion", return_value=changed):
            try:
                FR.REP.quantum_double()
            except (AssertionError, ValueError):
                pass
            else:
                raise AssertionError("wrong Hom dimension was accepted")
    for labels in (True, "ABC", [], ["B", "A"], ["A", "AB"], ["A", "C"], ["A", "B", "B"]):
        with patch.object(FR.REP.TENSOR, "reynolds_basis", side_effect=AssertionError("invalid selection reached a basis solve")):
            try:
                FR.REP.quantum_double(labels)
            except ValueError:
                pass
            else:
                raise AssertionError("invalid or nonclosed double S3 subset was accepted")


def _orthonormal_double_controls():
    import sympy as S
    from autotqft.search.representation import S3_DOUBLE
    original, old_data = FR.REP.quantum_double(with_construction_data=True)
    events = []
    normalized, data = FR.REP.quantum_double(with_construction_data=True, orthonormal=True,
                                      stage_observer=lambda *row: events.append(row))
    assert normalized["N"] == original["N"] and normalized["F"] != original["F"]
    assert (len(normalized["F"]), len(normalized["R"])) == (2623, 101)
    assert data["simple_modules"] == old_data["simple_modules"]
    assert data["fusion_basis"]["object_gram_matrices"] == old_data["fusion_basis"]["object_gram_matrices"]
    assert all(row["coordinate_metric"] == {"rat": [1,1]} for row in data["fusion_basis"]["channels"])
    _check_fusion_basis(normalized, data, S.QQ.algebraic_field(S.sqrt(2), S.sqrt(3), S.I))
    rows = [row for row in events if row[0] == "ORTHONORMAL_FUSION_BASIS"]
    assert rows == [("ORTHONORMAL_FUSION_BASIS", 0, 2840), ("ORTHONORMAL_FUSION_BASIS", 2840, 2840)]
    def broken(*_):
        raise RuntimeError("observer failed")
    assert FR.REP.quantum_double(orthonormal=True, stage_observer=broken) == normalized
    with patch.object(FR.REP, "quantum_double", wraps=FR.REP.quantum_double) as constructor:
        public = S3_DOUBLE.construct(S3_DOUBLE.build_parameter())["body"]
    assert constructor.call_count == 1
    assert public["spec"] == normalized and public["representation_data"] == data
    assert FR.REP.quantum_double(with_construction_data=True) == (original, old_data)
    for invalid in (None, 0, 1, "true"):
        try:
            FR.REP.quantum_double(orthonormal=invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("non-Boolean fusion-basis choice accepted")
    print("COMPLETE_ORTHONORMAL_DOUBLE_PASS full embeddings and F/R isometries; original gauge retained", flush=True)


def _graded_double_controls():
    """Nonabelian matrix Gram convention and complete independent Hom counts."""
    from itertools import product
    import sympy as S
    from autotqft.completion import subcategory as SUB
    source = FR.REP._double_modules("A4")
    group,field,modules,dimensions = source
    fusion = FR.REP.quantum_double_fusion(group="A4")
    assert len(modules) == 14 and max(fusion.values()) == 2
    assert sum(n > 0 for n in fusion.values()) == 497
    # Solve full grade-restricted linear equations independently of Reynolds
    # averaging and its character traces, for every multiplicity-two channel.
    for (a,b,c),n in fusion.items():
        if n < 2:
            continue
        grades = [FR.REP._compose(g,h) for g in modules[a]["grades"] for h in modules[b]["grades"]]
        positions = [(i,j) for i,g in enumerate(grades) for j,h in enumerate(modules[c]["grades"]) if g == h]
        equations = []
        for g in group:
            left = S.kronecker_product(modules[a]["actions"][g].to_Matrix(),modules[b]["actions"][g].to_Matrix())
            right = modules[c]["actions"][g].to_Matrix()
            for i,j in product(range(len(grades)),range(dimensions[c])):
                row = [(right[v,j] if i == u else 0)-(left[i,u] if v == j else 0) for u,v in positions]
                if any(row):
                    equations.append(row)
        exact = FR.REP.DM([[field.from_sympy(S.sympify(v)) for v in row] for row in equations],
                         (len(equations),len(positions)),field)
        assert len(positions)-exact.rank() == n, (a,b,c)
    labels = ["0:1","0:1p","0:1pp","0:3"]
    events = []
    spec,data = FR.REP.quantum_double(labels,group="A4",with_construction_data=True,
                                    stage_observer=lambda *row: events.append(row))
    assert ("INTERTWINERS",16,16) in events
    for selected in (labels[:1], labels[:3]):
        child = FR.REP.quantum_double(selected,group="A4")
        assert child["indexing"] == spec["indexing"] == "multiplicity@v2"
        assert child["N"] == [row for row in spec["N"] if all(a in selected for a in row[:3])]
        for table in ("F", "R"):
            count = 6 if table == "F" else 3
            assert child[table] == {key:value for key,value in spec[table].items()
                                    if all(a in selected for a in key.split("|")[:count])}
    _check_fusion_basis(spec,data)
    original = FR.REP._double_intertwiners
    def complex_basis(*args):
        result = original(*args)
        maps,field = result[2],result[4]
        key = ("0:3",)*3
        first,second = maps[key]
        omega = field.from_sympy((-1+S.I*S.sqrt(3))/2)
        maps[key] = [first,second+first*omega]
        return result
    with patch.object(FR.REP,"_double_intertwiners",complex_basis):
        changed,construction = FR.REP.quantum_double(labels,group="A4",with_construction_data=True)
    _check_fusion_basis(changed,construction)
    assert changed["F"] != spec["F"] and changed["N"] == spec["N"]
    channel = next(row for row in construction["fusion_basis"]["channels"] if row["labels"] == ["0:3"]*3)
    assert channel["coordinate_metric"][0][1] != channel["coordinate_metric"][1][0]
    wrong = copy.deepcopy(construction)
    row = next(row for row in wrong["fusion_basis"]["channels"] if row["labels"] == ["0:3"]*3)
    row["coordinate_metric"] = list(map(list,zip(*row["coordinate_metric"])))
    try:
        _check_fusion_basis(changed,wrong)
    except AssertionError:
        pass
    else:
        raise AssertionError("inverse Gram without the required transpose passed")
    # Even discarded parent channels must be complete before a restriction.
    assert len(SUB.restrict_representation(changed,labels[:3],construction)["fusion_basis"]["channels"]) == 9
    for key in ("injections","coordinate_metric"):
        incomplete = copy.deepcopy(construction)
        row = next(row for row in incomplete["fusion_basis"]["channels"] if row["labels"] == ["0:3"]*3)
        row[key].pop()
        try:
            SUB.restrict_representation(changed,labels[:3],incomplete)
        except ValueError:
            pass
        else:
            raise AssertionError("incomplete discarded multiplicity channel accepted")
    reynolds = FR.REP.TENSOR.reynolds_basis
    def duplicate(*args,**kwargs):
        basis = reynolds(*args,**kwargs)
        return [basis[0]]*len(basis) if len(basis) > 1 else basis
    with patch.object(FR.REP.TENSOR,"reynolds_basis",duplicate):
        try:
            FR.REP.quantum_double(labels,group="A4")
        except AssertionError:
            pass
        else:
            raise AssertionError("duplicate multiplicity maps passed the complete splitting check")
    print("GRADED_DOUBLE_CONTROLS_PASS all m=2 Hom spaces; complex matrix gauge; incomplete and duplicate bases rejected",flush=True)


def main():
    _basis_change_controls()
    _recorded_representation_controls()
    _dihedral_complete_controls()
    _double_complete_controls()
    _orthonormal_double_controls()
    _graded_double_controls()
    fusion = FR.REP.quantum_double_fusion()
    # Full published D(S3) fusion table (Cui--Hong--Wang, Quantum
    # Information Processing 14 (2015), Table 2).  The implementation does
    # not consume this table; matching all 64 products is an independent
    # regression for the character construction and tensor decomposition.
    published_rows = [
        ["A", "B", "C", "D", "E", "F", "G", "H"],
        ["B", "A", "C", "E", "D", "F", "G", "H"],
        ["C", "C", "A+B+C", "D+E", "D+E", "G+H", "F+H", "F+G"],
        ["D", "E", "D+E", "A+C+F+G+H", "B+C+F+G+H",
         "D+E", "D+E", "D+E"],
        ["E", "D", "D+E", "B+C+F+G+H", "A+C+F+G+H",
         "D+E", "D+E", "D+E"],
        ["F", "F", "G+H", "D+E", "D+E", "A+B+F", "C+H", "C+G"],
        ["G", "G", "F+H", "D+E", "D+E", "C+H", "A+B+G", "C+F"],
        ["H", "H", "F+G", "D+E", "D+E", "C+G", "C+F", "A+B+H"],
    ]
    for left, row in zip(FR._SIMPLES, published_rows):
        for right, product in zip(FR._SIMPLES, row):
            expected = {simple: 1 for simple in product.split("+")}
            assert _multiplicities(fusion, left, right) == expected

    path = os.path.join(
        os.path.dirname(__file__),
        "fixtures",
        "fusion_category",
        "r6_015_ds3_subcategory.json",
    )
    original = open(path, "rb").read()
    doc = json.loads(original)
    result = FR.verify_realization(doc)
    assert result["outcome"] == "PROVED"
    assert all(result["checks"].values())

    kb_object = os.path.join(
        os.path.dirname(__file__), "..", "kb", "objects",
        "NOCAT__R6_015.json")
    kb_original = open(kb_object, "rb").read()
    entry = json.loads(kb_original)
    obj = entry["payload"]["object"]
    assert entry["id"] == "NOCAT:R6_015"
    assert entry["classification"]["type"] == "no_categorification"
    assert hashlib.sha256(json.dumps({"object_schema":"umtc-v1", "object":obj},
                                    sort_keys=True).encode()).hexdigest() == entry["payload_sha256"]
    assert all(doc[key] == obj[key] for key in ("labels", "unit", "N"))

    tampered = copy.deepcopy(doc)
    tampered["N"] = tampered["N"][:-1]
    try:
        FR.verify_realization(tampered)
    except ValueError as exc:
        assert "differs" in str(exc)
    else:
        raise AssertionError("tampered realization fusion tensor was accepted")

    nonclosed = copy.deepcopy(doc)
    nonclosed["construction"]["simple_map"]["6"] = "D"
    try:
        FR.verify_realization(nonclosed)
    except ValueError as exc:
        assert "tensor closed" in str(exc) or "differs" in str(exc)
    else:
        raise AssertionError("non-closed Drinfeld-double subset was accepted")

    d11 = FR.REP.dihedral_fusion(11)
    d11_simples = FR._D11_SIMPLES

    def normalized(k):
        k %= 11
        return min(k, 11 - k)

    def expected_d11(left, right):
        if left == "A":
            return {right: 1}
        if right == "A":
            return {left: 1}
        if left == "B" and right == "B":
            return {"A": 1}
        if left == "B":
            return {right: 1}
        if right == "B":
            return {left: 1}
        i, j = int(left[1:]), int(right[1:])
        if i == j:
            return {
                "A": 1,
                "B": 1,
                "V%d" % normalized(2 * i): 1,
            }
        return {
            "V%d" % normalized(i + j): 1,
            "V%d" % normalized(i - j): 1,
        }

    for left in d11_simples:
        for right in d11_simples:
            actual = {
                simple: d11[(left, right, simple)]
                for simple in d11_simples
                if d11[(left, right, simple)]
            }
            assert actual == expected_d11(left, right)

    d11_path = os.path.join(
        os.path.dirname(__file__),
        "fixtures",
        "fusion_category",
        "r7_016_d11_rep.json",
    )
    d11_original = open(d11_path, "rb").read()
    d11_doc = json.loads(d11_original)
    d11_result = FR.verify_realization(d11_doc)
    assert d11_result["outcome"] == "PROVED"
    assert all(d11_result["checks"].values())
    r7_kb_object = os.path.join(
        os.path.dirname(__file__), "..", "kb", "objects",
        "NOCAT__R7_016.json")
    r7_original = open(r7_kb_object, "rb").read()
    entry = json.loads(r7_original)
    obj = entry["payload"]["object"]
    assert entry["id"] == "NOCAT:R7_016"
    assert entry["classification"]["type"] == "no_categorification"
    assert hashlib.sha256(json.dumps({"object_schema":"umtc-v1", "object":obj},
                                    sort_keys=True).encode()).hexdigest() == entry["payload_sha256"]
    assert all(d11_doc[key] == obj[key] for key in ("labels", "unit", "N"))

    d11_tampered = copy.deepcopy(d11_doc)
    d11_tampered["construction"]["simple_map"]["7"] = "V5"
    try:
        FR.verify_realization(d11_tampered)
    except ValueError as exc:
        assert "injective" in str(exc) or "differs" in str(exc)
    else:
        raise AssertionError("tampered D_11 realization was accepted")
    assert open(path, "rb").read() == original
    assert open(kb_object, "rb").read() == kb_original
    assert open(d11_path, "rb").read() == d11_original
    assert open(r7_kb_object, "rb").read() == r7_original
    print("fusion_realization_test: exact D(S3)/D_11 constructions, recorded witnesses and negatives pass")


if __name__ == "__main__":
    main()
