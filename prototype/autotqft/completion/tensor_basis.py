"""Exact construction and recoupling of finite-dimensional tensor splitting bases.

This mathematics is shared by constructors and the confined method helper.
It needs SymPy DomainMatrix and no repository imports. It returns candidate
F/R data, never a category verdict: the ordinary exact verifier remains
independent. Group/module laws and any cyclic-evaluation premise belong to
the caller; complete supplied tree equations are checked in the chosen domain.
"""

from itertools import product
from sympy import sqrt
from sympy.polys.matrices import DomainMatrix as DM


def kronecker(a, b):
    # The Kronecker coordinate map is injective: no summand or cancellation
    # is omitted when only structurally nonzero factor entries are visited.
    return DM.from_dok({(i*b.shape[0]+k, j*b.shape[1]+l): x*y
                       for (i,j),x in a.to_dok().items()
                       for (k,l),y in b.to_dok().items()},
                      (a.shape[0]*b.shape[0], a.shape[1]*b.shape[1]), a.domain)


def column(matrix):
    return DM.from_dok({(i*matrix.shape[1]+j, 0): value
                       for (i,j),value in matrix.to_dok().items()},
                      (matrix.shape[0]*matrix.shape[1], 1), matrix.domain)


def reynolds_basis(target, source, inverses, dimension, *, projections, inner=None, seeds=None,
                   inverse_actions=None):
    """Ordered exact matrices T satisfying target[g]*T == T*source[g].

    The caller establishes the full action laws, the positive Hom dimension
    and any grading restriction on seed positions. All matrices share one
    exact field. ``inverses[g]`` indexes the inverse group element; projective
    actions instead supply their actual inverse target matrices explicitly.
    ``inner`` is an optional exact Hermitian product, linear in its first
    argument, for normalization;
    otherwise use the first nonzero coordinate, preserving ordered seed gauge.

    Local reduction: T intertwines, so l*A(g)*T = l*T*B(g). If the rows
    l*A(g) span the target dual, l*T determines T. Dually, if B(g)*v spans
    the source, T*v determines T. Check that premise by exact RREF, select
    seeds using only that row/column, then reconstruct every matrix entry.
    Noncyclic evaluation falls back to the full Reynolds images. No assumption
    of irreducibility, unitarity or an algebraically closed field is used here.
    Callers check the full reconstructed intertwining and decomposition;
    this helper neither verifies group data nor grants category acceptance.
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
        evaluation = DM([[v] for v in values], (len(values),1), field).to_sparse()
        if evaluations and DM.hstack(*evaluations,evaluation).rank() == len(evaluations):
            continue
        if not cyclic:
            t = DM([values[u*columns:(u+1)*columns] for u in range(rows)],
                   (rows,columns),field).to_sparse()
        elif projections:
            t = inverse_frame.transpose()*DM.vstack(*(evaluation.transpose()*source[g] for g in pivots))
        else:
            t = DM.hstack(*(target[g]*evaluation for g in pivots))*inverse_frame
        if inner is not None:
            for previous in basis:
                t -= previous*inner(t,previous)
            norm = inner(t,t)
            assert field.to_sympy(norm).is_positive is True
            root = field.from_sympy(sqrt(field.to_sympy(norm)))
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


def basis_change(right, left):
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


def recouple(labels, dimensions, maps, fusion, field, *, encode, braid=None,
             projections=False, associator=None, cyclic_evaluation=False, observe=None):
    """Return all nonunit F/R coordinates, including zeros and multiplicities.

    ``labels[0]`` is the strict tensor unit. ``maps[a,b,c]`` is the ordered
    list of injections V_c -> V_a tensor V_b, or of projections in the
    reverse direction when ``projections=True``. Their counts equal N_ab^c;
    omitted fusion coefficients are zero.
    Matrices use one exact field and left-index-first tensor coordinates.
    ``braid(a,b)`` maps V_a tensor V_b to V_b tensor V_a; omit it for NF.
    ``associator(a,b,c)`` is the ambient associator, not its inverse.
    ``encode`` converts each exact field value to the caller's output literal.

    Full vector coordinates are the default. The optional cyclic evaluation
    is valid only when the caller proves intertwining and cyclicity of the
    selected first source vector/target covector. Neither this option nor a
    supplied basis replaces full independent category verification.
    Progress reports completed outer associator rows and braiding pairs.
    """
    # Projection trees: T_ec (T_ab x I); injection trees: (J_ab x I) J_ec.
    # In both cases L_i = sum_j R_j F[i,j], so coordinates are change[j,i].
    assert all(len(maps.get((a,b,c), [])) == fusion.get((a,b,c),0)
               for a,b,c in product(labels,repeat=3))
    matrix = any(n > 1 for n in fusion.values())
    # Lift each first intertwiner once per triple, then join only nonzero
    # fusion channels. Within every d block the original basis order remains
    # (intermediate label, first index, second index).
    channels = {(a,b): [(c,maps[a,b,c]) for c in labels if maps.get((a,b,c))]
                for a,b in product(labels,repeat=2)}
    identities = {n: DM.eye(n,field) for n in set(dimensions.values())}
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
    F, R = {}, {}
    observe = observe or (lambda *_: None)
    observe("ASSOCIATOR_ROWS", 0, len(labels)-1)
    for a, b, c in product(labels[1:], repeat=3):
        transformation = None if associator is None else associator(a, b, c)
        left_blocks, right_blocks = {}, {}
        for e, first in channels[a,b]:
            for alpha, te in enumerate(first,1):
                pair = kronecker(te,identities[dimensions[c]])
                for d, second in channels[e,c]:
                    for beta,td in enumerate(second,1):
                        tree = final_map(td)*pair if projections else pair*final_map(td)
                        if transformation is not None and not projections:
                            tree = transformation*tree
                        left_blocks.setdefault(d,[]).append(((e,alpha,beta),tree))
        for f, first in channels[b,c]:
            for gamma, tf in enumerate(first,1):
                pair = kronecker(identities[dimensions[a]],tf)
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
            lm = DM.hstack(*[column(m) for _,m in left])
            rm = DM.hstack(*[column(m) for _,m in right])
            change = basis_change(rm, lm)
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
            if fusion.get((a,b,c), 0):
                left = [final_map(t) for t in maps[a,b,c]] if projections else [operator*final_map(t) for t in maps[a,b,c]]
                right = [final_map(t)*operator for t in maps[b,a,c]] if projections else [final_map(t) for t in maps[b,a,c]]
                change = basis_change(DM.hstack(*map(column, right)), DM.hstack(*map(column, left)))
                assert change.shape == (fusion[b,a,c], fusion[a,b,c])
                assert change.rank() == change.shape[0]
                coefficients = change.to_list()
                for i in range(fusion[a,b,c]):
                    for j in range(fusion[b,a,c]):
                        key = (a,b,c) + ((str(i+1),str(j+1)) if matrix else ())
                        R["|".join(key)] = encode(coefficients[j][i])
        if b == labels[-1]:
            observe("BRAIDING_PAIRS", ordinal, len(pairs))
    return F, R
