"""Complete representation categories from exact tensor splitting bases.

Dihedral groups use rotation charges and rational reflection matrices.
Selected S3/A4/S4 doubles use graded modules, exact multiplicities and Reynolds images.
A4 uses exact projection bases, including its genuine multiplicity-two channel.
S4 shares the Reynolds construction in a rational nonorthonormal gauge.
All construct complete F/R through the same exact basis-change mathematics.
Outputs are untrusted spec@v3 presentations, not verifier/identity verdicts,
family classification or a physical TQFT interpretation. The S3 double can
normalize its supplied positive scalar fusion metrics; coherence and unitarity
still require their separate complete checks.
"""
from copy import deepcopy
from itertools import permutations, product
from math import isqrt, lcm

import sympy as S
from sympy import Matrix, eye
from sympy.polys.matrices import DomainMatrix as DM

from autotqft.backends import exact_algebraic as ALGEBRAIC
from autotqft.evidence import category_contract as CONTRACT, exact_json as CI
from autotqft.verification import scalar_spec as SPEC


def _dihedral_modules(n):
    if type(n) is not int or n < 3:
        raise ValueError("dihedral rotation order must be an integer >= 3")
    scalars = {"A": (0, 1), "B": (0, -1)}
    if n % 2 == 0:
        scalars.update(C=(n//2, 1), D=(n//2, -1))
    doubles = {"V%d" % k: [k, n-k] for k in range(1, (n + 1) // 2)}
    labels = list(scalars) + list(doubles)
    weights = {**{name: [charge] for name, (charge, _) in scalars.items()}, **doubles}
    reflections = {name: Matrix([[sign]]) for name, (_, sign) in scalars.items()}
    reflections.update({name: Matrix([[0, 1], [1, 0]]) for name in doubles})
    dimensions = {name: len(weights[name]) for name in labels}
    assert sum(d*d for d in dimensions.values()) == 2*n
    for name in labels:
        s, charges = reflections[name], weights[name]
        assert s*s == eye(dimensions[name])
        assert all(s[i,j] == 0 or (charges[i]+charges[j]) % n == 0
                   for i in range(len(charges)) for j in range(len(charges)))
    # Fourier orthogonality: rotation sums vanish except for equal charges;
    # For r^k*s, each diagonal reflection entry carries its rotation charge.
    for a,b in product(labels, repeat=2):
        rotation = sum(x == y for x in weights[a] for y in weights[b])
        reflection = sum(reflections[a][i,i]*reflections[b][j,j]
                         for i,j in product(range(dimensions[a]), range(dimensions[b]))
                         if weights[a][i] == weights[b][j])
        assert rotation + reflection == 2*int(a == b)
    return labels, dimensions, weights, reflections


def _observation(stage_observer):
    def observe(phase, completed, total):
        if stage_observer is not None:
            try:
                stage_observer(phase, completed, total)
            except Exception:
                pass  # Observation failure cannot change a mathematical result.
    return observe


def _dm(rows, field):
    # Structural zeroes stay exact; every constructor uses one matrix format
    # so equality checks continue to compare the full intertwining equations.
    return DM(rows, (len(rows), len(rows[0])), field).to_sparse()


def _kron(a, b):
    # The Kronecker coordinate map is injective: no summand or cancellation
    # is omitted when only structurally nonzero factor entries are visited.
    return DM.from_dok({(i*b.shape[0]+k, j*b.shape[1]+l): x*y
                       for (i,j),x in a.to_dok().items()
                       for (k,l),y in b.to_dok().items()},
                      (a.shape[0]*b.shape[0], a.shape[1]*b.shape[1]), a.domain)


def _eye(n, field):
    return DM.eye(n, field)


def _column(matrix):
    return DM.from_dok({(i*matrix.shape[1]+j, 0): value
                       for (i,j),value in matrix.to_dok().items()},
                      (matrix.shape[0]*matrix.shape[1], 1), matrix.domain)


def _reynolds_basis(target, source, inverses, dimension, *, projections, inner=None, seeds=None,
                    inverse_actions=None):
    """Ordered exact Hom basis; callers prove its dimension and full group action.

    Local reduction: T intertwines, so l*A(g)*T = l*T*B(g). If the rows
    l*A(g) span the target dual, l*T determines T. Dually, if B(g)*v spans
    the source, T*v determines T. Check that premise by exact RREF, select
    seeds using only that row/column, then reconstruct every matrix entry.
    Noncyclic evaluation falls back to the full Reynolds images. No assumption
    of irreducibility, unitarity or an algebraically closed field is used here.
    """
    field, (rows, _) = target[0].domain, target[0].shape
    columns, order = source[0].shape[0], len(inverses)
    zero, one = field.zero, field.one
    actions = target if projections else source
    size = rows if projections else columns
    orbit = [m.extract([0], list(range(size))).transpose() if projections else
             m.extract(list(range(size)), [0]) for m in actions]
    frame = DM.hstack(*orbit)
    _, pivots = frame.rref()
    cyclic = len(pivots) == size
    if cyclic:
        inverse_frame = frame.extract(list(range(size)), list(pivots)).inv()
    positions = ([(0, j) for j in range(columns)] if projections else
                 [(i, 0) for i in range(rows)]) if cyclic else list(product(range(rows), range(columns)))
    inverse_target = [target[i] for i in inverses] if inverse_actions is None else inverse_actions
    left, right = [m.to_list() for m in inverse_target], [m.to_list() for m in source]
    basis, evaluations = [], []
    for i,j in (product(range(rows), range(columns)) if seeds is None else seeds):
        values = [sum((a[u][i]*b[j][v] for a,b in zip(left,right)),zero)/field(order)
                  for u,v in positions]
        if not any(values):
            continue
        evaluation = _dm([[v] for v in values],field)
        if evaluations and DM.hstack(*evaluations,evaluation).rank() == len(evaluations):
            continue
        if not cyclic:
            t = _dm([values[u*columns:(u+1)*columns] for u in range(rows)],field)
        elif projections:
            t = inverse_frame.transpose()*DM.vstack(*(evaluation.transpose()*source[g] for g in pivots))
        else:
            t = DM.hstack(*(target[g]*evaluation for g in pivots))*inverse_frame
        if inner is not None:
            for previous in basis:
                t -= previous*inner(t,previous)
            norm = inner(t,t)
            assert field.to_sympy(norm).is_positive is True
            root = field.from_sympy(S.sqrt(field.to_sympy(norm)))
            assert root*root == norm
            t = t*(one/root)
            assert inner(t,t) == one and all(inner(t,bm) == zero for bm in basis)
        else:
            pivot = next(v for row in t.to_list() for v in row if v != zero)
            t = t*(one/pivot)
        basis.append(t)
        evaluations.append(evaluation)
        if len(basis) == dimension:
            break
    assert len(basis) == dimension
    return basis


def _basis_change(right, left):
    # A row supported in one column is an exact pivot witness. If every
    # column has one, the selected square system is diagonal and needs no
    # elimination. Keep ordinary exact RREF for overlapping supports, and
    # check the complete original equation on BOTH routes below.
    right, left = right.to_sparse(), left.to_sparse()
    pivots = {}
    for i, row in right.rep.items():
        if len(row) == 1:
            j, value = next(iter(row.items()))
            if value:
                pivots.setdefault(j, (i,value))
    columns = list(range(right.shape[1]))
    if len(pivots) == len(columns):
        rows = left.rep
        change = DM.from_dok({(j,k): v/pivots[j][1] for j in columns
                              for k,v in rows.get(pivots[j][0], {}).items()},
                             (len(columns),left.shape[1]),right.domain)
    else:
        independent = right.transpose().rref()[1]
        assert len(independent) == len(columns)
        change = right.extract(list(independent), columns).inv()*left.extract(
            list(independent), list(range(left.shape[1])))
    assert right*change == left
    return change


def _complete(labels, dimensions, maps, fusion, field, braid, ring, cat, observe,
              *, projections=False, associator=None, cyclic_evaluation=False):
    # Projection trees: T_ec (T_ab x I); injection trees: (J_ab x I) J_ec.
    # In both cases L_i = sum_j R_j F[i,j], so coordinates are change[j,i].
    assert all(len(maps.get((a,b,c), [])) == fusion.get((a,b,c),0)
               for a,b,c in product(labels,repeat=3))
    matrix = any(n > 1 for n in fusion.values())
    unit = labels[0]
    # Lift each first intertwiner once per triple, then join only nonzero
    # fusion channels. Within every d block the original basis order remains
    # (intermediate label, first index, second index).
    channels = {(a,b): [(c,maps[a,b,c]) for c in labels if maps.get((a,b,c))]
                for a,b in product(labels,repeat=2)}
    identities = {n: _eye(n,field) for n in set(dimensions.values())}
    # A checked cyclic covector/vector determines a projection/injection.
    # Evaluate the LAST map before composing, keeping every first map and
    # multiplicity coefficient. The caller proves cyclicity and intertwining.
    # A nontrivial associator still intertwines the two tensor actions. Its
    # composition commutes with evaluating the final source vector/target
    # covector, so strictness is not a premise of this injectivity argument.
    def final_map(t):
        if not cyclic_evaluation:
            return t
        return (t.extract([0], list(range(t.shape[1]))) if projections else
                t.extract(list(range(t.shape[0])), [0]))
    F, R, encoded = {}, {}, {}
    def encode(value):
        if value not in encoded:
            encoded[value] = ALGEBRAIC.serialize(value, field=field)
        return {key: list(item) if isinstance(item, list) else item for key, item in encoded[value].items()}
    observe("ASSOCIATOR_ROWS", 0, len(labels)-1)
    for a, b, c in product(labels[1:], repeat=3):
        transformation = None if associator is None else associator(a, b, c)
        left_blocks, right_blocks = {}, {}
        for e, first in channels[a,b]:
            for alpha, te in enumerate(first,1):
                pair = _kron(te,identities[dimensions[c]])
                for d, second in channels[e,c]:
                    for beta,td in enumerate(second,1):
                        tree = final_map(td)*pair if projections else pair*final_map(td)
                        if transformation is not None and not projections:
                            tree = transformation*tree
                        left_blocks.setdefault(d,[]).append(((e,alpha,beta),tree))
        for f, first in channels[b,c]:
            for gamma, tf in enumerate(first,1):
                pair = _kron(identities[dimensions[a]],tf)
                for d, second in channels[a,f]:
                    for delta,td in enumerate(second,1):
                        tree = final_map(td)*pair if projections else pair*final_map(td)
                        if transformation is not None and projections:
                            tree = tree*transformation
                        right_blocks.setdefault(d,[]).append(((f,gamma,delta),tree))
        for d in labels:
            left, right = left_blocks.get(d,[]), right_blocks.get(d,[])
            assert len(left) == len(right)
            if not left:
                continue
            lm = DM.hstack(*[_column(m) for _,m in left])
            rm = DM.hstack(*[_column(m) for _,m in right])
            change = _basis_change(rm, lm)
            assert change.rank() == change.shape[0]
            coefficients = change.to_list()
            for i, (lk, _) in enumerate(left):
                for j, (rk, _) in enumerate(right):
                    key = (a,b,c,d,lk[0],rk[0])
                    if matrix:
                        key += tuple(map(str, (lk[1],lk[2],rk[1],rk[2])))
                    F["|".join(key)] = encode(coefficients[j][i])
        if b == labels[-1] and c == labels[-1]:
            observe("ASSOCIATOR_ROWS", labels.index(a), len(labels)-1)
    pairs = list(product(labels[1:], repeat=2)) if braid is not None else []
    observe("BRAIDING_PAIRS", 0, len(pairs))
    for ordinal, (a, b) in enumerate(pairs, 1):
        operator = braid(a, b)
        for c in labels:
            if fusion[a,b,c]:
                left = [final_map(t) for t in maps[a,b,c]] if projections else [operator*final_map(t) for t in maps[a,b,c]]
                right = [final_map(t)*operator for t in maps[b,a,c]] if projections else [final_map(t) for t in maps[b,a,c]]
                change = _basis_change(DM.hstack(*map(_column, right)), DM.hstack(*map(_column, left)))
                assert change.shape == (fusion[b,a,c], fusion[a,b,c])
                assert change.rank() == change.shape[0]
                coefficients = change.to_list()
                for i in range(fusion[a,b,c]):
                    for j in range(fusion[b,a,c]):
                        key = (a,b,c) + ((str(i+1),str(j+1)) if matrix else ())
                        R["|".join(key)] = encode(coefficients[j][i])
        if b == labels[-1]:
            observe("BRAIDING_PAIRS", ordinal, len(pairs))
    spec = dict(schema="spec@v3", indexing="multiplicity@v2" if matrix else "scalar@v1", labels=list(labels), unit=unit,
                ring=ring, cat=cat, N=[[a,b,c,fusion[a,b,c]] for a,b,c in product(labels,repeat=3) if fusion[a,b,c]],
                F=F, R=R, unrecognised=[], multiplicity_free=not matrix)
    if not matrix:
        (SPEC.validate_complete if braid is not None else SPEC.validate_complete_fusion)(spec)
    return spec


def dihedral_fusion(rotation_order, *, stage_observer=None):
    """Full dense N for the dihedral group of order 2*rotation_order."""
    labels, dimensions, weights, reflections = _dihedral_modules(rotation_order)
    diagonal = {a: [(weights[a][i], int(reflections[a][i,i]))
                    for i in range(dimensions[a]) if reflections[a][i,i]] for a in labels}
    observe = _observation(stage_observer)
    observe("CHARACTER_PRODUCTS", 0, len(labels)**2)
    fusion = {}
    for a, b in product(labels, repeat=2):
        for c in labels:
            # Exact Fourier sums on the rotation and reflection cosets:
            # 2*N_ab^c is the surviving charge count with reflection signs.
            rotation = sum((x+y-z) % rotation_order == 0
                           for x,y,z in product(weights[a], weights[b], weights[c]))
            reflection = sum(sa*sb*sc
                             for (x,sa),(y,sb),(z,sc) in product(diagonal[a], diagonal[b], diagonal[c])
                             if (x+y-z) % rotation_order == 0)
            doubled = rotation + reflection
            assert doubled in (0, 2)
            fusion[a,b,c] = doubled//2
        if b == labels[-1]:
            observe("CHARACTER_PRODUCTS", (labels.index(a)+1)*len(labels), len(labels)**2)
    return fusion


def dihedral(rotation_order, *, stage_observer=None, with_construction_data=False):
    """One complete symmetric Rep(D_n), optionally with its exact splitting data.

    The optional pair contains the unchanged spec and untrusted construction
    coordinates. A supplied metric is not a verifier or physical verdict.
    """
    observe = _observation(stage_observer)
    labels, dimensions, weights, reflections = _dihedral_modules(rotation_order)
    images = {a:[DM.from_Matrix(value).convert_to(S.QQ).to_sparse()] for a,value in reflections.items()}
    maps, fusion = _generator_intertwiners(labels,dimensions,images,S.QQ,observe,
                                         weights,rotation_order,column_major=False)
    assert all(n in (0,1) for n in fusion.values())
    def braid(a, b):
        da, db = dimensions[a], dimensions[b]
        rows = [[S.QQ.zero for _ in range(da*db)] for _ in range(da*db)]
        for i, j in product(range(da), range(db)):
            rows[j*da+i][i*db+j] = S.QQ.one
        return _dm(rows, S.QQ)
    spec = _complete(labels, dimensions, maps, fusion, S.QQ, braid,
                     "Rep-D%d-order-%d" % (rotation_order,2*rotation_order),
                     "rational-intertwiner-basis", observe)
    for a, b, c in product(labels[1:], labels[1:], labels):
        if fusion[a,b,c]:
            left, right = spec["R"]["|".join((a,b,c))]["rat"], spec["R"]["|".join((b,a,c))]["rat"]
            assert left[0]*right[0] == left[1]*right[1]
    if with_construction_data:
        data = _representation_construction_data(
            "dihedral-representation", (labels, dimensions, weights, reflections),
            rotation_order)
        metrics = {a: _eye(dimensions[a], S.QQ) for a in labels}
        data["fusion_basis"] = _fusion_basis_data(
            labels, maps, metrics, S.QQ, observe)
        return spec, data
    return spec


def _compose(left, right):
    return tuple(left[i] for i in right)


def _inverse(element):
    return tuple(element.index(i) for i in range(len(element)))


def _conjugate(x, g):
    return _compose(_compose(x, g), _inverse(x))


def _induced_graded_module(group, field, representative, representation):
    """Induce an exact matrix representation of the full centralizer.

    EGNO, Tensor Categories, Examples 8.5.4/8.5.6: equivariant graded modules
    and their braiding. This materializes coordinates, not a validity verdict.
    """
    # scientific-ref: EGNO_graded_group_double@tensor_categories_2015_examples_8_5_4_8_5_6
    subgroup = tuple(x for x in group if _compose(x,representative) == _compose(representative,x))
    matrices = {x: representation(x) for x in subgroup}
    dimension = matrices[subgroup[0]].shape[0]
    assert dimension > 0 and all(m.shape == (dimension,dimension) and m.domain == field for m in matrices.values())
    identity = tuple(range(len(representative)))
    assert matrices[identity] == _eye(dimension,field)
    assert all(matrices[_compose(x,y)] == matrices[x]*matrices[y] for x,y in product(subgroup,repeat=2))
    unseen, reps, cosets = set(group), [], {}
    while unseen:
        t = min(unseen)
        coset = {_compose(t,h) for h in subgroup}
        assert t in coset and coset <= unseen
        for h in subgroup:
            cosets[_compose(t,h)] = (len(reps),h)
        reps.append(t)
        unseen.difference_update(coset)
    actions = {}
    for x in group:
        entries = {}
        for column,t in enumerate(reps):
            row,h = cosets[_compose(x,t)]
            for (i,j),value in matrices[h].to_dok().items():
                entries[row*dimension+i,column*dimension+j] = value
        size = len(reps)*dimension
        actions[x] = DM.from_dok(entries,(size,size),field)
    return dict(grades=tuple(_conjugate(t,representative) for t in reps for _ in range(dimension)),actions=actions)


def _double_modules(group_name="S3"):
    if group_name not in ("S3", "S4", "A4", "C2", "C3"):
        raise ValueError("selected double group must be S3, S4, A4, C2 or C3")
    identity, transposition, cycle = (0,1,2), (1,0,2), (1,2,0)
    omega = (-1+S.sqrt(3)*S.I)/2
    field = S.QQ.algebraic_field(omega,S.I) if group_name == "S4" else S.QQ.algebraic_field(omega)
    phase = field.from_sympy(omega)
    def induced(representative, character):
        return _induced_graded_module(group,field,representative,lambda h: _dm([[character(h)]],field))
    if group_name in ("C2", "C3"):
        n = int(group_name[1:])
        group = tuple(tuple((i+k) % n for i in range(n)) for k in range(n))
        root = field(-1) if n == 2 else phase
        modules = {"%d:%d" % (g,k): induced(group[g], lambda x,k=k: root**(k*group.index(x)))
                   for g,k in product(range(n),repeat=2)}
        identity = tuple(range(n))
    elif group_name == "A4":
        labels,dimensions,images,_,_ = _a4_modules(field=field)
        vertices = ((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1))
        group = tuple(tuple(vertices.index(tuple(m.to_Matrix()*Matrix(v))) for v in vertices)
                      for m in images["3"])
        identity = tuple(range(4))
        assert len(set(group)) == 12 and group[0] == identity
        modules = {"0:"+a:dict(grades=(identity,)*dimensions[a],actions=dict(zip(group,images[a])))
                   for a in labels}
        unseen, ordinal = set(group)-{identity}, 1
        while unseen:
            representative = min(unseen)
            conjugates = {_conjugate(t,representative) for t in group}
            assert representative in conjugates and conjugates <= unseen
            unseen.difference_update(conjugates)
            subgroup = tuple(g for g in group if _compose(g,representative) == _compose(representative,g))
            if len(subgroup) == 3:
                powers = [identity,representative,_compose(representative,representative)]
                assert set(powers) == set(subgroup)
                characters = [{g:phase**(k*powers.index(g)) for g in subgroup} for k in range(3)]
            else:
                assert len(subgroup) == 4 and all(_compose(g,g) == identity for g in subgroup)
                first,second = [g for g in subgroup if g != identity][:2]
                coordinates = {identity:(0,0),first:(1,0),second:(0,1),_compose(first,second):(1,1)}
                assert set(coordinates) == set(subgroup)
                characters = [{g:field((-1)**sum(a*b for a,b in zip(bits,coordinates[g])))
                               for g in subgroup} for bits in product(range(2),repeat=2)]
            for k,character in enumerate(characters):
                modules[str(ordinal)+":"+str(k)] = induced(representative,character.__getitem__)
            ordinal += 1
    elif group_name == "S4":
        group,labels,dimensions,images,*_ = _s4_modules(field)
        identity = tuple(range(4))
        modules = {"0:"+a:dict(grades=(identity,)*dimensions[a],actions=dict(zip(group,images[a])))
                   for a in labels}
        unseen, ordinal = set(group)-{identity}, 1
        while unseen:
            representative = min(unseen)
            conjugates = {_conjugate(t,representative) for t in group}
            assert conjugates <= unseen
            unseen.difference_update(conjugates)
            subgroup = tuple(g for g in group if _compose(g,representative) == _compose(representative,g))
            powers = [identity]
            value = representative
            while value != identity:
                powers.append(value)
                value = _compose(value,representative)
            if len(powers) == len(subgroup):
                root = phase if len(powers) == 3 else field.from_sympy(S.I)
                assert len(powers) in (3,4)
                for k in range(len(powers)):
                    modules[f"{ordinal}:{k}"] = induced(representative,
                        lambda g,k=k: root**(k*powers.index(g)))
            elif len(subgroup) == 4:
                second = next(g for g in subgroup if g not in powers)
                coordinates = {identity:(0,0),representative:(1,0),second:(0,1),
                               _compose(representative,second):(1,1)}
                assert set(coordinates) == set(subgroup) and all(_compose(g,g) == identity for g in subgroup)
                for k,bits in enumerate(product(range(2),repeat=2)):
                    modules[f"{ordinal}:{k}"] = induced(representative,
                        lambda g,bits=bits: field((-1)**sum(a*b for a,b in zip(bits,coordinates[g]))))
            else:
                # The double-transposition centralizer is D8. Its matrix
                # irrep cannot be replaced by a list of one-dimensional characters.
                assert len(subgroup) == 8
                rotation = next(g for g in subgroup if _compose(g,g) == representative)
                rotation_powers = [identity,rotation,representative,_compose(representative,rotation)]
                reflection = next(g for g in subgroup if g not in rotation_powers and _compose(g,g) == identity)
                assert _conjugate(reflection,rotation) == _inverse(rotation)
                coordinates = {_compose(r,identity if j == 0 else reflection):(i,j)
                               for i,r in enumerate(rotation_powers) for j in range(2)}
                assert set(coordinates) == set(subgroup)
                for k,bits in enumerate(product(range(2),repeat=2)):
                    modules[f"{ordinal}:{k}"] = induced(representative,
                        lambda g,bits=bits: field((-1)**sum(a*b for a,b in zip(bits,coordinates[g]))))
                r = _dm([[field.zero,-field.one],[field.one,field.zero]],field)
                s = _dm([[field.one,field.zero],[field.zero,-field.one]],field)
                representations = {g:r**i*s**j for g,(i,j) in coordinates.items()}
                modules[f"{ordinal}:4"] = _induced_graded_module(group,field,representative,representations.__getitem__)
            ordinal += 1
    else:
        group = tuple(permutations(range(3)))
        powers = [identity, cycle, _compose(cycle, cycle)]
        sign = lambda p: (-1)**sum(p[i] > p[j] for i in range(3) for j in range(i+1,3))
        modules = {
            "A": induced(identity, lambda x: field.one),
            "B": induced(identity, lambda x: field(sign(x))),
            "D": induced(transposition, lambda x: field.one),
            "E": induced(transposition, lambda x: field.one if x == identity else -field.one),
            "F": induced(cycle, lambda x: field.one),
            "G": induced(cycle, lambda x: phase**powers.index(x)),
            "H": induced(cycle, lambda x: phase**(2*powers.index(x))),
        }
        actions = {}
        for p in group:
            columns = []
            for vector in ((1,0,-1),(0,1,-1)):
                image = [0,0,0]
                for i,v in enumerate(vector):
                    image[p[i]] += v
                columns.append(image[:2])
            actions[p] = _dm([[field(columns[j][i]) for j in range(2)] for i in range(2)],field)
        modules["C"] = dict(grades=(identity,identity),actions=actions)
        modules = {name:modules[name] for name in "ABCDEFGH"}
    dimensions = {name:len(module["grades"]) for name,module in modules.items()}
    assert sum(d*d for d in dimensions.values()) == len(group)**2
    for a,module in modules.items():
        assert module["actions"][identity] == _eye(dimensions[a],field)
        for x in group:
            assert all(v == field.zero or module["grades"][i] == _conjugate(x,module["grades"][j])
                       for i,row in enumerate(module["actions"][x].to_list()) for j,v in enumerate(row))
            assert all(module["actions"][x]*module["actions"][y] == module["actions"][_compose(x,y)] for y in group)
    return group,field,modules,dimensions


def _cyclic_double_twist(source, group_name, power, observe):
    """DPR cocycles inflated along the selected cyclic abelianization.

    For chi:G->Z/n, omega(g,h,k)=zeta_n^(p chi(g) floor((chi(h)+chi(k))/n)).
    Its transgressions are theta_g(x,y)=omega(g,x,y) and
    gamma_x(g,h)=omega(x,g,h). Multiplying each original action by
    zeta_(n*n)^(p chi(g) chi(x)) gives its required projective multiplier.
    This is not arbitrary H^3(G) or an arbitrary G-crossed extension solver.
    """
    # scientific-ref: Mason_Ng_twisted_double@arxiv_math_0002246v1_eq4_12
    if group_name == "S4" and power != 0:
        raise ValueError("the selected S4 double is untwisted")
    n = 2 if group_name in ("S3", "C2") else 3
    if type(power) is not int or not 0 <= power < n:
        raise ValueError("cyclic_cocycle must be an integer from 0 through quotient order minus one")
    if power == 0:
        return source, None
    group,old_field,original,dimensions = source
    if group_name == "S3":
        charges = {x: sum(x[i] > x[j] for i in range(3) for j in range(i+1,3)) % 2 for x in group}
    elif group_name == "A4":
        # The nontrivial 0:1p module is the chosen character of A4/V4 = Z3.
        third_root = old_field.from_sympy((-1+S.sqrt(3)*S.I)/2)
        charges = {x: next(k for k in range(3)
                           if original["0:1p"]["actions"][x].to_list()[0][0] == third_root**k)
                   for x in group}
    else:
        charges = {x: group.index(x) for x in group}
    assert set(charges.values()) == set(range(n))
    assert all(charges[_compose(x,y)] == (charges[x]+charges[y]) % n for x,y in product(group,repeat=2))
    field = S.QQ.algebraic_field(S.exp(2*S.pi*S.I/lcm(3,n*n)))
    phase = field.from_sympy(S.exp(2*S.pi*S.I/(n*n)))
    assert phase**(n*n) == field.one and phase**n != field.one
    def exponent(a,b,c):
        return power*n*a*((b+c)//n)
    # Prove normalization and the full cyclic cocycle identity before lifting
    # it along the checked homomorphism. No group tuple is sampled.
    observe("CYCLIC_COCYCLE",0,n**4)
    for a,b,c,d in product(range(n),repeat=4):
        assert (exponent(b,c,d)+exponent(a,(b+c)%n,d)+exponent(a,b,c)-
                exponent((a+b)%n,c,d)-exponent(a,b,(c+d)%n)) % (n*n) == 0
    assert all(exponent(0,b,c) == exponent(b,0,c) == exponent(b,c,0) == 0
               for b,c in product(range(n),repeat=2))
    observe("CYCLIC_COCYCLE",n**4,n**4)
    modules = {}
    for a,module in original.items():
        q = charges[module["grades"][0]]
        assert all(charges[g] == q for g in module["grades"])
        actions = {x: m.convert_to(field)*phase**(power*q*charges[x])
                   for x,m in module["actions"].items()}
        assert all(actions[x]*actions[y] == actions[_compose(x,y)]*
                   phase**exponent(q,charges[x],charges[y]) for x,y in product(group,repeat=2))
        modules[a] = {"grades": module["grades"], "actions": actions}
    phases = [phase**i for i in range(n*n)]
    def omega(g,h,k):
        return phases[exponent(charges[g],charges[h],charges[k]) % (n*n)]
    return (group,field,modules,dimensions), {
        "name": "cyclic-cocycle-%d" % power, "theta": omega, "gamma": omega,
        "associator": lambda g,h,k: phases[-exponent(charges[g],charges[h],charges[k]) % (n*n)]}


def _s4_quotient_cocycle():
    """One checked extension of the A4 power-one cocycle through S4/V4=S3.

    These finite cochains are the solution retained in the nonzero-quotient
    study, not a classification of H^3 or a new cohomology solver. Ordering is
    lexicographic permutations; omega omits triples containing the identity.
    Recheck their complete identities, not a stored solver-success flag.
    """
    G = tuple(permutations(range(3)))
    e = G[0]
    omega = dict(zip(product(G[1:],repeat=3), map(int,
        "011112201000022102200000010220000222201001111000001022000022220100"
        "11110000001111220100002210220000000000000000000000000000000"), strict=True))
    cochain = dict(zip(product(G,repeat=2),map(int,
        "000000" "006060" "060600" "004128" "032511" "000000"),strict=True))
    w = lambda g,h,k: omega.get((g,h,k),0)
    lam = lambda g,x: cochain[g,x]
    # scientific-ref: Mason_Ng_twisted_double@arxiv_math_0002246v1_eq4_12
    theta = lambda g,x,y: (w(g,x,y)+w(x,y,_conjugate(_inverse(_compose(x,y)),g))-
                           w(x,_conjugate(_inverse(x),g),y)) % 3
    gamma = lambda x,g,h: (w(g,h,x)+w(x,_conjugate(_inverse(x),g),_conjugate(_inverse(x),h))-
                           w(g,x,_conjugate(_inverse(x),h))) % 3
    for g,h,k,l in product(G,repeat=4):
        assert (w(h,k,l)+w(g,_compose(h,k),l)+w(g,h,k)-
                w(_compose(g,h),k,l)-w(g,h,_compose(k,l))) % 3 == 0
    for g,x,y in product(G,repeat=3):
        assert (lam(g,x)+lam(_conjugate(_inverse(x),g),y)-
                lam(g,_compose(x,y))-3*theta(g,x,y)) % 9 == 0
    assert all(w(e,g,h) == w(g,e,h) == w(g,h,e) == 0 for g,h in product(G,repeat=2))
    assert all(lam(e,g) == lam(g,e) == 0 for g in G)
    partitions = (((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2)))
    def quotient(g):
        return tuple(partitions.index(tuple(sorted(tuple(sorted(g[i] for i in pair))
                                                   for pair in partition))) for partition in partitions)
    E = tuple(permutations(range(4)))
    assert set(map(quotient,E)) == set(G)
    assert all(quotient(_compose(g,h)) == _compose(quotient(g),quotient(h)) for g,h in product(E,repeat=2))
    return G,quotient,w,lam,theta,gamma


def _rephase_modules(source, field, factor):
    """Apply a grade/action cochain without changing any vector coordinates."""
    group,old_field,modules,dimensions = source
    embedded = {v:field.from_sympy(old_field.to_sympy(v)) for m in modules.values()
                for a in m["actions"].values() for v in a.to_dok().values()}
    phased = {a:dict(grades=m["grades"],actions={x:DM.from_dok({
        (i,j):embedded[v]*factor(m["grades"][i],x) for (i,j),v in matrix.to_dok().items()},matrix.shape,field)
        for x,matrix in m["actions"].items()}) for a,m in modules.items()}
    return group,field,phased,dimensions


def _s4_quotient_twist(source, observe):
    G,q,w,lam,theta,gamma = coordinates = _s4_quotient_cocycle()
    field = S.QQ.algebraic_field(S.exp(2*S.pi*S.I/36))
    z = field.from_sympy(S.exp(2*S.pi*S.I/9))
    phases = [z**i for i in range(9)]
    phase = lambda n: phases[n % 9]
    source = _rephase_modules(source,field,lambda g,x:phase(lam(q(g),q(x))))
    group,_,modules,dimensions = source
    observe("PROJECTIVE_MODULES",0,len(modules))
    for ordinal,(a,m) in enumerate(modules.items(),1):
        for x,y in product(group,repeat=2):
            factor = DM.diag([phase(3*theta(q(g),q(x),q(y))) for g in m["grades"]],field)
            assert m["actions"][x]*m["actions"][y] == factor*m["actions"][_compose(x,y)]
        observe("PROJECTIVE_MODULES",ordinal,len(modules))
    return source,dict(name="S4-quotient-nonzero-power-one", coordinates=coordinates, phase=phase,
        theta=lambda g,x,y:phase(3*theta(q(g),q(x),q(y))),
        gamma=lambda x,g,h:phase(3*gamma(q(x),q(g),q(h))),
        associator=lambda g,h,k:phase(-3*w(q(g),q(h),q(k))))


def _check_quotient_crossing(coordinates, s):
    """Full phase equations in the dephased relative-module coordinates.

    alpha:(XY)Z->X(YZ), J:T(XY)->T(X)T(Y), and
    c(x_g tensor y_h)=zeta9^b(g,h) rho^0(s_q^-1 g)y_h tensor x_g.
    The actual S4 action words are checked separately by the lineage owner.
    """
    # scientific-ref: Gelaki_Naidu_Nikshych_relative_center@arxiv_0905_3117v1
    # Definition 2.10, diagrams 10--12. In diagram 12 the bottom inverse
    # associator is traversed backwards, hence the final +alpha below.
    G,_,w,lam,_,gamma = coordinates
    e = G[0]
    C = tuple(g for g in G if g == e or _compose(_compose(g,g),g) == e)
    assert s != e and _compose(s,s) == e and len(C) == 3
    mu = lambda x,g,h:(3*gamma(x,g,h)+lam(g,x)+lam(h,x)-lam(_compose(g,h),x)) % 9
    alpha = lambda g,h,k:-3*w(g,h,k) % 9
    b = lambda g,h:lam(_conjugate(g,h),g)
    j = lambda t,g,h:mu(t,_conjugate(t,g),_conjugate(t,h))
    for x,y,g,h in product(G,repeat=4):
        assert (mu(x,g,h)+mu(y,_conjugate(_inverse(x),g),_conjugate(_inverse(x),h))-
                mu(_compose(x,y),g,h)) % 9 == 0
    for g,h,k in product(G,repeat=3):
        assert (alpha(g,h,k)+j(s,g,_compose(h,k))+j(s,h,k)-j(s,_compose(g,h),k)-j(s,g,h)-
                alpha(_conjugate(s,g),_conjugate(s,h),_conjugate(s,k))) % 9 == 0
        t = e if g in C else s
        local = _compose(_inverse(t),g)
        ghg,gkg = _conjugate(g,h),_conjugate(g,k)
        assert (alpha(g,h,k)+b(g,_compose(h,k))+mu(local,_conjugate(local,h),_conjugate(local,k))+
                j(t,_conjugate(local,h),_conjugate(local,k))+alpha(ghg,gkg,g)-
                b(g,h)-alpha(ghg,g,k)-b(g,k)) % 9 == 0
        hkh,ghk = _conjugate(h,k),_conjugate(_compose(g,h),k)
        assert (alpha(g,h,k)+b(h,k)-alpha(g,hkh,h)+b(g,hkh)+alpha(ghk,g,h)-b(_compose(g,h),k)) % 9 == 0
    for g,h in product(G,repeat=2):
        assert (j(s,g,h)+j(s,_conjugate(s,g),_conjugate(s,h))) % 9 == 0
        assert (j(s,g,h)+b(_conjugate(s,g),_conjugate(s,h))-b(g,h)-j(s,_conjugate(g,h),g)) % 9 == 0
        for x in C:
            g1,h1 = _conjugate(x,g),_conjugate(x,h)
            assert (mu(x,g1,h1)+b(g1,h1)-b(g,h)-mu(x,_conjugate(x,_conjugate(g,h)),g1)) % 9 == 0
            assert (mu(x,_conjugate(s,g),_conjugate(s,h))+
                    j(s,_conjugate(_inverse(_conjugate(s,x)),g),_conjugate(_inverse(_conjugate(s,x)),h))-
                    j(s,g,h)-mu(_conjugate(s,x),g,h)) % 9 == 0
    assert all(j(s,e,g) == j(s,g,e) == b(e,g) == b(g,e) == 0 for g in G)


def _double_intertwiners(source, observe, twist=None, simple_labels=None):
    group,field,modules,dimensions = source
    parent,unit = tuple(modules),next(iter(modules))
    labels = parent if simple_labels is None else simple_labels
    if (not isinstance(labels,(list,tuple)) or not labels or labels[0] != unit or
            any(type(a) is not str or a not in parent for a in labels) or
            len(set(labels)) != len(labels)):
        raise ValueError("double labels must be distinct known simples, with the unit first")
    # Character products include EVERY possible parent summand. Only after
    # exact closure is established may the omitted intertwiner problems be
    # skipped. Each retained Hom basis uses the same seeds and gauge as before.
    fusion = _double_fusion(group,field,modules,dimensions,observe,twist)
    if any(fusion[a,b,c] for a,b in product(labels,repeat=2) for c in parent if c not in labels):
        raise ValueError("double selected simples are not tensor closed")
    if any(sum(fusion[a,b,unit] for b in labels) != 1 for a in labels):
        raise ValueError("double selected simples are not dual closed")
    modules = {a:modules[a] for a in labels}
    dimensions = {a:dimensions[a] for a in labels}
    # Retain the ambient fusion table, including its scalar/matrix indexing
    # convention; only unselected tensor splitting problems are omitted.
    injections = {}
    inverses = [group.index(_inverse(g)) for g in group]
    images = {c:[modules[c]["actions"][g] for g in group] for c in labels}
    inverse_factors = {} if twist is None else {
        (g,x):field.one/twist["theta"](g,x,_inverse(x)) for g,x in product(group,repeat=2)}
    observe("INTERTWINERS",0,len(labels)**2)
    for ordinal,(a,b) in enumerate(product(labels,repeat=2),1):
        da,db = dimensions[a],dimensions[b]
        tensor_maps = {g:_kron(modules[a]["actions"][g],modules[b]["actions"][g]) for g in group}
        grades = [_compose(x,y) for x in modules[a]["grades"] for y in modules[b]["grades"]]
        inverse_actions = None
        if twist is not None:
            # DPR gamma multiplies the OUTPUT-grade row. The projective
            # inverse is A(x^-1) theta_g(x,x^-1)^-1, scaling its INPUT column.
            # A single phase per simple is insufficient for noncyclic quotients.
            # scientific-ref: Mason_Ng_twisted_double@arxiv_math_0002246v1_eq4_12
            tensor_maps = {x:DM.from_dok({(i,j):v*twist["gamma"](
                x,modules[a]["grades"][i//db],modules[b]["grades"][i%db])
                for (i,j),v in m.to_dok().items()},m.shape,field) for x,m in tensor_maps.items()}
            inverse_actions = [DM.from_dok({(i,j):v*inverse_factors[grades[j],x]
                for (i,j),v in tensor_maps[_inverse(x)].to_dok().items()},(da*db,da*db),field) for x in group]
            assert all(tensor_maps[g]*m == _eye(da*db,field)
                       for g,m in zip(group,inverse_actions,strict=True))
        for c in labels:
            if not fusion[a,b,c]:
                continue
            dc = dimensions[c]
            # Averaging on grading-preserving Hom is an invariant projector.
            # Its exact character trace gives the COMPLETE Hom denominator.
            basis = _reynolds_basis(list(tensor_maps.values()), images[c], inverses, fusion[a,b,c],
                projections=False, inverse_actions=inverse_actions,
                seeds=((i,j) for i,j in product(range(da*db),range(dc))
                                          if grades[i] == modules[c]["grades"][j]))
            for injection in basis:
                assert injection.rank() == dc
                assert all(tensor_maps[g]*injection == injection*modules[c]["actions"][g] for g in group)
                assert all(grades[i] == modules[c]["grades"][j] for i,j in injection.to_dok())
            injections[a,b,c] = basis
        whole = DM.hstack(*[m for c in labels for m in injections.get((a,b,c),[])])
        assert whole.shape == (da*db,da*db) and whole.rank() == da*db
        if b == labels[-1]:
            observe("INTERTWINERS",ordinal,len(labels)**2)
    unit = labels[0]
    assert all(injections[unit,a,a] == injections[a,unit,a] == [_eye(dimensions[a],field)] for a in labels)
    return labels,dimensions,injections,fusion,field,modules


def _representation_construction_data(kind, source, rotation_order=None):
    """Serialize the same module coordinates used in this construction."""
    if kind == "dihedral-representation":
        labels, dimensions, weights, reflections = source
        group = {
            "kind": "dihedral", "order": 2*rotation_order,
            "rotation_order": rotation_order, "generators": ["r", "s"],
            "relations": ["r^n=1", "s^2=1", "s*r*s=r^-1"],
            "element_normal_form": "r^k*s^e; 0<=k<n, e in {0,1}",
            "multiplication": "(k,e)*(l,f)=((k+(-1)^e*l) mod n,(e+f) mod 2)",
        }
        modules = [{
            "label": label, "vector_space_dimension": dimensions[label],
            "rotation_recipe": {
                "primitive_root": "exp(2*pi*i/n)", "order": rotation_order,
                "diagonal_exponents": list(weights[label])},
            "reflection_matrix": [[{"rat": [int(value), 1]} for value in row]
                                  for row in reflections[label].tolist()],
        } for label in labels]
        construction = "ordinary_group_representations"
    elif kind in ("untwisted-double", "s4-representation") and rotation_order is None:
        elements, field, source, dimensions = source
        positions = {element: i for i, element in enumerate(elements)}
        group = {
            "kind": "permutation_group", "order": len(elements),
            "elements": [list(element) for element in elements],
            "composition": "left[right[i]]; permutations of {" + ",".join(map(str,range(len(elements[0])))) + "}",
            "identity_index": positions[tuple(range(len(elements[0])))],
            "multiplication_table": [[positions[_compose(x,y)] for y in elements] for x in elements],
        }
        encoded = {}
        for module in source.values():
            for matrix in module["actions"].values():
                for row in matrix.to_list():
                    for value in row:
                        if value not in encoded:
                            encoded[value] = ALGEBRAIC.serialize(value, field=field)
        modules = [{
            "label": label, "vector_space_dimension": dimensions[label],
            **({"basis_grading_indices": [positions[g] for g in module["grades"]]}
               if kind == "untwisted-double" else {}),
            "group_action_matrices": [
                [[deepcopy(encoded[value]) for value in row] for row in module["actions"][g].to_list()]
                for g in elements],
        } for label, module in source.items()]
        construction = ("untwisted_quantum_double_graded_modules" if kind == "untwisted-double"
                        else "ordinary_group_representations")
    else:
        raise ValueError("unsupported recorded representation construction")
    return {
        "construction": construction, "group": group, "simple_modules": modules,
        "vector_basis_order": "matrix row/column order; no orthonormality assertion",
        "scope": "Recorded underlying module data in the constructor's simple-label convention. "
                 "Module inner products are not fusion-space metrics; the separately supplied fusion_basis "
                 "contains candidate metric coordinates, not a unitary-verifier, categorical group action, "
                 "physical symmetry or TQFT qualification.",
    }


def _fusion_basis_data(labels, injections, metrics, field, observe):
    """Retain complete splitting bases and their inverse-transpose Gram metrics.

    J_i^dagger (H_a tensor H_b) J_j = Lambda[i,j] H_c. Stored F rows
    expand left injections in the right basis, hence Lambda_L = conj(F)
    Lambda_R F^T. G = Lambda^{-T} therefore obeys F^dagger G_L F = G_R.
    The transpose matters for complex off-diagonal multiplicity metrics.
    No square-root gauge change or repeated intertwiner solve is needed.
    """
    encoded, conjugates = {}, {}
    def encode(value):
        if value not in encoded:
            encoded[value] = ALGEBRAIC.serialize(value, field=field)
        return deepcopy(encoded[value])
    def matrix_values(matrix):
        return [[encode(value) for value in row] for row in matrix.to_list()]
    def dagger(matrix):
        for value in matrix.to_dok().values():
            if value not in conjugates:
                conjugates[value] = field.from_sympy(S.conjugate(field.to_sympy(value)))
        return DM.from_dok({(j,i): conjugates[value] for (i,j),value in matrix.to_dok().items()},
                           (matrix.shape[1],matrix.shape[0]),field)
    tensor_metrics = {(a,b): _kron(metrics[a],metrics[b]) for a,b in product(labels,repeat=2)}
    rows = []
    selected = [(key,m) for key,m in injections.items() if all(a in labels for a in key)]
    matrix = any(len(basis) > 1 for _,basis in selected)
    observe("FUSION_METRICS",0,len(selected))
    for ordinal,((a,b,c),basis) in enumerate(selected,1):
        inverse = metrics[c].inv()
        gram = []
        for left in basis:
            row = []
            for right in basis:
                pulled = dagger(left)*tensor_metrics[a,b]*right
                factor = (inverse*pulled).to_list()[0][0]
                assert pulled == metrics[c].scalarmul(factor)
                row.append(factor)
            gram.append(row)
        gram = _dm(gram,field)
        assert gram == dagger(gram)
        assert all(field.to_sympy(gram.extract(list(range(n)),list(range(n))).det()).is_positive is True
                   for n in range(1,len(basis)+1))
        metric = gram.inv().transpose()
        rows.append({"labels": [a,b,c], **(
            {"injections": [matrix_values(m) for m in basis], "coordinate_metric": matrix_values(metric)} if matrix else
            {"injection": matrix_values(basis[0]), "coordinate_metric": encode(metric.to_list()[0][0])})})
        observe("FUSION_METRICS",ordinal,len(selected))
    return {
        "indexing": "multiplicity@v2" if matrix else "scalar@v1",
        "tensor_basis_order": "left index first, right index fastest",
        "injection_convention": "J_ab^c: V_c -> V_a tensor V_b; stored left tree i = sum_j right tree j * F[i,j]",
        "metric_convention": ("J_i^dagger (H_a tensor H_b) J_j = Lambda[i,j] H_c; fusion coordinate metric G_ab^c = Lambda^{-T}"
                              if matrix else "J^dagger (H_a tensor H_b) J = lambda H_c; fusion coordinate metric G_ab^c = 1/lambda"),
        "object_gram_matrices": {a: matrix_values(metrics[a]) for a in labels},
        "channels": sorted(rows,key=lambda row: row["labels"]),
        "scope": "Complete supplied splitting and positive coordinate-metric candidates, including unit channels; "
                 "exact F/R isometry verification is separate. No ribbon, physical-action or TQFT verdict.",
    }


def _graded_character(module):
    """All graded traces, including grades outside the acting subgroup."""
    row = {}
    for x, matrix in module["actions"].items():
        for (i,j), value in matrix.to_dok().items():
            if i == j:
                key = (module["grades"][i],x)
                row[key] = row.get(key,matrix.domain.zero) + value
    return {key:value for key,value in row.items() if value}


def _double_fusion(group, field, modules, dimensions, observe, twist=None):
    """Complete fusion of checked equivariant graded modules by exact traces."""
    labels=tuple(modules)
    characters={a:_graded_character(module) for a,module in modules.items()}
    # Exact traces of inverse actions give the graded Hom-projector trace.
    # This needs neither a unitary matrix gauge nor numerical conjugation.
    inverse_characters={a:{(g,_inverse(x)):v for (g,x),v in row.items()} for a,row in characters.items()}
    if twist is not None:
        inverse_characters={a:{(g,x):v/twist["theta"](g,x,_inverse(x))
                      for (g,x),v in row.items()} for a,row in inverse_characters.items()}
    def inner(left,right):
        return sum((v*right.get(key,field.zero) for key,v in left.items()),field.zero)/field(len(group))
    for a,b in product(labels,repeat=2):
        assert inner(characters[a],inverse_characters[b])==field(int(a==b))
    fusion={}
    observe("CHARACTER_PRODUCTS",0,len(labels)**2)
    for ordinal,(a,b) in enumerate(product(labels,repeat=2),1):
        tensor={}
        for (g,x),v in characters[a].items():
            for (h,y),w in characters[b].items():
                if x==y:
                    key=(_compose(g,h),x)
                    factor = field.one if twist is None else twist["gamma"](x,g,h)
                    tensor[key]=tensor.get(key,field.zero)+v*w*factor
        for c in labels:
            value=field.to_sympy(inner(tensor,inverse_characters[c]))
            assert value.is_Integer and value>=0
            fusion[a,b,c]=int(value)
        assert sum(fusion[a,b,c]*dimensions[c] for c in labels)==dimensions[a]*dimensions[b]
        if b==labels[-1]:
            observe("CHARACTER_PRODUCTS",ordinal,len(labels)**2)
    return fusion


def quantum_double_fusion(*, group="S3", cyclic_cocycle=0, stage_observer=None):
    """Full dense N by exact character inner products; no F/R bases needed."""
    observe = _observation(stage_observer)
    source,twist = _cyclic_double_twist(_double_modules(group),group,cyclic_cocycle,observe)
    return _double_fusion(*source,observe,twist)


def _orthonormal_fusion_basis(spec, data, observe):
    """Normalize this constructor's scalar injections and F/R in place.

    G=1/lambda and J'=sqrt(G) J give G'=1. In the stored row convention,
    F'=u_left F/u_right and R'_ab^c=u_ab^c R_ab^c/u_ba^c.
    Values before normalization are rational or in Q(sqrt(-3)); expand those
    exact quadratic expressions, not a new general RootOf compositum.
    """
    decoded, encoded = {}, {}
    def value(raw):
        token = CI.canonical_json(raw)
        if token not in decoded:
            decoded[token] = S.expand_complex(ALGEBRAIC.decode(raw))
        return decoded[token]
    def scale(raw, factor):
        coefficient = S.expand(value(raw)*factor)
        if coefficient not in encoded:
            encoded[coefficient] = ALGEBRAIC.serialize(coefficient)
        return deepcopy(encoded[coefficient])
    rows = data["fusion_basis"]["channels"]
    gauge = {tuple(row["labels"]): S.sqrt(value(row["coordinate_metric"])) for row in rows}
    assert len(gauge) == len(rows) == len(spec["N"])
    assert set(gauge) == {tuple(row[:3]) for row in spec["N"]}
    assert all(u.is_positive is True for u in gauge.values())
    assert all(u == 1 for (a,b,c),u in gauge.items() if spec["unit"] in (a,b))
    total = len(spec["F"])+len(spec["R"])+len(rows)
    observe("ORTHONORMAL_FUSION_BASIS", 0, total)
    for key, raw in spec["F"].items():
        a,b,c,d,e,f = key.split("|")
        spec["F"][key] = scale(raw, S.simplify(gauge[a,b,e]*gauge[e,c,d]/(gauge[b,c,f]*gauge[a,f,d])))
    for key, raw in spec["R"].items():
        a,b,c = key.split("|")
        spec["R"][key] = scale(raw, S.simplify(gauge[a,b,c]/gauge[b,a,c]))
    for row in rows:
        u = gauge[tuple(row["labels"])]
        row["injection"] = [[scale(v,u) for v in r] for r in row["injection"]]
        row["coordinate_metric"] = {"rat": [1,1]}
    spec["cat"] = "orthonormal-" + spec["cat"]
    observe("ORTHONORMAL_FUSION_BASIS", total, total)


def quantum_double(simple_labels=None, *, group="S3", stage_observer=None, with_construction_data=False,
                   orthonormal=False, cyclic_cocycle=0):
    """Complete selected S3/A4/S4 doubles and C2/C3 controls in one module path.

    At cocycle zero S3 retains its gauge and optional scalar normalization; A4 uses
    the raw multiplicity-bearing splitting gauge over Q(sqrt(-3)); its full
    positive matrix metric is supplied, without a physical/TQFT verdict.
    Nonzero cyclic inflation changes actions, tensor action and associator.
    Its projective modules are not the ordinary representation-data contract.
    """
    if type(orthonormal) is not bool:
        raise ValueError("orthonormal must select an explicit Boolean basis choice")
    if orthonormal and group != "S3":
        raise ValueError("normalized fusion basis is qualified only for the S3 double")
    observe = _observation(stage_observer)
    source,twist = _cyclic_double_twist(_double_modules(group),group,cyclic_cocycle,observe)
    return _complete_double(source, group, observe, simple_labels=simple_labels, twist=twist,
                            orthonormal=orthonormal, with_construction_data=with_construction_data)


def _complete_double(source, group, observe, *, simple_labels=None, twist=None,
                     orthonormal=False, with_construction_data=False, with_splitting_basis=False):
    """One recoupling owner for direct and quotient-induced constructions."""
    if twist is not None and (orthonormal or with_construction_data):
        raise ValueError("twisted module/metric export is not the ordinary representation-data contract")
    if with_splitting_basis and (orthonormal or with_construction_data):
        raise ValueError("select splitting coordinates or the ordinary module/metric export")
    elements,field,modules,dimensions = source
    labels,dimensions,injections,fusion,field,modules = _double_intertwiners(source,observe,twist,simple_labels)
    observe("CYCLIC_MODULES",0,len(labels))
    for a in labels:
        # Dualize the exact row-span proof. It applies to any operator family,
        # including projective actions: only cyclicity and intertwining enter.
        # The checked DPR associator transports left trees to the right action.
        _assert_cyclic_covector([m.transpose() for m in modules[a]["actions"].values()])
    observe("CYCLIC_MODULES",len(labels),len(labels))
    def braid(a,b):
        da,db = dimensions[a],dimensions[b]
        rows = [[field.zero for _ in range(da*db)] for _ in range(da*db)]
        # On v_g tensor w, the canonical double braiding is (g.w) tensor v_g.
        for i,j in product(range(da),range(db)):
            action = modules[b]["actions"][modules[a]["grades"][i]].to_list()
            for k in range(db):
                rows[k*da+i][i*db+j] = action[k][j]
        return _dm(rows,field)
    associator = None
    if twist is not None:
        def associator(a,b,c):
            values = [twist["associator"](g,h,k)
                      for g in modules[a]["grades"] for h in modules[b]["grades"] for k in modules[c]["grades"]]
            return DM.diag(values,field)
    spec = _complete(labels,dimensions,injections,fusion,field,braid,
                     "D-%s-rank-%d"%(group,len(labels)),
                     "exact-Reynolds-splitting-basis" if twist is None else twist["name"]+"-splitting-basis",
                     observe,associator=associator,cyclic_evaluation=True)
    if with_splitting_basis:
        encoded = {}
        def encode(value):
            if value not in encoded:
                encoded[value] = ALGEBRAIC.serialize(value,field=field)
            return deepcopy(encoded[value])
        data = {"simple_modules":[dict(label=a,vector_space_dimension=dimensions[a]) for a in labels],
                "fusion_basis":{"indexing":"multiplicity@v2", "channels":[
                    {"labels":list(key), "injections":[[[encode(v) for v in row] for row in m.to_list()]
                                                       for m in values]}
                    for key,values in injections.items()]}}
        if twist is not None:
            if "coordinates" in twist:
                G,q,w,*_ = twist["coordinates"]
                alpha = lambda g,h,k:twist["phase"](-3*w(g,h,k))
            else:
                G,q,alpha = elements,lambda g:g,twist["associator"]
            data["graded_associator"] = {
                "unit":G.index(tuple(range(len(G[0])))),
                "multiplication_table":[[G.index(_compose(g,h)) for h in G] for g in G],
                "object_grades":{a:[G.index(q(g)) for g in modules[a]["grades"]] for a in labels},
                "values":[[[encode(alpha(g,h,k)) for k in G] for h in G] for g in G]}
        return spec,data
    if with_construction_data or orthonormal:
        selected = {a: modules[a] for a in labels}
        data = _representation_construction_data(
            "untwisted-double", (elements,field,selected,dimensions))
        metrics = {a: _eye(dimensions[a],field) for a in labels}
        if group == "S3" and "C" in labels:
            # Euclidean metric induced by the recorded basis e_0-e_2, e_1-e_2.
            metrics["C"] = _dm([[field(2),field(1)],[field(1),field(2)]],field)
        if group == "S4":
            # The electric sum-zero permutation bases are not orthonormal.
            # The remaining induced modules use orthonormal centralizer bases.
            for a in ("0:C","0:D","0:E"):
                if a in labels:
                    metrics[a] = _dm([[field(1+int(i == j)) for j in range(dimensions[a])]
                                      for i in range(dimensions[a])],field)
        data["fusion_basis"] = _fusion_basis_data(
            labels, injections, metrics, field, observe)
        if orthonormal:
            _orthonormal_fusion_basis(spec, data, observe)
        return (spec, data) if with_construction_data else spec
    return spec


def a4_quotient_action(section):
    """The chosen split C2 section determines, rather than guesses, its action."""
    if (type(section) is not list or len(section) != 4 or
            any(type(x) is not int for x in section) or sorted(section) != list(range(4)) or
            sum(i != x for i,x in enumerate(section)) != 2):
        raise ValueError("A4-in-S4 gauging requires a transposition section on 0,1,2,3")
    s = tuple(section)
    subgroup = tuple(g for g in permutations(range(4))
                     if sum(g[i]>g[j] for i in range(4) for j in range(i+1,4)) % 2 == 0)
    return {g:_conjugate(s,g) for g in subgroup}


def _a4_quotient_lineage(parent_source, output_source, section, observe, *, twist=None):
    """Exact split relative-center and equivariantization coordinates.

    Gelaki--Naidu--Nikshych, arXiv:0905.3117v1, Definition 2.10,
    Theorems 3.3/3.5: H-equivariant E-graded vector spaces for H=A4, E=S4.
    At nonzero cocycle, dephasing gives the checked tensorator/associator and
    crossed braiding below. No intermediate tensor database is constructed.
    The final complete N/F/R is checked separately.
    """
    # scientific-ref: Gelaki_Naidu_Nikshych_relative_center@arxiv_0905_3117v1
    H,K,parent,_ = parent_source
    E,L,output,output_dimensions = output_source
    e,s = tuple(range(4)),tuple(section)
    action = a4_quotient_action(section)
    sections = (e,s)
    parity = {g:int(g not in H) for g in E}
    assert set(action) == set(H) and set(action.values()) == set(H)
    assert _compose(s,s) == e
    assert all(parity[_compose(g,h)] == (parity[g]+parity[h]) % 2 for g,h in product(E,repeat=2))
    assert all(_conjugate(g,h) in H for g in E for h in H)
    relative = dict(parent)
    parent_transport = {}
    if twist is not None:
        G,q,w,lam,theta,gamma = twist["coordinates"]
        phase = twist["phase"]
        C = {G[0]:0,(1,2,0):1,(2,0,1):2}
        assert all(q(h) in C for h in H)
        # Exact equality with the original cyclic parent, before any change of
        # simple labels or basis. The restricted DPR transgressions also agree.
        for g,h,k in product(H,repeat=3):
            exponent = C[q(g)]*((C[q(h)]+C[q(k)])//3)
            assert w(q(g),q(h),q(k)) == theta(q(g),q(h),q(k)) == gamma(q(g),q(h),q(k)) == exponent % 3
        _check_quotient_crossing(twist["coordinates"],q(s))
        _,K,relative,_ = _rephase_modules(parent_source,L,
            lambda g,x:phase(lam(q(g),q(x))-C[q(g)]*C[q(x)]))
        # Bind the neutral component to the already matched original parent
        # through actual grade-preserving invertible module maps, not names.
        original = {a:dict(grades=m["grades"],actions={x:v.convert_to(K) for x,v in m["actions"].items()})
                    for a,m in parent.items()}
        assert all(original["0:1p"]["actions"][h] == _dm([[phase(3*C[q(h)])]],K) for h in H)
        characters = {a:_graded_character(m) for a,m in original.items()}
        encoded = {}
        def encode(value):
            if value not in encoded:
                encoded[value] = ALGEBRAIC.serialize(value,field=K)
            return deepcopy(encoded[value])
        for a,m in relative.items():
            matches = [b for b in original if _graded_character(m) == characters[b]]
            assert len(matches) == 1
            b, = matches
            target = original[b]
            witness, = _reynolds_basis(list(target["actions"].values()),list(m["actions"].values()),
                [H.index(_inverse(h)) for h in H],1,projections=False,
                inverse_actions=[target["actions"][h].inv() for h in H],
                seeds=((i,j) for i,g in enumerate(target["grades"]) for j,h in enumerate(m["grades"]) if g == h))
            assert witness.rank() == len(m["grades"]) == len(target["grades"])
            assert all(target["actions"][h]*witness == witness*m["actions"][h] for h in H)
            assert all(target["grades"][i] == m["grades"][j] for i,j in witness.to_dok())
            parent_transport[a] = {"parent_label":b,"matrix":[[encode(v) for v in row]
                                                            for row in witness.to_list()]}
        assert {row["parent_label"] for row in parent_transport.values()} == set(parent)
        assert parent_transport[next(iter(parent))]["parent_label"] == next(iter(parent))
    unseen = set(E)-set(H)
    while unseen:
        g = min(unseen)
        orbit = {_conjugate(h,g) for h in H}
        centralizer = [h for h in H if _compose(h,g) == _compose(g,h)]
        assert orbit <= unseen and len(orbit) == 6 and len(centralizer) == 2
        unseen.difference_update(orbit)
        for sign in (1,-1):
            name = "defect-%s-%+d" % ("".join(map(str,g)),sign)
            relative[name] = _induced_graded_module(
                H,K,g,lambda h,sign=sign:_dm([[K.one if h == e else K(sign)]],K))
            if twist is not None:
                relative[name] = _rephase_modules((H,K,{name:relative[name]},{name:6}),K,
                    lambda g,x:phase(lam(q(g),q(x))))[2][name]
    dimensions = {a:len(m["grades"]) for a,m in relative.items()}
    assert len(relative) == 18 and sum(d*d for d in dimensions.values()) == 288
    for module in relative.values():
        rho = module["actions"]
        assert all(rho[x]*rho[y] == (rho[_compose(x,y)] if twist is None else
            DM.diag([twist["theta"](g,x,y) for g in module["grades"]],K)*rho[_compose(x,y)])
            for x,y in product(H,repeat=2))
        assert all(module["grades"][i] == _conjugate(x,module["grades"][j])
                   for x in H for i,j in rho[x].to_dok())
        assert len({parity[g] for g in module["grades"]}) == 1
    fusion = _double_fusion(H,K,relative,dimensions,observe,twist)
    characters = {a:_graded_character(m) for a,m in relative.items()}
    permutation = {}
    inverses = [H.index(_inverse(h)) for h in H]
    for a,module in relative.items():
        twisted = dict(grades=tuple(_conjugate(s,g) for g in module["grades"]),
                       actions={h:module["actions"][action[h]] for h in H})
        if twist is not None:
            twisted["actions"] = {h:DM.from_dok({(i,j):v*phase(
                lam(q(_conjugate(s,module["grades"][i])),q(h))-lam(q(module["grades"][i]),q(action[h])))
                for (i,j),v in m.to_dok().items()},m.shape,K) for h,m in twisted["actions"].items()}
        matches = [b for b in relative if _graded_character(twisted) == characters[b]]
        assert len(matches) == 1
        b, = matches
        target = relative[b]
        witness, = _reynolds_basis(list(target["actions"].values()),list(twisted["actions"].values()),
            inverses,1,projections=False,seeds=((i,j) for i,g in enumerate(target["grades"])
                                              for j,h in enumerate(twisted["grades"]) if g == h),
            inverse_actions=None if twist is None else [target["actions"][h].inv() for h in H])
        assert witness.rank() == dimensions[a] == dimensions[b]
        assert all(target["actions"][h]*witness == witness*twisted["actions"][h] for h in H)
        assert all(target["grades"][i] == twisted["grades"][j] for i,j in witness.to_dok())
        permutation[a] = b
    assert all(permutation[permutation[a]] == a for a in relative)
    assert all(fusion[a,b,c] == fusion[permutation[a],permutation[b],permutation[c]]
               for a,b,c in product(relative,repeat=3))
    # c(x_g tensor y)=rho_Y(k_g)y tensor x_g in T_q(Y) tensor X,
    # k_g=s_q^-1 g. Exhaust grading, H-linearity, equivariance and both
    # crossed-hexagon action words; in the twisted case the finite coefficient
    # equations above supply the tensorator/associator/braiding factors.
    k = {g:_compose(_inverse(sections[parity[g]]),g) for g in E}
    assert all(h in H for h in k.values())
    for g,h in product(E,repeat=2):
        assert _compose(_conjugate(sections[parity[g]],_conjugate(k[g],h)),g) == _compose(g,h)
        assert k[_compose(g,h)] == _compose(_conjugate(_inverse(sections[parity[h]]),k[g]),k[h])
    assert all(_compose(k[_conjugate(x,g)],x) == _compose(_conjugate(sections[parity[g]],x),k[g])
               for x,g in product(H,E))
    assert all(k[_conjugate(t,g)] == _conjugate(t,k[g]) for t in sections for g in E)
    restriction = {}
    inverse_characters = {a:{(g,_inverse(x)):v if twist is None else v/twist["theta"](g,_inverse(x),x)
                            for (g,x),v in row.items()} for a,row in characters.items()}
    for a,module in output.items():
        rho = module["actions"]
        u = rho[s]
        if twist is not None:
            u = DM.from_dok({(i,j):v/phase(lam(q(module["grades"][i]),q(s)))
                            for (i,j),v in u.to_dok().items()},u.shape,L)
        assert u*u == _eye(output_dimensions[a],L)
        for h in H:
            transformed = rho[action[h]]
            if twist is not None:
                transformed = DM.from_dok({(i,j):v*phase(lam(q(_conjugate(s,module["grades"][i])),q(h))-
                    lam(q(module["grades"][i]),q(action[h]))) for (i,j),v in transformed.to_dok().items()},transformed.shape,L)
            assert rho[h]*u == u*transformed
        for g in E:
            t = sections[parity[g]]
            operator = _eye(output_dimensions[a],L) if t == e else u
            factor = _eye(output_dimensions[a],L) if twist is None else DM.diag([
                phase(lam(q(h),q(t))-3*theta(q(h),q(t),q(k[g]))) for h in module["grades"]],L)
            assert factor*operator*rho[k[g]] == rho[g]
        character = _graded_character(dict(grades=module["grades"],actions={h:rho[h] for h in H}))
        character = {key:K.from_sympy(L.to_sympy(v)) for key,v in character.items()}
        row = {}
        for b in relative:
            value = K.to_sympy(sum((v*inverse_characters[b].get((g,x),K.zero)
                                    for (g,x),v in character.items()),K.zero)/K(len(H)))
            assert value.is_Integer and value >= 0
            if value:
                row[b] = int(value)
        assert all(v == 1 for v in row.values()) and len(row) in (1,2)
        assert {permutation[b] for b in row} == set(row)
        assert sum(v*dimensions[b] for b,v in row.items()) == output_dimensions[a]
        restriction[a] = row
    assert all(sum(a in row for row in restriction.values()) == (2 if permutation[a] == a else 1)
               for a in relative)
    observe("QUOTIENT_LINEAGE",len(output),len(output))
    return {"extension": "A4 normal in S4; parity quotient C2; " + ("untwisted" if twist is None else "selected nonzero quotient cocycle"),
            "section": [list(e),list(s)], "subgroup_elements": [list(h) for h in H],
            "nontrivial_action": [list(action[h]) for h in H],
            "relative_simple_dimensions": dimensions,
            "relative_degrees": {a:parity[m["grades"][0]] for a,m in relative.items()},
            "relative_N": [[a,b,c,n] for (a,b,c),n in fusion.items() if n],
            "relative_simple_action": permutation, "equivariant_restriction": restriction,
            "tensor_rule": "grade multiplication, diagonal H-action, identity vector-space associator",
            "crossed_braiding": "x_g tensor y -> rho_Y(s_q^-1 g)y tensor x_g in T_q(Y) tensor X",
            "equivariant_structure": "u_q=rho_E(s_q); u_q rho_H(s_q^-1 g)=rho_E(g)",
            **({"neutral_to_parent":parent_transport,
                "quotient_elements":[list(g) for g in G],
                "omega_mod3":[[[w(g,h,k) for k in G] for h in G] for g in G],
                "dephasing_mod9":[[lam(g,x) for x in G] for g in G],
                "tensor_rule":"In dephased coordinates rho^0, tensor action has phase mu_x(g,h)=3*gamma_x(g,h)+lambda_g(x)+lambda_h(x)-lambda_gh(x) mod9; associator=-3*omega mod9. J_s(g,h)=mu_s(sgs^-1,shs^-1).",
                "crossed_braiding":"In dephased coordinates: zeta9^lambda_(ghg^-1)(g) rho_Y^0(s_q^-1 g)y_h tensor x_g in T_q(Y) tensor X.",
                "equivariant_structure":"u_q=rho_E^0(s_q); checked phased reconstruction gives the actual projective rho_E(g), hence the complete output braiding."} if twist is not None else {}),
            "scope": "Checked finite-module construction lineage in the supplied parent gauge; not a standalone G-crossed tensor proof, identity, physical symmetry or novelty verdict."}


def a4_quotient_gauging(parent, section, *, cyclic_cocycle=0, stage_observer=None):
    """Gauge the selected split C2 action on original-gauge D^omega(A4).

    A different valid parent gauge is outside this scoped operation, not a
    refuted category. The supplied complete tables must bind before the larger
    output is constructed. No name, hash or stored Boolean stands in for them.
    """
    a4_quotient_action(section)
    if type(cyclic_cocycle) is not int or cyclic_cocycle not in (0,1):
        raise ValueError("only the untwisted and selected power-one parent operations are supported")
    observe = _observation(stage_observer)
    observe("GAUGING_PARENT",0,1)
    parent_source,parent_twist = _cyclic_double_twist(_double_modules("A4"),"A4",cyclic_cocycle,observe)
    expected = _complete_double(parent_source,"A4",observe,twist=parent_twist)
    if (any(parent.get(key) != expected[key] for key in ("labels","unit","indexing","F","R")) or
            CONTRACT.fusion_coefficients(parent["labels"], parent.get("N")) !=
            {(a, b, c): n for a, b, c, n in expected["N"] if n}):
        raise ValueError("parent outside the exact original-gauge D(A4) domain is unsupported")
    observe("GAUGING_PARENT",1,1)
    source = _double_modules("S4")
    twist = None
    if cyclic_cocycle:
        source,twist = _s4_quotient_twist(source,observe)
    observe("QUOTIENT_LINEAGE",0,len(source[2]))
    lineage = _a4_quotient_lineage(parent_source,source,section,observe,twist=twist)
    spec,data = _complete_double(source,"S4",observe,twist=twist,
        with_construction_data=not cyclic_cocycle,with_splitting_basis=bool(cyclic_cocycle))
    return spec,data,lineage


def a4_cocycle(x, y, z):
    """Strictly Z3-invariant normalized nontrivial V4 3-cocycle, values +/-1."""
    def theta(a, b):
        return int((a,b) in (((0,1),(1,1)), ((1,1),(1,0)), ((1,1),(0,1))))
    xy, yz = tuple(a^b for a,b in zip(x,y)), tuple(a^b for a,b in zip(y,z))
    exponent = (x[0]*y[0]*z[0] + x[1]*y[1]*z[1] + x[1]*y[0]*z[0] +
                theta(y,z) + theta(xy,z) + theta(x,yz) + theta(x,y))
    return (-1)**exponent


def _a4_modules(*, field=None):
    labels = ("1","1p","1pp","3")
    dimensions = dict(zip(labels, (1,1,1,3)))
    field = S.QQ.algebraic_field(S.I, S.sqrt(3)) if field is None else field
    def matrix(rows):
        return _dm([[field.from_sympy(S.sympify(x)) for x in row] for row in rows], field)
    omega = (-1+S.I*S.sqrt(3))/2
    generators = {a:(matrix([[omega**i]]), _eye(1,field)) for i,a in enumerate(labels[:3])}
    generators["3"] = (matrix([[0,0,1],[1,0,0],[0,1,0]]), matrix([[1,0,0],[0,-1,0],[0,0,-1]]))
    def key(m):
        return tuple(x for row in m.to_list() for x in row)
    # One faithful representation enumerates synchronized words for every irrep.
    words, matrices = [()], [_eye(3,field)]
    seen = {key(matrices[0])}
    for word, m in zip(words, matrices):
        for g, gen in enumerate(generators["3"]):
            value = m*gen
            if key(value) not in seen:
                seen.add(key(value))
                words.append(word+(g,))
                matrices.append(value)
    assert len(words) == 12
    position = {key(m):i for i,m in enumerate(matrices)}
    multiplication = [[position[key(x*y)] for y in matrices] for x in matrices]
    inverses = [position[key(m.transpose())] for m in matrices]
    images = {}
    for a in labels:
        images[a] = []
        for word in words:
            m = _eye(dimensions[a],field)
            for g in word:
                m = m*generators[a][g]
            images[a].append(m)
        assert all(images[a][i]*images[a][j] == images[a][multiplication[i][j]]
                   for i,j in product(range(len(words)),repeat=2))
    return labels,dimensions,images,inverses,field


def _group_intertwiners(labels, dimensions, images, inverses, field, observe, *, normalize,
                        tensor_images=None):
    """Complete Reynolds projection bases for already checked finite-group modules.

    Use inverse action, not an adjoint: rational coordinates need not be unitary.
    Character orthogonality and the dimension census prove the Hom denominator.
    Normalization selects the established A4 gauge; rational first-pivot bases
    avoid square-root extensions for the S4 construction.
    Coherent tensor images use their actual characters, not irrep products.
    """
    zero = field.zero
    order = len(inverses)
    assert sum(d*d for d in dimensions.values()) == order
    assert all(len(images[a]) == order and images[a][i]*images[a][inverses[i]] == _eye(dimensions[a],field)
               for a in labels for i in range(order))
    conjugates = {}
    def inner(a, b):
        def conjugate(x):
            if x not in conjugates:
                conjugates[x] = field.from_sympy(S.conjugate(field.to_sympy(x)))
            return conjugates[x]
        return sum((x*conjugate(y) for ar,br in zip(a.to_list(),b.to_list())
                    for x,y in zip(ar,br)), zero)
    characters = {a:[sum((m.to_list()[i][i] for i in range(dimensions[a])),zero)
                     for m in images[a]] for a in labels}
    assert all(sum((characters[a][i]*characters[b][inverses[i]] for i in range(order)),zero)
               == field(order*int(a == b)) for a,b in product(labels,repeat=2))
    fusion, maps = {}, {}
    observe("INTERTWINERS",0,len(labels)**2)
    for ordinal,(a,b) in enumerate(product(labels,repeat=2),1):
        da,db = dimensions[a],dimensions[b]
        tensor_maps = ([_kron(x,y) for x,y in zip(images[a],images[b])]
                       if tensor_images is None else tensor_images[a,b])
        tensor = [m.to_list() for m in tensor_maps]
        tensor_characters = ([characters[a][i]*characters[b][i] for i in range(order)]
                             if tensor_images is None else
                             [sum((m[i][i] for i in range(da*db)),zero) for m in tensor])
        for c in labels:
            dc = dimensions[c]
            value = sum((tensor_characters[i]*characters[c][inverses[i]]
                         for i in range(order)),zero)/field(order)
            n = field.to_sympy(value)
            assert n.is_Integer and n >= 0
            fusion[a,b,c] = n = int(n)
            if not n:
                continue
            if a == labels[0] or b == labels[0]:
                assert c == (b if a == labels[0] else a) and da*db == dc and n == 1
                maps[a,b,c] = [_eye(dc,field)]
                continue
            basis = _reynolds_basis(images[c],tensor_maps,inverses,n,
                                    projections=True,inner=inner if normalize else None)
            assert all(t*gab == gc*t for t in basis for gab,gc in zip(tensor_maps,images[c]))
            maps[a,b,c] = basis
        whole = DM.vstack(*(t for c in labels for t in maps.get((a,b,c),[])))
        assert whole.shape == (da*db,da*db) and whole.det() != zero
        if b == labels[-1]:
            observe("INTERTWINERS",ordinal,len(labels)**2)
    return maps,fusion


def alternating_four(*, twisted=False, bicharacter=None, stage_observer=None):
    """Complete exact A4-ring presentation in its fixed projection gauge.

    Ordinary output has the symmetric tensor-factor flip by default. Four
    Z3-invariant sign bicharacters are supported; they are construction inputs,
    not four category identities or a complete braiding classification.
    The nontrivial V4 twist emits N/F only, with no braiding assertion.
    This bounded matrix constructor does not widen a scalar search profile.
    """
    if type(twisted) is not bool or (twisted and bicharacter is not None):
        raise ValueError("the selected V4 twist constructs fusion-only data")
    bits = (0,0,0,0) if bicharacter is None else bicharacter
    if (not isinstance(bits,(tuple,list)) or len(bits) != 4 or
            any(type(v) is not int or v not in (0,1) for v in bits)):
        raise ValueError("A4 bicharacter needs four integer bits")
    v4 = ((0,0),(1,0),(0,1),(1,1))
    weights = {"1":((0,0),),"1p":((0,0),),"1pp":((0,0),),"3":v4[1:]}
    def sign(x,y):
        return (-1)**sum(bits[2*i+j]*x[i]*y[j] for i,j in product(range(2),repeat=2))
    def action(x):
        return (x[1],x[0]^x[1])
    if not all(sign(action(x),action(y)) == sign(x,y) for x,y in product(v4,repeat=2)):
        raise ValueError("A4 bicharacter is not Z3 invariant")
    observe = _observation(stage_observer)
    labels,dimensions,images,inverses,field = _a4_modules()
    maps,fusion = _group_intertwiners(labels,dimensions,images,inverses,field,observe,normalize=True)
    assert len(maps) == 19 and fusion["3","3","3"] == 2
    def associator(a,b,c):
        diagonal = [a4_cocycle(x,y,z) for x in weights[a] for y in weights[b] for z in weights[c]]
        return _dm([[field(v) if i == j else field.zero for j in range(len(diagonal))]
                    for i,v in enumerate(diagonal)],field)
    def braid(a,b):
        da,db = dimensions[a],dimensions[b]
        rows = [[field.zero for _ in range(da*db)] for _ in range(da*db)]
        for i,j in product(range(da),range(db)):
            rows[j*da+i][i*db+j] = field(sign(weights[a][i],weights[b][j]))
        return _dm(rows,field)
    ring = "A4_NEARGROUP" if twisted else "A4_REP"
    cat = ("nontrivial_v4_3cocycle_control" if twisted else
           "control" if bicharacter is None else "b"+"".join(map(str,bits)))
    return _complete(labels,dimensions,maps,fusion,field,None if twisted else braid,
                     ring,cat,observe,projections=True,associator=associator if twisted else None)


def _s4_modules(field, *, coherent=False):
    """The same exact S4 irreps serve representation and graded-module constructions."""
    labels = ("A","B","C","D","E")
    dimensions = dict(zip(labels,(1,1,2,3,3)))
    group = tuple(permutations(range(4)))
    position = {p:i for i,p in enumerate(group)}
    def matrix(rows):
        return _dm([[field(v) for v in row] for row in rows],field)
    if coherent:
        # V4 eigenvectors in the original sum-zero coordinates. This keeps
        # all group representations explicit while diagonalizing their weights.
        change = matrix([[1,1,1],[1,-1,-1],[-1,1,-1]])
        inverse_change = change.inv()
    def standard(p):
        # Invariant sum-zero subspace, basis e_i-e_last; rational, not unitary.
        n = len(p)-1
        columns = []
        for i in range(n):
            vector = [0]*(n+1)
            vector[p[i]] += 1
            vector[p[n]] -= 1
            columns.append(vector[:n])
        return matrix([[columns[j][i] for j in range(n)] for i in range(n)])
    partitions = tuple(frozenset((frozenset((0,j)),frozenset(set(range(4))-{0,j}))) for j in (1,2,3))
    images = {a:[] for a in labels}
    actions, signs = {}, {}
    for p in group:
        sign = (-1)**sum(p[i] > p[j] for i in range(4) for j in range(i+1,4))
        q = tuple(partitions.index(frozenset(frozenset(p[i] for i in block) for block in pair))
                  for pair in partitions)
        actions[p], signs[p] = q, sign
        images["A"].append(_eye(1,field))
        images["B"].append(matrix([[sign]]))
        images["C"].append(standard(q))
        representation = standard(p)
        images["D"].append(inverse_change*representation*change if coherent else representation)
        images["E"].append(images["D"][-1]*field(sign))
    multiplication = [[position[tuple(p[q[i]] for i in range(4))] for q in group] for p in group]
    inverses = [position[tuple(p.index(i) for i in range(4))] for p in group]
    return group,labels,dimensions,images,inverses,multiplication,actions,signs


def symmetric_four(*, construction="representation", stage_observer=None, with_construction_data=False):
    """Complete S4-ring representation or three-fermion equivariantization.

    The second construction changes tensor products and F, not merely R on
    Rep(S4). Both are untrusted full N/F/R proposals, not modular TQFTs or a
    census. The default preserves the original rational representation gauge.
    """
    if construction not in ("representation", "three-fermion-equivariantization"):
        raise ValueError("unsupported S4-ring construction")
    coherent = construction == "three-fermion-equivariantization"
    field = S.QQ.algebraic_field(S.I) if coherent else S.QQ
    group,labels,dimensions,images,inverses,multiplication,actions,signs = _s4_modules(field,coherent=coherent)
    assert all(images[a][i]*images[a][j] == images[a][multiplication[i][j]]
               for a in labels for i,j in product(range(len(group)),repeat=2))
    observe = _observation(stage_observer)
    tensor_images = None
    if coherent:
        # scientific-ref:Bruillard_Ortiz_S4_equivariantization@arxiv_1612_08769v2
        # Local exact proof: B is bilinear; J_g=i^(2B+delta 1_nonzero) for
        # odd g, and 1 for even g. Check all normalized cocycle, action and
        # braiding identities. They prove the tensor actions compose, without
        # repeating every large tensor-matrix multiplication in the constructor.
        points = ((0,0),(1,0),(0,1),(1,1))
        weights = {a:(points[0],)*dimensions[a] if a in labels[:3] else points[1:]
                   for a in labels}
        def xor(x,y):
            return tuple(a^b for a,b in zip(x,y))
        def bilinear(x,y):
            return (x[0]*y[0]+x[1]*y[0]+x[1]*y[1]) % 2
        def action(p,x):
            return x if x == points[0] else points[1+actions[p][points.index(x)-1]]
        assert len(set(actions.values())) == 6
        assert all(sum(q[i] == i for q in set(actions.values())) == 2 for i in range(3))
        assert all(action(p,xor(x,y)) == xor(action(p,x),action(p,y))
                   for p in group for x,y in product(points,repeat=2))
        assert all((bilinear(xor(x,y),z)-bilinear(x,z)-bilinear(y,z)) % 2 == 0 and
                   (bilinear(x,xor(y,z))-bilinear(x,y)-bilinear(x,z)) % 2 == 0
                   for x,y,z in product(points,repeat=3))
        assert all(images[a][ordinal].to_list()[i][j] == field.zero
                   for a in labels for ordinal,p in enumerate(group)
                   for i,y in enumerate(weights[a]) for j,x in enumerate(weights[a])
                   if action(p,x) != y)
        phase = {(p,x,y): (int(signs[p] == -1)*(2*bilinear(x,y)+int(x != points[0])+
                              int(y != points[0])-int(xor(x,y) != points[0]))) % 4
                 for p in group for x,y in product(points,repeat=2)}
        observe("TENSOR_ACTION",0,len(group))
        for ordinal,p in enumerate(group,1):
            assert all(phase[p,x,points[0]] == phase[p,points[0],x] == 0 for x in points)
            assert all((phase[p,x,y]+phase[p,xor(x,y),z]-phase[p,y,z]-phase[p,x,xor(y,z)]) % 4 == 0
                       for x,y,z in product(points,repeat=3))
            assert all((2*bilinear(action(p,x),action(p,y))-2*bilinear(x,y)-phase[p,x,y]+phase[p,y,x]) % 4 == 0
                       for x,y in product(points,repeat=2))
            assert all((phase[group[multiplication[ordinal-1][j]],x,y]-
                        phase[p,action(q,x),action(q,y)]-phase[q,x,y]) % 4 == 0
                       for j,q in enumerate(group) for x,y in product(points,repeat=2))
            observe("TENSOR_ACTION",ordinal,len(group))
        imaginary = field.from_sympy(S.I)
        tensor_images = {}
        for a,b in product(labels,repeat=2):
            tensors = []
            for ordinal,p in enumerate(group):
                entries = [imaginary**((-phase[p,x,y]) % 4) for x in weights[a] for y in weights[b]]
                diagonal = _dm([[v if i == j else field.zero for j in range(len(entries))]
                                for i,v in enumerate(entries)],field)
                tensors.append(_kron(images[a][ordinal],images[b][ordinal])*diagonal)
            tensor_images[a,b] = tensors
    maps,fusion = _group_intertwiners(labels,dimensions,images,inverses,field,observe,
                                     normalize=False,tensor_images=tensor_images)
    def braid(a,b):
        da,db = dimensions[a],dimensions[b]
        rows = [[field.zero]*(da*db) for _ in range(da*db)]
        for i,j in product(range(da),range(db)):
            rows[j*da+i][i*db+j] = field((-1)**bilinear(weights[a][i],weights[b][j])) if coherent else field.one
        return _dm(rows,field)
    spec = _complete(labels,dimensions,maps,fusion,field,braid,
                     "V4-S3-coherent-action" if coherent else "Rep-S4",
                     "first-pivot-projection" if coherent else "rational-Reynolds-projection-basis",
                     observe,projections=True)
    if not with_construction_data:
        return spec
    # Only ordinary Rep(S4) has this tensor-product interpretation. Reusing
    # its fusion ring for the coherent construction would mislabel the action.
    data = None if coherent else _representation_construction_data(
        "s4-representation", (group, field, {
            a: {"actions": dict(zip(group, images[a]))} for a in labels}, dimensions))
    # These maps are projections. Do not relabel them as the previously
    # qualified injection/metric convention or invent a fusion_basis field.
    if data is not None:
        data["scope"] = (
            "Recorded ordinary S4 modules in the constructor's rational projection gauge; "
            "no injection/fusion metric, categorical action, physical symmetry or TQFT qualification.")
    return spec, data


def _a4_generator_modules(parameter):
    if parameter is not None:
        raise ValueError("A4 has no integer family parameter")
    root = (-1+S.sqrt(3)*S.I)/2
    field = S.QQ.algebraic_field(root)
    labels = ["1","1p","1pp","3"]
    raw = {a:[[[root**j]],[[1]]] for j,a in enumerate(labels[:3])}
    raw["3"] = [[[0,0,1],[1,0,0],[0,1,0]],[[1,0,0],[0,-1,0],[0,0,-1]]]
    images = {a:[_dm([[field.from_sympy(S.sympify(x)) for x in row] for row in rows],field)
                 for rows in raw[a]] for a in labels}
    dimensions = {a:images[a][0].shape[0] for a in labels}
    assert sum(d*d for d in dimensions.values()) == 12
    for a,(g,h) in images.items():
        identity = _eye(dimensions[a],field)
        assert g.pow(3) == h.pow(2) == (g*h).pow(3) == identity
    return labels,dimensions,images,field


def _charge_modules(kind,n):
    if kind == "affine":
        if type(n) is not int or n < 3 or any(n%d == 0 for d in range(2,isqrt(n)+1)):
            raise ValueError("affine parameter must be an odd prime")
        primitive = next(g for g in range(2,n) if len({pow(g,j,n) for j in range(n-1)}) == n-1)
        root = S.exp(2*S.pi*S.I/(n-1))
        field = S.QQ.algebraic_field(root)
        omega = field.from_sympy(root)
        labels = [f"x{j}" for j in range(n-1)]+["rho"]
        weights = {a:([0] if a != "rho" else list(range(1,n))) for a in labels}
        dimensions = {a:len(weights[a]) for a in labels}
        images = {a:[DM.from_dok({(0,0):omega**j},(1,1),field)] for j,a in enumerate(labels[:-1])}
        images["rho"] = [DM.from_dok({((x*pow(primitive,-1,n))%n-1,x-1):field.one
                                      for x in range(1,n)},(n-1,n-1),field)]
        # The omitted translation generator is diagonal in additive charge.
        # H sends x to x/g, so H T H^-1 = T^g. No zeta_n field extension
        # is needed: translation intertwining is exact charge equality below.
        assert sum(d*d for d in dimensions.values()) == n*(n-1)
        for a in labels:
            h = images[a][0]
            assert h.pow(n-1) == _eye(dimensions[a],field)
            assert all((primitive*weights[a][i]-weights[a][j])%n == 0 for i,j in h.to_dok())
        return labels,dimensions,images,field,weights,n
    if type(n) is not int or n < (3 if kind == 'dihedral' else 2):
        raise ValueError('invalid cyclic-normal-subgroup parameter')
    if kind=='dihedral':
        old,_,old_weights,old_reflections=_dihedral_modules(n)
        labels=(['1','e'] if n%2 else ['x00','x01','x10','x11'])
        labels += [f'r{j}' for j in range(1,(n+1)//2)]
        rename=dict(zip(old,labels))
        weights={rename[a]:list(old_weights[a]) for a in old}
        reflections={rename[a]:old_reflections[a].tolist() for a in old}
        rotation=n
        field=S.QQ
    else:
        labels=[f'x{j}' for j in range(4)]+[f'r{j}' for j in range(1,n)]
        weights={f'x{j}':[n*(j%2)] for j in range(4)}
        reflections={f'x{j}':[[S.I**j if n%2 else (-1)**(j//2)]] for j in range(4)}
        for j in range(1,n):
            weights[f'r{j}']=[j,2*n-j]
            reflections[f'r{j}']=[[0,(-1)**j],[1,0]]
        rotation=2*n
        field=S.QQ.algebraic_field(S.I) if n%2 else S.QQ
    dimensions={a:len(weights[a]) for a in labels}
    images={a:[_dm([[field.from_sympy(S.sympify(v)) for v in row] for row in reflections[a]],field)]
            for a in labels}
    assert sum(d*d for d in dimensions.values())==2*rotation
    for a in labels:
        matrix=images[a][0]
        square=_eye(dimensions[a],field) if kind=='dihedral' else _dm(
            [[field((-1)**w) if i==j else field.zero for j in range(dimensions[a])]
             for i,w in enumerate(weights[a])],field)
        assert matrix*matrix==square
        assert all(v==field.zero or (weights[a][i]+weights[a][j])%rotation==0
                   for i,row in enumerate(matrix.to_list()) for j,v in enumerate(row))
    # Exact Fourier sums on both normal-form cosets, proving the irrep denominator.
    for a,b in product(labels,repeat=2):
        rotations=sum(x==y for x in weights[a] for y in weights[b])
        reflection=sum((images[a][0].to_list()[i][i]*field.from_sympy(S.conjugate(
            field.to_sympy(images[b][0].to_list()[j][j])))
            for i,j in product(range(dimensions[a]),range(dimensions[b]))
            if weights[a][i]==weights[b][j]),field.zero)
        assert field(rotations)+reflection==field(2*int(a==b))
    return labels,dimensions,images,field,weights,rotation


def _generator_intertwiners(labels, dimensions, images, field, observe,
                            weights=None, rotation=None, *, column_major=True):
    # A monomial generator gives x_v = phase*x_u on each Hom coordinate.
    # Connected components have one free value, or are zero when a cycle
    # disagrees. This solves ALL generator equations without dense RREF.
    # Normalizing the last coordinate of each component to one preserves the
    # old RREF free-column convention in both retained variable orders.
    def monomial(matrix):
        entries = {j:(i,v) for (i,j),v in matrix.to_dok().items()}
        if (matrix.shape[0] != matrix.shape[1] or len(entries) != matrix.shape[0] or
                len(matrix.to_dok()) != len(entries) or len({i for i,_ in entries.values()}) != len(entries)):
            raise ValueError("selected representation generators must be invertible monomial matrices")
        return entries
    actions = {a:[monomial(g) for g in images[a]] for a in labels}
    maps,fusion={},{}
    observe('INTERTWINERS',0,len(labels)**2)
    for ordinal,(a,b) in enumerate(product(labels,repeat=2),1):
        da,db=dimensions[a],dimensions[b]
        m=da*db
        tensor=[_kron(g,h) for g,h in zip(images[a],images[b])]
        tensor_actions = [monomial(g) for g in tensor]
        tensor_weights=None if weights is None else [(x+y)%rotation for x in weights[a] for y in weights[b]]
        for c in labels:
            dc=dimensions[c]
            if a==labels[0] or b==labels[0]:
                basis=[_eye(dc,field)] if c==(b if a==labels[0] else a) else []
            else:
                # Primitive rotation eigenvalues agree exactly iff their charges agree.
                # Every excluded variable is forced to zero by the full rotation equation.
                coordinates=(product(range(dc),range(m)) if column_major else
                             ((j,i) for i,j in product(range(m),range(dc))))
                allowed=[i+j*m for j,i in coordinates
                         if weights is None or tensor_weights[i]==weights[c][j]]
                if not allowed:
                    fusion[a,b,c]=0
                    continue
                graph,forced_zero = {v:[] for v in allowed},set()
                for left,right in zip(tensor_actions,actions[c]):
                    for u in allowed:
                        j,i = divmod(u,m)
                        row,x = left[i]
                        col,y = right[j]
                        v,phase = row+col*m,x/y
                        if v not in graph:
                            forced_zero.add(u)
                        else:
                            graph[u].append((v,phase))
                            graph[v].append((u,field.one/phase))
                order = {v:i for i,v in enumerate(allowed)}
                visited,components = set(),[]
                for seed in allowed:
                    if seed in visited:
                        continue
                    values,pending,consistent = {seed:field.one},[seed],True
                    while pending:
                        u = pending.pop()
                        consistent = consistent and u not in forced_zero
                        for v,phase in graph[u]:
                            expected = values[u]*phase
                            if v not in values:
                                values[v] = expected
                                pending.append(v)
                            elif values[v] != expected:
                                consistent = False
                    visited.update(values)
                    if consistent:
                        anchor = max(values,key=order.__getitem__)
                        components.append((order[anchor],{v:x/values[anchor] for v,x in values.items()}))
                basis = [DM.from_dok({(v%m,v//m):x for v,x in entries.items()},(m,dc),field)
                         for _,entries in sorted(components)]
                assert weights is None or all(t.to_list()[i][j]==field.zero
                    for t in basis for i,j in product(range(m),range(dc))
                    if tensor_weights[i]!=weights[c][j])
            fusion[a,b,c]=len(basis)
            if basis:
                assert all(gab*t==t*gc for t in basis for gab,gc in zip(tensor,images[c]))
                maps[a,b,c]=basis
        whole=DM.hstack(*(t for c in labels for t in maps.get((a,b,c),[])))
        # Only nonsingularity is needed, not the determinant value. Exact
        # sparse elimination retains the zero/nonzero decision without dense
        # determinant work on the mostly disjoint intertwiner supports.
        assert whole.shape==(m,m) and whole.rank()==m
        if b==labels[-1]:observe('INTERTWINERS',ordinal,len(labels)**2)
    return maps,fusion


def _assert_cyclic_covector(actions):
    """Prove that the first coordinate generates the entire dual module.

    Local proof: for an intertwiner T with A T = T B, l T = 0 implies
    l word(A) T = l T word(B) = 0. If these rows span the dual, T = 0.
    Thus row evaluation is injective on Hom; no irreducibility or scalar
    endomorphism assumption, numerical rank, or sampled equation is needed.
    """
    size = actions[0].shape[0]
    columns = list(range(size))
    basis = [_eye(size, actions[0].domain).extract([0], columns)]
    for row in basis:
        for action in actions:
            image = row*action
            if DM.vstack(*basis, image).rank() > len(basis):
                basis.append(image)
        if len(basis) == size:
            return
    raise ValueError("the first covector does not generate the full dual module")


def group_representation(kind, parameter=None, *, name=None, stage_observer=None):
    """Complete N/F/R in the exact generator-derived inclusion/projection gauge.

    Supports dihedral n>=3, dicyclic n>=2, A4, and affine groups of odd prime
    degree. Rotation equations are eliminated by exact charge equality;
    every remaining Hom, F and R coordinate is constructed. This is an
    untrusted presentation, not a family census, verifier or TQFT declaration.
    Larger parameters still require their own cost/observability preflight.
    """
    if kind not in ("dihedral","dicyclic","a4","affine"):
        raise ValueError("unsupported representation family")
    if name is not None and (type(name) is not str or not name):
        raise ValueError("representation name must be a nonempty string")
    observe = _observation(stage_observer)
    weights=None
    if kind in ('dihedral','dicyclic','affine'):
        labels,dimensions,images,field,weights,rotation=_charge_modules(kind,parameter)
    else:labels,dimensions,images,field=_a4_generator_modules(parameter)
    if name is None:
        name = ("Rep(A4)" if kind == "a4" else
                f"Rep(Aff1(F{parameter}))" if kind == "affine" else
                f"Rep(Dic{parameter})" if kind == "dicyclic" else
                f"Rep(D{2*parameter})")
    maps,fusion=_generator_intertwiners(labels,dimensions,images,field,observe,weights,rotation if weights is not None else None)
    matrix=any(n>1 for n in fusion.values())
    if matrix:
        for a in labels:
            _assert_cyclic_covector(images[a])
        projections={}
        for a,b in product(labels,repeat=2):
            whole=DM.hstack(*(t for c in labels for t in maps.get((a,b,c),[])))
            inverse=whole.inv()
            assert whole*inverse==_eye(whole.shape[0],field)
            offset=0
            for c in labels:
                blocks=[]
                for _ in maps.get((a,b,c),[]):
                    blocks.append(inverse.extract(list(range(offset,offset+dimensions[c])),list(range(whole.shape[0]))))
                    offset+=dimensions[c]
                if blocks:projections[a,b,c]=blocks
            assert offset==whole.shape[0]
        maps=projections
    def braid(a,b):
        da,db=dimensions[a],dimensions[b]
        rows=[[field.zero]*(da*db) for _ in range(da*db)]
        for i,j in product(range(da),range(db)):rows[j*da+i][i*db+j]=field.one
        return _dm(rows,field)
    spec=_complete(labels,dimensions,maps,fusion,field,braid,name+'-fusion-ring',
        name+('-charge-orbit-CG-gauge' if kind == 'affine' else
              '-independent-exact-CG-gauge' if matrix else '-deterministic-CG-gauge'),observe,
        projections=matrix,cyclic_evaluation=matrix)
    spec['N'].sort()
    return spec


def main(argv=None):
    """Write one fresh untrusted representation spec; verification is separate."""
    import argparse
    import sys
    from pathlib import Path
    from autotqft.evidence import exact_json, files
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("kind", choices=("dihedral","dicyclic","a4","affine"))
    parser.add_argument("output")
    parser.add_argument("--parameter", type=int)
    parser.add_argument("--name")
    args = parser.parse_args(argv)
    def observe(phase, completed, total):
        print(f"representation {phase} {completed}/{total}", file=sys.stderr, flush=True)
    try:
        spec = group_representation(args.kind, args.parameter, name=args.name, stage_observer=observe)
    except ValueError as exc:
        parser.error(str(exc))
    files.write_bytes_new(Path(args.output), exact_json.canonical_bytes(spec))
    print(exact_json.canonical_json({part:len(spec[part]) for part in ("N","F","R")}))


if __name__ == "__main__":
    main()
