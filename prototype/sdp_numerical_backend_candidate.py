"""Untrusted numerical SDP proposer for the exact SOHS ground-energy lane.

The backend solves the compiled relaxation with an interior-point or
first-order SDP solver, then rounds the numerical dual to exact field elements
and repairs it so that the exact replayer
(``sdp_ground_energy_candidate.verify_sdp_certificate``) can accept it:

1. every Gram variable, multiplier, and the bound are rationalized with a
   bounded denominator (a search control; it never enters a verdict);
2. each ordinary-Pauli coefficient equation is made exact by distributing its
   residual over its Gram entries with minimum Frobenius norm (or adjusting
   a multiplier when no Gram entry occurs);
3. a U(1)-charge-blocked proposal is changed back to the ordinary Pauli basis
   for step 2 and then exactly twirled back into fixed-charge blocks; and
4. every Gram block is made exactly positive semidefinite by a diagonal shift
   whose operator expansion is replayed and paid for by lowering the bound.

The solver's status, objective, and tolerances carry no authority.  A
certificate is evidence only after the exact replay returns
``CERTIFIED_LOWER_BOUND``; an unavailable solver or a failed repair is an
operational state (``SDPSolverUnavailable`` / ``SDPCertificateRepairFailed``),
never a scientific verdict.

scientific-ref:Wang_et_al_ground_state_SDP@arxiv_2310_05844v5
"""

from __future__ import annotations

from fractions import Fraction
import math
import time
from typing import Sequence

import exact_real_field_candidate as RF
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


DEFAULT_SOLVER = "CLARABEL"
SUPPORTED_SOLVERS = ("CLARABEL", "SCS")
DEFAULT_DENOMINATOR_LIMIT = 10 ** 9
MAX_REPAIR_ITERATIONS = 60
NUMERICAL_METHOD_PREFIX = "numerical-sdp-rationalized-and-repaired"

# Numerical controls and their semantic roles in the lattice_numerics vocabulary.
CONTROL_ROLES = {
    "denominator_limit": "search_control",
    "solver_tolerance": "search_control",
    "solver_max_iterations": "operational_stop",
    "repair_iteration_cap": "operational_stop",
    "pauli_weight_max": "physical_scope",
    "u1_charge_graded": "physical_scope",
    "real_gram": "lossless_transform",
    "translation_shape": "lossless_transform",
    "translation_algebra": "lossless_transform",
    "real_momentum_irreps": "lossless_transform",
    "su2_graded": "lossless_transform",
}


class SDPSolverUnavailable(RuntimeError):
    """The optional numerical solver dependency is not importable.  Operational, not a verdict."""


class SDPCertificateRepairFailed(RuntimeError):
    """The rounded dual could not be repaired within the iteration cap.  Operational, not a verdict."""


def solver_available() -> bool:
    """True only when cvxpy AND at least one supported conic solver (Clarabel or SCS) are installed."""
    try:
        import cvxpy
    except ImportError:
        return False
    return bool(installed_supported_solvers(cvxpy))


def installed_supported_solvers(cvxpy_module=None) -> tuple[str, ...]:
    """The supported solvers cvxpy reports as installed, in ``SUPPORTED_SOLVERS`` order."""
    if cvxpy_module is None:
        cvxpy_module = _import_cvxpy()
    try:
        installed = set(cvxpy_module.installed_solvers())
    except Exception:  # cvxpy probing failure is an operational state, not a solver
        return ()
    return tuple(name for name in SUPPORTED_SOLVERS if name in installed)


def _import_cvxpy():
    try:
        import cvxpy
    except ImportError as exc:
        raise SDPSolverUnavailable(
            "cvxpy is not installed; install requirements-sdp-solver.txt into a separate "
            "environment.  The exact replayer does not need it.") from exc
    return cvxpy


def _scalar_float(value: object, field: RF.RealQuadraticTower) -> float:
    return PH.parse_scalar(value, field).to_float()


def lattice_word_permutation(word, permutation, *, fermionic=False):
    """Exact signed image under a qubit or CAR MODE permutation.

    In the CAR case b_i = (prod_{j<i} Z_j) c_i, hence its image has
    Z support permutation({j<i}) XOR {j<permutation(i)}. Multiplication
    in the original site order retains every Jordan--Wigner sign. This
    acts on operators, not an enumerated occupation-sector state basis.
    """
    n = len(word)
    if len(permutation) != n or sorted(permutation) != list(range(n)):
        raise ValueError("site map must be a permutation")
    if any(c not in "IXYZ+-" for c in word):
        raise ValueError("unsupported operator word")
    if not fermionic:
        result = ["I"] * n
        for i, j in enumerate(permutation):
            result[j] = word[i]
        return 1, "".join(result)
    charge_word = not any(c in "XY" for c in word)
    if not charge_word and any(c in "+-" for c in word):
        raise ValueError("do not mix Pauli and ladder letters in one word")
    result, phase = "I" * n, (1, 0)
    for i, letter in enumerate(word):
        if letter == "I":
            continue
        j = permutation[i]
        image = ["I"] * n
        if letter != "Z":
            for k in set(permutation[:i]) ^ set(range(j)):
                image[k] = "Z"
        image[j] = letter
        if charge_word:
            updated, sign = [], 1
            for a, b in zip(result, image):
                if a == "I":
                    updated.append(b)
                elif b == "I":
                    updated.append(a)
                elif a == b == "Z":
                    updated.append("I")
                elif a == "Z" and b in "+-":
                    updated.append(b)
                    sign *= -1 if b == "+" else 1
                elif b == "Z" and a in "+-":
                    updated.append(a)
                    sign *= 1 if a == "+" else -1
                else:
                    raise SDPCertificateRepairFailed("mode permutation collided ladder endpoints")
            result, phase = "".join(updated), (phase[0] * sign, 0)
        else:
            (a, b), result = PH.multiply_pauli_words(result, "".join(image))
            phase = (phase[0] * a - phase[1] * b, phase[0] * b + phase[1] * a)
    if phase[1] or phase[0] not in (-1, 1):
        raise SDPCertificateRepairFailed("mode permutation did not produce a real signed word")
    return phase[0], result


def _number_kernel_columns(problem, hamiltonian):
    """Known degree-two right-C null probes, with full neutral ideal closure.

    All ordinary cross terms are C times neutral polynomials of weight <=3.
    The optional global density D kernel uses C times i[H,Z_i] and the
    explicitly present Z_i stationarity terms. Neither uses sector states.
    """
    body=problem["body"];scope=body["energy_scope"]
    n=len(hamiltonian["body"]["subject"]["site_labels"])
    if (scope["kind"]!=SDP.SCOPE_U1_SECTOR or
            scope["number_operator"]["site_labels"]!=hamiltonian["body"]["subject"]["site_labels"] or
            body.get("number_neutral_degree",0)<min(3,n) or
            not SDP.basis_policy_is_u1_charge_graded(body["basis_policy"]["kind"])):
        raise ValueError("number kernel requires full counted-site scope and complete neutral cubic closure")
    start=SDP.ordinary_gram_block_count(problem);blocks=body["gram_blocks"]
    expected=SDP.u1_charge_graded_gram_bases(n,min(2,n),tuple(range(n)))
    if [b["basis_words"] for b in blocks[:start]]!=expected:
        raise ValueError("number kernel requires the complete ordinary weight-two charge span")
    field=PH.RATIONAL_FIELD
    original_c=SDP.scope_constraint_operators(scope,hamiltonian)[0]
    c={w:(field.embed(v.as_rational()),field.zero()) for w,v in original_c.items()}
    indices={w:(b,r) for b,block in enumerate(blocks[:start]) for r,w in enumerate(block["basis_words"])}
    result={b:[] for b in range(start)}
    for word in ["I"*n]+["I"*i+a+"I"*(n-i-1) for i in range(n) for a in "Z+-"]:
        q=SDP.gram_basis_operator(word,field,charge_graded=True)
        product=PH.pauli_sum_product(q,c,field)
        kernel={}
        for pauli,(x,y) in product.items():
            for ladder,(u,v) in SDP.pauli_word_in_u1_basis(pauli,tuple(range(n)),field).items():
                re,im=kernel.get(ladder,(field.zero(),field.zero()))
                kernel[ladder]=(re+x*u-y*v,im+x*v+y*u)
        kernel={w:z for w,z in kernel.items() if any(z)}
        if not kernel:continue
        if any(im for re,im in kernel.values()):raise RuntimeError("right-C ladder kernel is not real")
        owners={indices[w][0] for w in kernel}
        if len(owners)!=1:raise RuntimeError("right-C kernel changed charge")
        b=owners.pop();result[b].append({indices[w][1]:re.as_rational() for w,(re,im) in kernel.items()})
    densities=sorted(PH.pauli_word(n,{i:"Z"}) for i in range(n))
    for b,block in enumerate(blocks[start:],start):
        if block["basis_words"]!=densities:continue
        if any(SDP.pauli_weight(t["pauli_word"])>2 for t in hamiltonian["body"]["subject"]["terms"]):
            raise ValueError("global density D quotient requires two-local H")
        _,required=SDP.stationarity_constraints(hamiltonian,[{w:1} for w in densities])
        actual=[op for op,metadata in zip(SDP.problem_constraint_operators(problem,hamiltonian),body["constraint_operators"])
                if metadata["role"]==SDP.STATIONARITY_ROLE]
        if any(op not in actual for op in required):
            raise ValueError("density D kernel requires every exact density stationarity operator")
        result[b]=[{r:Fraction(1) for r in range(n)}]
    return result


def _number_quotient_columns(columns, kernels):
    """Choose a complete complement in each exact translation character.

    Only original character columns are removed. All surviving values retain
    the original roots of unity, so the complete exact Fourier compiler applies.
    Every kernel is first reconstructed exactly across all characters.
    """
    field=RF.quadratic_field(3);zero=(field.zero(),field.zero())
    root=math.sqrt(3)/2;exact_root=field.embed(3).square_root()/2
    parts={0:field.zero(),.5:field.embed(Fraction(1,2)),-.5:field.embed(Fraction(-1,2)),
           1:field.one(),-1:-field.one(),root:exact_root,-root:-exact_root}
    def mul(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
    def div(a,b):
        norm=b[0]*b[0]+b[1]*b[1]
        return ((a[0]*b[0]+a[1]*b[1])/norm,(a[1]*b[0]-a[0]*b[1])/norm)
    def sub(a,b):return (a[0]-b[0],a[1]-b[1])
    exact={k:[{r:(parts[complex(v).real],parts[complex(v).imag]) for r,v in column.items()}
               for column in group] for k,group in columns.items()}
    matrices={k:[] for k in columns}
    for kernel in kernels:
        remaining={r:(field.embed(v),field.zero()) for r,v in kernel.items()}
        for k,group in exact.items():
            coordinates=[]
            for column in group:
                norm=sum((x*x+y*y for x,y in column.values()),field.zero())
                overlap=(sum((x*kernel.get(r,0) for r,(x,y) in column.items()),field.zero()),
                         -sum((y*kernel.get(r,0) for r,(x,y) in column.items()),field.zero()))
                value=(overlap[0]/norm,overlap[1]/norm);coordinates.append(value)
                for r,z in column.items():
                    updated=sub(remaining.get(r,zero),mul(z,value))
                    if any(updated):remaining[r]=updated
                    else:remaining.pop(r,None)
            matrices[k].append(coordinates)
        if remaining:raise RuntimeError("number kernel failed exact complete character reconstruction")
    result={};removed=0
    for k,group in columns.items():
        matrix=matrices[k];pivots=[]
        for c in range(len(group)):
            row=len(pivots)
            pivot=next((r for r in range(row,len(matrix)) if any(matrix[r][c])),None)
            if pivot is None:continue
            matrix[row],matrix[pivot]=matrix[pivot],matrix[row]
            value=matrix[row][c];matrix[row]=[div(v,value) for v in matrix[row]]
            for r in range(len(matrix)):
                if r==row or not any(matrix[r][c]):continue
                value=matrix[r][c];matrix[r]=[sub(a,mul(value,b)) for a,b in zip(matrix[r],matrix[row])]
            pivots.append(c)
        result[k]=[v for c,v in enumerate(group) if c not in pivots]
        removed+=len(pivots)
    return result,removed


def _translation_congruences(problem, hamiltonian, shape, *, real_gram=True,
                                   fermionic=False, return_pairs=False, invariant_local_blocks=False, number_kernel=False):
    """Momentum subspaces of an exactly checked qubit translation.

    The site order is sites_per_cell*(x + Lx*y)+sublattice. The algebra is
    explicit: CAR mode permutations retain JW signs. H, the counted site set,
    the family of Gram spans and the signed
    constraint list must be invariant. Orbits and stabilizer characters are
    exact; trigonometric coordinates are untrusted numerical proposals only.
    A general complex problem retains EVERY complex momentum independently.
    A real problem keeps one unrestricted real PSD cone per {k,-k} subspace.
    Both contain every translation-invariant Gram matrix, hence have the same optimum.
    Translated local Gram blocks SHARE a representative PSD variable; they
    are never merged into a larger PSD cone. A coset representative maps it
    back to every original block. This contains every invariant Gram family
    and is contained in the original feasible set, so the optimum is unchanged
    even without further reducing a local block's stabilizer. When
    ``invariant_local_blocks`` is selected, sum every stabilizer image too:
    the reconstructed family itself is invariant for every cone value.
    The common positive stabilizer factor is absorbed by its free PSD cone.
    No coefficient equation or stabilizer-compatible character is dropped.
    """
    import scipy.sparse as sparse
    if not isinstance(shape, (tuple, list)) or len(shape) not in (2, 3) or any(type(v) is not int or v < 1 for v in shape):
        raise ValueError("qubit translation shape needs Lx,Ly and optional sites per cell")
    lx, ly = shape[:2]
    cell_sites = shape[2] if len(shape) == 3 else 1
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    if lx * ly * cell_sites != n:
        raise ValueError("qubit translation shape does not match the declared site count")
    if number_kernel and (real_gram or fermionic or 12 % math.lcm(lx,ly)):
        raise ValueError("number kernel quotient requires complex qubit characters of order dividing twelve")
    kernels=_number_kernel_columns(problem,hamiltonian) if number_kernel else {}
    coordinates = [(x, y) for y in range(ly) for x in range(lx)]
    permutations = [[cell_sites * ((x + dx) % lx + lx * ((y + dy) % ly)) + a
                     for x, y in coordinates for a in range(cell_sites)]
                    for dx, dy in coordinates]
    def permute(word, permutation):
        return lattice_word_permutation(word, permutation, fermionic=fermionic)
    def permute_operator(operator, permutation):
        return {image: sign * value for word, value in operator.items()
                for sign, image in [permute(word, permutation)]}
    field = PH.hamiltonian_field(hamiltonian)
    coefficients = {t["pauli_word"]: PH.parse_scalar(t["coefficient"], field)
                    for t in hamiltonian["body"]["subject"]["terms"]}
    operators = SDP.problem_constraint_operators(problem, hamiltonian)
    signed_operators = {tuple(sorted((word, sign * value) for word, value in operator.items()))
                        for operator in operators for sign in (1, -1)}
    scope = problem["body"]["energy_scope"]
    labels = hamiltonian["body"]["subject"]["site_labels"]
    counted = ({labels.index(label) for label in scope["number_operator"]["site_labels"]}
               if scope["kind"] == SDP.SCOPE_U1_SECTOR else set())
    for permutation in permutations:
        if permute_operator(coefficients, permutation) != coefficients:
            raise ValueError("Hamiltonian is not invariant under the requested qubit translations")
        if {permutation[i] for i in counted} != counted:
            raise ValueError("number scope is not invariant under qubit translations")
        for operator in operators:
            if tuple(sorted(permute_operator(operator, permutation).items())) not in signed_operators:
                raise ValueError("scope constraint list is not closed under qubit translations")
    blocks = problem["body"]["gram_blocks"]
    fingerprints = {(b.get("quadratic_form"), tuple(sorted(b["basis_words"]))): i for i, b in enumerate(blocks)}
    if len(fingerprints) != len(blocks):
        raise ValueError("translation reduction requires distinct declared Gram spans")
    actions = []
    for block in blocks:
        block_actions = []
        for permutation in permutations:
            mapped = [permute(word, permutation) for word in block["basis_words"]]
            fingerprint = (block.get("quadratic_form"), tuple(sorted(word for sign, word in mapped)))
            if fingerprint not in fingerprints:
                raise ValueError("Gram block family is not closed under the requested translations")
            target = fingerprints[fingerprint]
            target_index = {word: i for i, word in enumerate(blocks[target]["basis_words"])}
            block_actions.append((target, [target_index[word] for sign, word in mapped],
                                  [sign for sign, word in mapped]))
        actions.append(block_actions)
    result, cone_ids = [None] * len(blocks), [None] * len(blocks)
    unseen_blocks = set(range(len(blocks)))
    next_cone = 0
    paired_cones = set()
    denominator = lx * ly
    while unseen_blocks:
        block_index = min(unseen_blocks)
        block = blocks[block_index]
        block_orbit = {target for target, positions, signs in actions[block_index]}
        unseen_blocks.difference_update(block_orbit)
        if len(block_orbit) > 1:
            size = len(block["basis_words"])
            for target, positions, signs in actions[block_index]:
                if result[target] is None:
                    result[target] = []
                    cone_ids[target] = []
                if invariant_local_blocks or not result[target]:
                    result[target].append(sparse.csr_matrix((signs, (positions, list(range(size)))), shape=(size, size)))
                    cone_ids[target].append(next_cone)
            next_cone += 1
            continue
        words = block["basis_words"]
        index = {word: i for i, word in enumerate(words)}
        unseen = set(range(len(words)))
        columns = {}
        while unseen:
            representative = min(unseen)
            translated = [permute(words[representative], permutation) for permutation in permutations]
            destinations = [index[word] for sign, word in translated]
            orbit = {}
            for coordinate, destination, (sign, word) in zip(coordinates, destinations, translated):
                orbit.setdefault(destination, (coordinate, sign))
            unseen.difference_update(orbit)
            stabilizer = [(coordinate, sign) for coordinate, destination, (sign, word) in zip(coordinates, destinations, translated)
                          if destination == representative]
            for kx, ky in coordinates:
                negative = ((-kx) % lx, (-ky) % ly)
                if real_gram and (kx, ky) > negative:
                    continue                    # real subspace contains BOTH characters
                if any((2 * (kx * x * ly + ky * y * lx)) % (2 * denominator)
                       != (0 if sign == 1 else denominator) for (x, y), sign in stabilizer):
                    continue                    # exact nontrivial stabilizer character has zero subspace
                paired = real_gram and (kx, ky) != negative
                # Column normalization is unnecessary for a PSD congruence.
                # Unnormalized characters keep the common orders 1,2,3,4,6
                # in QQ(sqrt(3)), allowing exact cancellation before conversion
                # to solver floats (rather than amplifying tiny spurious rows).
                cosine, sine = {}, {}
                for destination, ((x, y), sign) in orbit.items():
                    phase = (kx * x * ly + ky * y * lx) % denominator
                    # Only analytically exact zeros are removed; no threshold.
                    if (12 * phase) % denominator == 0:
                        twelfth = (12 * phase // denominator) % 12
                        root = math.sqrt(3) / 2
                        c, s = ((1, 0), (root, 0.5), (0.5, root), (0, 1), (-0.5, root), (-root, 0.5),
                                (-1, 0), (-root, -0.5), (-0.5, -root), (0, -1), (0.5, -root), (root, -0.5))[twelfth]
                    else:
                        angle = 2 * math.pi * phase / denominator
                        c, s = math.cos(angle), math.sin(angle)
                    value = c if real_gram else complex(c, s)
                    if value:
                        cosine[destination] = sign * value
                    if paired and s:
                        sine[destination] = sign * s
                columns.setdefault((kx, ky), []).append(cosine)
                if paired:
                    columns[(kx, ky)].append(sine)
        removed=0
        if block_index in kernels:
            columns,removed=_number_quotient_columns(columns,kernels[block_index])
        matrices = []
        for momentum in sorted(columns):
            basis = columns[momentum]
            rows, cols, values = [], [], []
            for col, vector in enumerate(basis):
                for row, value in vector.items():
                    rows.append(row)
                    cols.append(col)
                    values.append(value)
            matrix = sparse.csr_matrix((values, (rows, cols)), shape=(len(words), len(basis)))
            if matrix.shape[1]:
                if real_gram and momentum != ((-momentum[0]) % lx, (-momentum[1]) % ly):
                    paired_cones.add(next_cone+len(matrices))
                matrices.append(matrix)
        if sum(matrix.shape[1] for matrix in matrices) != len(words)-removed:
            raise SDPCertificateRepairFailed("translation character dimensions do not account for the full Gram basis")
        result[block_index] = matrices
        cone_ids[block_index] = list(range(next_cone, next_cone + len(matrices)))
        next_cone += len(matrices)
    return (result, cone_ids, paired_cones) if return_pairs else (result, cone_ids)


def _real_momentum_irrep_map(sizes, paired_cones):
    """Exact integer map from Hermitian multiplicities to real momentum pairs.

    Columns of a paired character are c0,s0,c1,s1,... . The real invariant
    matrix is R(K) with R[even,even]=R[odd,odd]=Re K,
    R[even,odd]=-Im K and R[odd,even]=Im K. R(K) is PSD iff K is PSD.
    It commutes with the common two-dimensional character rotation; this is
    the entire commutant on each nonreal character pair, not a real-only K.
    Self-conjugate momenta and shared local cones remain real symmetric.
    """
    import numpy as np
    import scipy.sparse as sparse
    rows, columns, values = [], [], []
    old_offset = new_offset = 0
    reduced_sizes = []
    for cone_id, d in enumerate(sizes):
        paired = cone_id in paired_cones
        if paired and d % 2:
            raise SDPCertificateRepairFailed("paired momentum has an odd real dimension")
        m = d//2 if paired else d
        reduced_sizes.append(m)
        for r in range(d):
            for c in range(r,d):
                old = old_offset+r*d-r*(r+1)//2+c
                i,j = (r//2,c//2) if paired else (r,c)
                if not paired or r%2 == c%2:
                    new = new_offset+i*m-i*(i+1)//2+j
                    coefficient = 1
                else:
                    if i == j:
                        continue
                    new = new_offset+m*(m+1)//2+i*(m-1)-i*(i-1)//2+j-i-1
                    coefficient = -1 if r%2 == 0 else 1
                rows.append(old); columns.append(new); values.append(coefficient)
        old_offset += d*(d+1)//2
        new_offset += m*m if paired else m*(m+1)//2
    return sparse.csr_matrix((np.asarray(values,dtype=np.int64),(rows,columns)),
                             shape=(old_offset,new_offset)), reduced_sizes


def _realify_momentum_matrix(matrix):
    """Reconstruct the interleaved real representation of a Hermitian matrix."""
    import numpy as np
    m = len(matrix)
    result = np.zeros((2*m,2*m))
    result[::2,::2] = result[1::2,1::2] = matrix.real
    result[::2,1::2] = -matrix.imag
    result[1::2,::2] = matrix.imag
    return result


def _translation_gram_map(blocks, variable_index, parities, congruences, cone_ids, *, real_gram=True, exact_roots=False):
    """Sparse map from shared momentum/local cones to ALL original entries."""
    from array import array
    import scipy.sparse as sparse
    rows, columns, values = array("q"), array("q"), array("d")
    root = math.sqrt(3) / 2
    components = {0: (0, 0), 0.5: (1, 0), -0.5: (-1, 0), 1: (2, 0), -1: (-2, 0),
                  root: (0, 1), -root: (0, -1)}
    exact = exact_roots and all(z.real in components and z.imag in components
                for group in congruences for matrix in group for z in matrix.data)
    rational_values, radical_values = array("q"), array("q")
    def product_parts(left, right):
        a, b = left; c, d = right
        return a*c + 3*b*d, a*d + b*c
    def append(key, column, pair):
        if pair[0] or pair[1]:
            rows.append(variable_index[key]); columns.append(column)
            rational_values.append(pair[0]); radical_values.append(pair[1])
    sizes = [0] * (1 + max(i for group in cone_ids for i in group))
    for transforms, ids in zip(congruences, cone_ids):
        for transform, i in zip(transforms, ids):
            sizes[i] = transform.shape[1]
    offsets = []
    offset = 0
    for m in sizes:
        offsets.append(offset)
        offset += m * (m + 1) // 2 if real_gram else m * m
    variable_count = offset
    for b, (block, transforms) in enumerate(zip(blocks, congruences)):
        n = len(block["basis_words"])
        for transform, cone_id in zip(transforms, cone_ids[b]):
            m = transform.shape[1]
            offset = offsets[cone_id]
            entries = [list(zip(transform.indices[transform.indptr[r]:transform.indptr[r + 1]],
                                transform.data[transform.indptr[r]:transform.indptr[r + 1]])) for r in range(n)]
            for r in range(n):
                for c in range(r, n):
                    imaginary = parities[b][r] != parities[b][c]
                    part = SDP.GRAM_PART_IMAGINARY if imaginary else SDP.GRAM_PART_REAL
                    sign = (-1 if parities[b][r] else 1) if imaginary else 1
                    for a, left in entries[r]:
                        for d, right in entries[c]:
                            i, j = min(a, d), max(a, d)
                            real_column = offset + i * m - i * (i + 1) // 2 + j
                            if exact:
                                rr = product_parts(components[left.real], components[right.real])
                                ii = product_parts(components[left.imag], components[right.imag])
                                ir = product_parts(components[left.imag], components[right.real])
                                ri = product_parts(components[left.real], components[right.imag])
                                re = (rr[0]+ii[0], rr[1]+ii[1])
                                im = (ir[0]-ri[0], ir[1]-ri[1])
                                if real_gram:
                                    append((b, r, c, part), real_column, (sign*re[0], sign*re[1]))
                                else:
                                    append((b, r, c, SDP.GRAM_PART_REAL), real_column, re)
                                    if r != c:
                                        append((b, r, c, SDP.GRAM_PART_IMAGINARY), real_column, im)
                                    if a != d:
                                        imaginary_column = (offset + m*(m+1)//2 + i*(m-1)
                                                            - i*(i-1)//2 + j-i-1)
                                        orientation = 1 if a < d else -1
                                        append((b, r, c, SDP.GRAM_PART_REAL), imaginary_column,
                                               (-orientation*im[0], -orientation*im[1]))
                                        if r != c:
                                            append((b, r, c, SDP.GRAM_PART_IMAGINARY), imaginary_column,
                                                   (orientation*re[0], orientation*re[1]))
                                continue
                            if real_gram:
                                rows.append(variable_index[(b, r, c, part)])
                                columns.append(real_column)
                                values.append(sign * left * right)
                            else:
                                coefficient = left * right.conjugate()
                                contributions = [(real_column, coefficient)]
                                if a != d:
                                    imaginary_column = (offset + m * (m + 1) // 2 + i * (m - 1)
                                                        - i * (i - 1) // 2 + j - i - 1)
                                    contributions.append((imaginary_column, coefficient * (1j if a < d else -1j)))
                                for column, value in contributions:
                                    if value.real:
                                        rows.append(variable_index[(b, r, c, SDP.GRAM_PART_REAL)])
                                        columns.append(column)
                                        values.append(value.real)
                                    if r != c and value.imag:
                                        rows.append(variable_index[(b, r, c, SDP.GRAM_PART_IMAGINARY)])
                                        columns.append(column)
                                        values.append(value.imag)
    shape = (len(variable_index), variable_count)
    if exact:
        # The represented map is (rational + sqrt(3)*radical)/4.
        return (sparse.csr_matrix((rational_values, (rows, columns)), shape=shape),
                sparse.csr_matrix((radical_values, (rows, columns)), shape=shape)), sizes
    return sparse.csr_matrix((values, (rows, columns)), shape=shape), sizes


def _assemble_translation_system(system, transform, *, binary_exact=True):
    """Cancel exact QQ(sqrt(3)) Fourier coefficients BEFORE solver conversion.

    Every rational Gram coefficient is represented exactly as a binary float
    here. Bounded int64 arithmetic is used only after proving a conservative
    no-overflow bound. Outside that kernel, the untrusted numerical proposer
    falls back to ordinary floating assembly; the exact certificate still
    decides validity. No row or small coefficient is thresholded away.
    """
    import numpy as np
    if not isinstance(transform, tuple):
        return system @ transform, "floating"
    rational, radical = transform
    if not binary_exact:
        return system @ ((rational.astype(float) + math.sqrt(3)*radical)/4), "floating-coefficient-fallback"
    fractions = [Fraction(float(v)) for v in system.data]
    denominator = max((f.denominator for f in fractions), default=1)
    integers = [f.numerator * (denominator // f.denominator) for f in fractions]
    max_a = max(map(abs, integers), default=0)
    max_t = max((abs(int(v)) for matrix in transform for v in matrix.data), default=0)
    row_entries = max(np.diff(system.indptr), default=0)
    if max(max_a, max_t, max_a*max_t*int(row_entries)) >= 2**63:
        return system @ ((rational.astype(float) + math.sqrt(3)*radical)/4), "floating-overflow-fallback"
    exact_system = system.copy()
    exact_system.data = np.asarray(integers, dtype=np.int64)
    first = (exact_system @ rational).astype(float)
    second = (exact_system @ radical).astype(float)
    return (first + math.sqrt(3)*second) / (4*denominator), "exact-QQ-sqrt3"


def _normalize_translation_coordinates(congruences, cone_ids, *, real_gram, paired_cones=()):
    """Condition PSD coordinates AFTER exact Fourier coefficient cancellation.

    If F is an unnormalized character matrix and D contains inverse column
    norms, the normalized reconstruction is (F D) X (F D)^*. Thus the packed
    upper Gram coordinates are scaled by D_ii D_jj. Apply this diagonal map
    only after assembling A W: it cannot create a spurious nonzero row by
    combining rounded Fourier entries. Shared local cones use the same D.
    """
    import numpy as np
    import scipy.sparse as sparse
    inverse_norms = [None] * (1 + max(i for group in cone_ids for i in group))
    for matrices, ids in zip(congruences, cone_ids):
        for matrix, cone_id in zip(matrices, ids):
            if inverse_norms[cone_id] is None:
                norms = np.sqrt(np.asarray(matrix.conjugate().multiply(matrix).sum(axis=0)).real.ravel())
                if not np.all(np.isfinite(norms)) or np.any(norms <= 0):
                    raise SDPCertificateRepairFailed("translation has an invalid character column norm")
                inverse_norms[cone_id] = 1 / norms
    packed = []
    for cone_id, inverse in enumerate(inverse_norms):
        if cone_id in paired_cones:
            inverse = inverse[::2]  # sine/cosine norms are exactly equal for a nonreal character
        m = len(inverse)
        packed.extend(inverse[i] * inverse[j] for i in range(m) for j in range(i, m))
        if not real_gram or cone_id in paired_cones:
            packed.extend(inverse[i] * inverse[j] for i in range(m) for j in range(i+1, m))
    normalized = [[matrix @ sparse.diags(inverse_norms[i]) for matrix, i in zip(matrices, ids)]
                  for matrices, ids in zip(congruences, cone_ids)]
    return normalized, np.asarray(packed)


def _assemble_field_translation_system(problem, hamiltonian, variable_index, transform, *, progress=None):
    """Exact coefficient-field times QQ(sqrt(3)) cancellation for optimality.

    Unlike ordinary Q†Q coefficients, D contains H (including 1/6 and
    algebraic phases). Recovering those values from binary floats is not
    exact. Read the canonical coefficient rows instead. A+B sqrt(3) is zero
    iff A=B=0 when sqrt(3) is outside H's field; otherwise reduce in that
    field before testing zero. All original equations remain represented.
    """
    import scipy.sparse as sparse
    field = PH.hamiltonian_field(hamiltonian)
    rational, radical = transform
    root_in_field = field.embed(3).square_root()
    rows, columns, values = [], [], []
    equations = problem["body"]["coefficient_constraints"]
    for ordinal, equation in enumerate(equations):
        if progress is not None and ordinal % 1024 == 0:
            progress("exact-field Fourier coefficient rows=%d/%d" % (ordinal, len(equations)))
        first, second = {}, {}
        for term in equation["gram_terms"]:
            key = (term["block"],term["row"],term["column"],term["part"])
            if key not in variable_index:
                continue  # explicitly fixed zero by the real-Gram reduction
            index = variable_index[key]
            document = term["coefficient"]
            coefficient = (Fraction(document["numerator"],document["denominator"])
                           if set(document) == {"numerator","denominator"} else PH.as_scalar(document,field))
            for matrix, entries in ((rational,first),(radical,second)):
                for position in range(matrix.indptr[index],matrix.indptr[index+1]):
                    col = int(matrix.indices[position])
                    entries[col] = entries.get(col,0)+coefficient*int(matrix.data[position])
        for col in first.keys() | second.keys():
            a, b = first.get(col,0), second.get(col,0)
            if root_in_field is not None:
                combined = field.coerce(a)+field.coerce(b)*root_in_field
                if not combined:
                    continue
                value = combined.to_float()/4
            else:
                if not a and not b:
                    continue
                real = a.to_float() if isinstance(a,RF.Scalar) else float(a)
                imaginary_root = b.to_float() if isinstance(b,RF.Scalar) else float(b)
                value = (real+math.sqrt(3)*imaginary_root)/4
            rows.append(ordinal); columns.append(col); values.append(value)
    return sparse.csr_matrix((values,(rows,columns)),shape=(len(equations),rational.shape[1]))


# ---------------------------------------------------------------------------
# Numerical solve
# ---------------------------------------------------------------------------

def _qubit_translation_equations(problem, hamiltonian, shape):
    """Fold rows of an invariant Gram family and exactly average free operators.

    Requires the SAME shape as qualified invariant-local-block congruences.
    Each averaged multiplier column is lifted to the original signed operator
    list. Equal or opposite averages share a free variable; zero averages
    disappear. This spans the full invariant part of the original multiplier
    space, including dependent or repeated input operators.
    """
    import numpy as np
    import scipy.sparse as sparse
    lx, ly = shape[:2]
    cells = shape[2] if len(shape) == 3 else 1
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    if lx * ly * cells != n:
        raise ValueError("equation translation shape mismatch")
    actions = [[cells*((x+dx)%lx+lx*((y+dy)%ly))+a
                for y in range(ly) for x in range(lx) for a in range(cells)]
               for dy in range(ly) for dx in range(lx)]
    def translate(word, action):
        result = ["I"]*n
        for i, letter in enumerate(word):
            result[action[i]] = letter
        return "".join(result)
    field = PH.hamiltonian_field(hamiltonian)
    equations = problem["body"]["coefficient_constraints"]
    zero = field.zero()
    index = {row["pauli_word"]: i for i, row in enumerate(equations)}
    h = {t["pauli_word"]: PH.parse_scalar(t["coefficient"], field)
         for t in hamiltonian["body"]["subject"]["terms"]}
    if any(w not in index for w in h) or any(
            {translate(w,a):v for w,v in h.items()} != h for a in actions):
        raise ValueError("complete equation table and invariant H required")
    membership = [None]*len(equations)
    representatives, sizes = [], []
    for i, row in enumerate(equations):
        if membership[i] is not None:
            continue
        orbit = {translate(row["pauli_word"], a) for a in actions}
        if not orbit <= index.keys():
            raise ValueError("complete equation table is not translation closed")
        target = len(representatives)
        representatives.append(i)
        sizes.append(len(orbit))
        for word in orbit:
            j = index[word]
            if (PH.as_scalar(equations[j]["right_hand_side"], field) !=
                    PH.as_scalar(row["right_hand_side"], field) or
                    equations[j]["lower_bound_coefficient"] != row["lower_bound_coefficient"]):
                raise ValueError("equation RHS violates translation orbit")
            if membership[j] is not None:
                raise RuntimeError("overlapping equation orbits")
            membership[j] = (target, 1)
    operators = SDP.problem_constraint_operators(problem, hamiltonian)
    def key(operator):
        return tuple(sorted((w,v.value) for w,v in operator.items() if v))
    signed_index = {}
    for i, operator in enumerate(operators):
        signed_index.setdefault(key(operator), (i, 1))
        signed_index.setdefault(key({w:-v for w,v in operator.items()}), (i, -1))
    averages, lifts, seen = [], [], set()
    for operator in operators:
        average, lift = {}, {}
        for action in actions:
            moved = {translate(w,action):v for w,v in operator.items()}
            if key(moved) not in signed_index:
                raise ValueError("free operator list is not translation closed")
            j, sign = signed_index[key(moved)]
            lift[j] = lift.get(j, Fraction(0)) + Fraction(sign,len(actions))
            for word, value in moved.items():
                average[word] = average.get(word,zero) + value/len(actions)
        average = {w:v for w,v in average.items() if v}
        fingerprint = key(average)
        if not average or fingerprint in seen:
            continue
        seen.add(fingerprint)
        seen.add(key({w:-v for w,v in average.items()}))
        averages.append(average)
        lifts.append(lift)
    lift = sparse.csc_matrix((np.array([float(v) for column in lifts for v in column.values()]),
        ([r for column in lifts for r in column],
         [c for c,column in enumerate(lifts) for r in column])), shape=(len(operators),len(lifts)))
    coefficients = np.zeros((len(representatives),len(averages)))
    for c, operator in enumerate(averages):
        for r, original in enumerate(representatives):
            coefficients[r,c] = operator.get(equations[original]["pauli_word"],zero).to_float()
    return ({"membership":membership,"representatives":representatives,"sizes":sizes,
             "original_rows":len(equations),"zero_rows":0,"kind":"exact-qubit-translations-with-free-operator-lift",
             "averaged_operators":averages},
            coefficients, lift)


def _independent_operators(operators):
    """Complete exact field column-span basis and full original multiplier lift."""
    import scipy.sparse as sparse
    basis=[];selected=[];scales=[];result=[]
    for ordinal,operator in enumerate(operators):
        vector={w:v for w,v in operator.items() if v}
        for pivot,previous in basis:
            factor=vector.get(pivot)
            if factor:
                for word,value in previous.items():
                    value=vector.get(word,0)-factor*value
                    if value:vector[word]=value
                    else:vector.pop(word,None)
        if not vector:continue
        pivot=min(vector);value=vector[pivot]
        basis.append((pivot,{w:v/value for w,v in vector.items()}))
        scale=1/max(abs(v) for v in operator.values() if v)
        selected.append(ordinal);scales.append(scale)
        result.append({w:v*scale for w,v in operator.items() if v})
    lift=sparse.csc_matrix(([v.to_float() for v in scales],(selected,list(range(len(selected))))),
                           shape=(len(operators),len(selected)))
    return result,lift


def solve_relaxation(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    *,
    solver: str = DEFAULT_SOLVER,
    solver_tolerance: float = 1e-9,
    solver_threads: int | None = None,
    solver_max_iterations: int = 200_000,
    real_gram: bool = False,
    solver_progress: bool = False,
    translation_shape: Sequence[int] | None = None,
    translation_algebra: str = "qubit",
    su2_graded: bool = False,
    scalar_ground_probes: bool = False,
    scalar_ground_kernel: bool = False,
    number_kernel: bool = False,
    real_momentum_irreps: bool = False,
    progress=None,
) -> dict[str, object]:
    """Solve ``maximize L`` over Hermitian PSD Gram blocks and free multipliers.

    The relaxation is modelled in vectorized form: one sparse linear system over
    the concatenated upper-triangular Gram variables, the bound, and the
    multipliers, plus one PSD variable per block (the real embedding
    ``[[A, -B], [B, A]]``) linked to those variables by a sparse selection
    matrix.  Returns the untrusted numerical proposal: float Gram parts per
    block, multipliers, the objective, and solver diagnostics. ``real_gram``
    requires real H and conjugation-even or conjugation-odd constraints.
    Each basis word is made real by the exact phase i^(Y-count mod 2), then
    conjugation averaging permits an n-dimensional real cone with identical
    optimum and sets odd-constraint multipliers to zero.
    """
    preparation_started = time.time()
    def observe(message):
        if progress is not None:
            try:
                progress(message)
            except Exception:
                pass
    observe("numerical preparation: exact problem validation start")
    SDP.validate_sdp_problem(problem, hamiltonian, progress=observe)
    observe("numerical preparation: exact problem validation done")
    if translation_algebra not in ("qubit", "fermion"):
        raise ValueError("translation algebra must be qubit or fermion")
    if type(real_gram) is not bool:
        raise ValueError("real_gram must be Boolean")
    if type(su2_graded) is not bool:
        raise ValueError("su2_graded must be Boolean")
    if type(scalar_ground_probes) is not bool or (scalar_ground_probes and not su2_graded):
        raise ValueError("scalar_ground_probes requires a declared SU(2) proposal")
    if type(scalar_ground_kernel) is not bool or (scalar_ground_kernel and not scalar_ground_probes):
        raise ValueError("scalar_ground_kernel requires scalar ground probes")
    if type(number_kernel) is not bool or (number_kernel and (
            translation_shape is None or su2_graded or real_gram or translation_algebra!="qubit")):
        raise ValueError("number kernel quotient requires complex qubit translations")
    if type(real_momentum_irreps) is not bool or (real_momentum_irreps and
            (not real_gram or translation_shape is None or su2_graded)):
        raise ValueError("real_momentum_irreps requires a real-Gram translation problem")
    if su2_graded and (real_gram or translation_algebra != "qubit"):
        raise ValueError("SU(2) multiplicity cones require complex Gram coordinates and qubit translations")
    if type(solver_progress) is not bool:
        raise ValueError("solver_progress must be Boolean")
    if type(solver_tolerance) not in (int, float) or not math.isfinite(solver_tolerance) or solver_tolerance <= 0:
        raise ValueError("solver_tolerance must be finite and positive")
    if type(solver_max_iterations) is not int or solver_max_iterations < 1:
        raise ValueError("solver_max_iterations must be a positive integer")
    odd_constraints = []
    if real_gram:
        # Multiplying each imaginary Pauli basis word by i makes it real.
        # Under conjugation, a purely imaginary Hermitian localizer changes
        # sign, so its real multiplier averages to zero. No equation is dropped.
        words = [term["pauli_word"] for term in hamiltonian["body"]["subject"]["terms"]]
        if any(word.count("Y") % 2 for word in words):
            raise ValueError("real Gram reduction requires real H")
        for k, operator in enumerate(problem["body"]["constraint_operators"]):
            parities = {term["pauli_word"].count("Y") % 2 for term in operator["terms"]}
            if len(parities) != 1:
                raise ValueError("real Gram reduction requires conjugation-definite constraints")
            if 1 in parities:
                odd_constraints.append(k)
    if solver not in SUPPORTED_SOLVERS:
        raise SDPSolverUnavailable("unsupported solver %r; choose one of %s" % (solver, SUPPORTED_SOLVERS))
    cp = _import_cvxpy()
    if solver not in installed_supported_solvers(cp):
        raise SDPSolverUnavailable("solver %r is not installed in this cvxpy environment (installed supported: %s)"
                                   % (solver, ", ".join(installed_supported_solvers(cp)) or "none"))
    import numpy as np
    import scipy.sparse as sparse
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    blocks = body["gram_blocks"]
    parities = [[word.count("Y") % 2 for word in block["basis_words"]] for block in blocks]
    operator_count = len(body["constraint_operators"])
    # Variable layout: per block, A[r][c] for r <= c (real), then B[r][c] for r < c (imaginary).
    variable_index: dict[tuple[int, int, int, str], int] = {}
    block_slices = []
    column = 0
    for ordinal, block in enumerate(blocks):
        n = len(block["basis_words"])
        start_column = column
        for r in range(n):
            for c in range(r, n):
                part = (SDP.GRAM_PART_IMAGINARY if real_gram and parities[ordinal][r] != parities[ordinal][c]
                        else SDP.GRAM_PART_REAL)
                variable_index[(ordinal, r, c, part)] = column
                column += 1
        if not real_gram:
            for r in range(n):
                for c in range(r + 1, n):
                    variable_index[(ordinal, r, c, SDP.GRAM_PART_IMAGINARY)] = column
                    column += 1
        block_slices.append((start_column, column))
    variable_count = column
    rows = body["coefficient_constraints"]
    equation_count = len(rows)
    row_indices, column_indices, values = [], [], []
    gram_binary_exact = True
    bound_coefficients = np.zeros(equation_count)
    multiplier_coefficients = np.zeros((equation_count, max(operator_count, 1)))
    right_hand_side = np.zeros(equation_count)
    for i, row in enumerate(rows):
        if i % 2048 == 0:
            observe("numerical preparation: coefficient rows=%d/%d" % (i, equation_count))
        for term in row["gram_terms"]:
            key = (term["block"], term["row"], term["column"], term["part"])
            if key not in variable_index:
                continue                  # fixed to zero in the exactly rephased real basis
            row_indices.append(i)
            column_indices.append(variable_index[key])
            exact_coefficient = PH.as_scalar(term["coefficient"], field)
            value = exact_coefficient.to_float()
            try:
                coefficient = exact_coefficient.as_rational()
                if Fraction(value) != coefficient:
                    gram_binary_exact = False
            except RF.ExactRealFieldRejected:
                gram_binary_exact = False
            values.append(value)
        bound_coefficients[i] = row["lower_bound_coefficient"]
        for k, value in SDP.coefficient_multiplier_items(row):
            multiplier_coefficients[i, k] = _scalar_float(value, field)
        right_hand_side[i] = _scalar_float(row["right_hand_side"], field)
    system = sparse.csr_matrix((values, (row_indices, column_indices)), shape=(equation_count, variable_count))
    congruences = None
    reduced_embeddings = []
    reduced_constraints = []
    paired_cones = set()
    su2_spins = None
    equation_orbits = None
    multiplier_lift = None
    # One immutable shape binds character qualification and equation orbits.
    if translation_shape is not None:
        translation_shape = tuple(translation_shape)
    if translation_shape is not None or su2_graded:
        if su2_graded:
            import sdp_su2_reduction_candidate as SU2
            observe("numerical preparation: exact full SU(2) decomposition start")
            exact, cone_ids, reduced_sizes, su2_spins = SU2.su2_congruences(
                problem, hamiltonian, translation_shape=translation_shape, progress=observe,
                scalar_ground_probes=scalar_ground_probes,scalar_ground_kernel=scalar_ground_kernel)
            observe("numerical preparation: SU(2) irreps complete; exact coefficient assembly start")
            if translation_shape is not None:
                equation_orbits=SU2.invariant_row_orbits(problem,hamiltonian,translation_shape)
                representatives=equation_orbits["representatives"]
                if operator_count:
                    translations, _, multiplier_lift = _qubit_translation_equations(problem,hamiltonian,translation_shape)
                    averages=translations["averaged_operators"]
                    averages,independent_lift=_independent_operators(averages)
                    multiplier_lift=multiplier_lift @ independent_lift
                    multiplier_coefficients=np.zeros((len(representatives),len(averages)))
                    for column,operator in enumerate(averages):
                        exact_values=[operator.get(rows[r]["pauli_word"],field.zero()) for r in representatives]
                        for r,(target,sign) in enumerate(equation_orbits["membership"]):
                            expected=field.zero() if target<0 else sign*exact_values[target]
                            if operator.get(rows[r]["pauli_word"],field.zero())!=expected:
                                raise ValueError("averaged free operator violates exact signed spin/translation rows")
                        multiplier_coefficients[:,column]=[v.to_float() for v in exact_values]
                    operator_count=len(averages)
                    observe("exact scalar free-operator lift: original=%d retained=%d" % (multiplier_lift.shape[0],operator_count))
                bound_coefficients=bound_coefficients[representatives]
                right_hand_side=right_hand_side[representatives]
                observe("exact signed equation orbits: original=%d retained=%d proved_zero=%d" %
                        (equation_count,len(representatives),equation_orbits["zero_rows"]))
                system = SU2.assemble_joint_system(problem, hamiltonian, variable_index, exact,
                                                   cone_ids, reduced_sizes, progress=observe,row_orbits=equation_orbits)
            else:
                packed, count = SU2.packed_gram_map(blocks, variable_index, exact, cone_ids, reduced_sizes, progress=observe)
                system = SU2.assemble_system(problem, hamiltonian, variable_index, packed, count, progress=observe)
                if operator_count and not field.depth:
                    operators,multiplier_lift=_independent_operators(SDP.problem_constraint_operators(problem,hamiltonian))
                    multiplier_coefficients=np.array([[op.get(row["pauli_word"],field.zero()).to_float()
                                                       for op in operators] for row in rows])
                    operator_count=len(operators)
                    observe("exact rational free-operator basis: original=%d retained=%d" % (multiplier_lift.shape[0],operator_count))
            congruences, coordinate_scale = SU2.numerical_congruences(exact, cone_ids, reduced_sizes,
                basis_sizes=[len(b["basis_words"]) for b in blocks])
            assembly = "exact-field-SU2-highest-weight"
        else:
            observe("numerical preparation: exact translation checks and shared-cone map start")
            fold_qubit_rows = (not real_gram and translation_algebra == "qubit" and
                               12 % math.lcm(*translation_shape[:2]) == 0)
            congruences, cone_ids, selected_pairs = _translation_congruences(
                problem, hamiltonian, translation_shape, real_gram=real_gram,
                fermionic=translation_algebra == "fermion", return_pairs=True,
                invariant_local_blocks=fold_qubit_rows,number_kernel=number_kernel)
            if number_kernel:
                start=SDP.ordinary_gram_block_count(problem)
                observe("exact number kernel: ordinary_dimensions=%d->%d; complete neutral ideal lift retained" % (
                    sum(len(b["basis_words"]) for b in blocks[:start]),
                    sum(matrix.shape[1] for group in congruences[:start] for matrix in group)))
            transform, reduced_sizes = _translation_gram_map(
                blocks, variable_index, parities, congruences, cone_ids, real_gram=real_gram,
                exact_roots=(12 % math.lcm(*translation_shape[:2]) == 0))
            if real_momentum_irreps:
                paired_cones = selected_pairs
                irrep_map, reduced_sizes = _real_momentum_irrep_map(reduced_sizes,paired_cones)
                observe("real momentum irreps: paired_cones=%d packed_columns=%d->%d; all coefficient rows retained" %
                        (len(paired_cones),irrep_map.shape[0],irrep_map.shape[1]))
                if isinstance(transform,tuple):
                    # An irrep variable is injected in at most two old entries.
                    # Bound each exact int64 accumulation before multiplying.
                    if any(max((abs(int(v)) for v in t.data),default=0) *
                           int(max(np.diff(t.indptr),default=0)) >= 2**63 for t in transform):
                        raise SDPCertificateRepairFailed("real momentum exact map exceeds int64 accumulation range")
                    transform = tuple(t @ irrep_map for t in transform)
                else:
                    transform = transform @ irrep_map
            if isinstance(transform,tuple) and not gram_binary_exact:
                system = _assemble_field_translation_system(problem,hamiltonian,variable_index,transform,progress=observe)
                assembly = "exact-H-field-with-sqrt3"
            else:
                system, assembly = _assemble_translation_system(system, transform, binary_exact=gram_binary_exact)
            if fold_qubit_rows and assembly.startswith("exact-"):
                equation_orbits, multiplier_coefficients, multiplier_lift = _qubit_translation_equations(
                    problem, hamiltonian, translation_shape)
                representatives = equation_orbits["representatives"]
                system = system[representatives]
                bound_coefficients = bound_coefficients[representatives]
                right_hand_side = right_hand_side[representatives]
                averages,independent_lift=_independent_operators(equation_orbits["averaged_operators"])
                multiplier_lift=multiplier_lift @ independent_lift
                multiplier_coefficients=np.array([[op.get(rows[r]["pauli_word"],field.zero()).to_float()
                    for op in averages] for r in representatives]).reshape(len(representatives),len(averages))
                operator_count = multiplier_lift.shape[1]
                observe("exact translation equation orbits: original=%d retained=%d multipliers=%d->%d" % (
                    equation_count,len(representatives),multiplier_lift.shape[0],operator_count))
            congruences, coordinate_scale = _normalize_translation_coordinates(
                congruences, cone_ids, real_gram=real_gram, paired_cones=paired_cones)
        cone_dimensions = [(1 if real_gram and i not in paired_cones else 2) * m for i,m in enumerate(reduced_sizes)]
        system = system @ sparse.diags(coordinate_scale)
        observe("numerical preparation: symmetry coefficient assembly=" + assembly
                + "; column normalization after cancellation")
        reduced_upper = []
        for cone_id,(m, dimension) in enumerate(zip(reduced_sizes, cone_dimensions)):
            real_cone = real_gram and cone_id not in paired_cones
            matrix = (cp.Variable((m, m), PSD=True) if real_cone else cp.Variable((m, m), hermitian=True))
            positions = [c * m + r for r in range(m) for c in range(r, m)]
            selection = sparse.csr_matrix((np.ones(len(positions)), (np.arange(len(positions)), positions)),
                                          shape=(len(positions), m * m))
            if real_cone:
                reduced_upper.append(selection @ cp.vec(matrix, order="F"))
            else:
                # Hermitian variables encode A^T=A and B^T=-B directly.
                # Do not introduce redundant equalities between the four
                # blocks of a free 2m-dimensional real PSD matrix.
                reduced_constraints.append(matrix >> 0)
                reduced_upper.append(cp.real(selection @ cp.vec(matrix, order="F")))
                positions = [c*m + r for r in range(m) for c in range(r+1, m)]
                if positions:
                    selection = sparse.csr_matrix((np.ones(len(positions)), (np.arange(len(positions)), positions)),
                                                  shape=(len(positions), m*m))
                    reduced_upper.append(cp.imag(selection @ cp.vec(matrix, order="F")))
            reduced_embeddings.append(matrix)
        x = cp.hstack(reduced_upper)
    else:
        x = cp.Variable(variable_count)
        cone_dimensions = [(1 if real_gram else 2) * len(block["basis_words"]) for block in blocks]
    lower = cp.Variable()
    multipliers = cp.Variable(operator_count) if operator_count else None
    expression = system @ x + bound_coefficients * lower
    if operator_count:
        expression = expression + sparse.csr_matrix(multiplier_coefficients) @ multipliers
    constraints = [expression == right_hand_side] + reduced_constraints
    if odd_constraints:
        constraints.append(multipliers[odd_constraints] == 0)
    embeddings = []
    for ordinal, block in enumerate(blocks if congruences is None else []):
        n = len(block["basis_words"])
        dimension = n if real_gram else 2 * n
        matrix = cp.Variable((dimension, dimension), PSD=True)
        if not real_gram:
            constraints.append(matrix[:n, :n] == matrix[n:, n:])
            constraints.append(matrix[:n, n:] == -matrix[n:, :n])
        # Column-major vec index of entry (row, col) of the 2n x 2n embedding is col * 2n + row.
        start_column, stop_column = block_slices[ordinal]
        local_rows, local_columns, local_values = [], [], []
        for (b, r, c, part), global_column in variable_index.items():
            if b != ordinal:
                continue
            local_rows.append(global_column - start_column)
            local_columns.append(c * dimension + r if real_gram or part == SDP.GRAM_PART_REAL else c * dimension + (n + r))
            local_values.append((-1 if parities[b][r] else 1) if real_gram and part == SDP.GRAM_PART_IMAGINARY else 1)
        selection = sparse.csr_matrix((local_values, (local_rows, local_columns)),
                                      shape=(stop_column - start_column, dimension * dimension))
        constraints.append(selection @ cp.vec(matrix, order="F") == x[start_column:stop_column])
        embeddings.append(matrix)
    program = cp.Problem(cp.Maximize(lower), constraints)
    observe("numerical preparation done: equations=%d PSD_cones=%d largest=%d cone_entries=%d; solver start" % (
        system.shape[0], len(cone_dimensions), max(cone_dimensions), sum(d*d for d in cone_dimensions)))
    started = time.time()
    preparation_wall = started - preparation_started
    if solver_threads is not None and (type(solver_threads) is not int or solver_threads < 1):
        raise ValueError("solver_threads must be a positive integer")
    options = {"verbose": False, "solver_verbose": solver_progress}
    if solver == "SCS":
        options.update({"eps": solver_tolerance, "max_iters": solver_max_iterations})
    else:
        options.update({"tol_gap_abs": solver_tolerance, "tol_gap_rel": solver_tolerance,
                        "tol_feas": solver_tolerance, "max_iter": solver_max_iterations})
    if solver == "CLARABEL" and solver_threads is not None:
        options["max_threads"] = solver_threads
    import warnings
    from contextlib import redirect_stdout
    import sys
    class SafeObserver:
        def __init__(self, stream):
            self.stream = stream
        def write(self, value):
            try:
                written = self.stream.write(value)
                # A durable run writes to a file rather than a terminal.
                # Expose native solver iterations before its buffered stream
                # fills; observation still cannot affect scientific output.
                self.stream.flush()
                return written
            except Exception:
                return len(value)
        def flush(self):
            try:
                self.stream.flush()
            except Exception:
                pass
    with warnings.catch_warnings(), redirect_stdout(SafeObserver(sys.stdout)):
        # The "solution may be inaccurate" warning duplicates program.status, which is
        # recorded in the proposal; the exact replayer decides acceptance regardless.
        warnings.simplefilter("ignore", UserWarning)
        program.solve(solver=getattr(cp, solver), **options)
    wall = time.time() - started
    if program.status not in ("optimal", "optimal_inaccurate"):
        raise SDPCertificateRepairFailed("numerical solver returned status %r" % program.status)
    real_parts, imaginary_parts = [], []
    for ordinal, block in enumerate(blocks):
        n = len(block["basis_words"])
        if congruences is None:
            embedding = np.asarray(embeddings[ordinal].value)
        else:
            embedding = np.zeros((n, n), dtype=float if real_gram else complex)
            for transform, cone_id in zip(congruences[ordinal], cone_ids[ordinal]):
                value = np.asarray(reduced_embeddings[cone_id].value)
                if cone_id in paired_cones:
                    value = _realify_momentum_matrix(value)
                embedding += transform @ value @ transform.conj().T
        if real_gram:
            phases = np.array([1j if parity else 1 for parity in parities[ordinal]])
            matrix = phases.conj()[:, None] * embedding * phases[None, :]
            real, imaginary = matrix.real, matrix.imag
        elif congruences is None:
            real = (embedding[:n, :n] + embedding[n:, n:]) / 2
            imaginary = (embedding[n:, :n] - embedding[:n, n:]) / 2
        else:
            real, imaginary = embedding.real, embedding.imag
        real_parts.append(((real + real.T) / 2).tolist())
        imaginary_parts.append(((imaginary - imaginary.T) / 2).tolist())
    multiplier_values = [float(v) for v in (np.atleast_1d(multipliers.value) if operator_count else [])]
    if multiplier_lift is not None:
        multiplier_values = np.asarray(multiplier_lift @ np.asarray(multiplier_values)).ravel().tolist()
    for k in odd_constraints:
        multiplier_values[k] = 0.0
    return {
        "solver": solver,
        "solver_status": program.status,
        "solver_iterations": program.solver_stats.num_iters,
        "native_residuals": ({key: float(program.solver_stats.extra_stats["info"][key])
                              for key in ("res_pri", "res_dual", "gap")}
                             if solver == "SCS" else None),
        "objective": float(lower.value),
        "multipliers": multiplier_values,
        "gram_real_parts": real_parts,
        "gram_imaginary_parts": imaginary_parts,
        "wall_seconds": wall,
        "preparation_wall_seconds": preparation_wall,
        "cone_dimensions": cone_dimensions,
        "real_momentum_irrep_pairs": sorted(paired_cones),
        "scalar_ground_probes": scalar_ground_probes,
        "scalar_ground_kernel": scalar_ground_kernel,
        "number_kernel": number_kernel,
        "equation_orbits": ({"kind":equation_orbits["kind"],"original_rows":equation_count,
                             "retained_rows":len(equation_orbits["representatives"]),
                             "proved_zero_rows":equation_orbits["zero_rows"]} if equation_orbits else None),
        "su2_multiplicity_blocks": ([{"spin": j, "multiplicity": m} for j, m in zip(su2_spins, reduced_sizes)]
                                     if su2_graded else None),
        "controls": [
            {"name": "solver_tolerance", "semantic_role": CONTROL_ROLES["solver_tolerance"], "value": solver_tolerance},
            {"name": "solver_max_iterations", "semantic_role": CONTROL_ROLES["solver_max_iterations"], "value": solver_max_iterations},
        ] + ([{"name": "real_gram", "semantic_role": CONTROL_ROLES["real_gram"], "value": True}] if real_gram else [])
          + ([{"name": "scalar_ground_probes", "semantic_role": "search_control", "value": True}]
             if scalar_ground_probes else [])
          + ([{"name": "scalar_ground_kernel", "semantic_role": "lossless_transform", "value": True}]
             if scalar_ground_kernel else [])
          + ([{"name": "number_kernel", "semantic_role": "lossless_transform", "value": True}]
             if number_kernel else [])
          + ([{"name": "su2_graded", "semantic_role": CONTROL_ROLES["su2_graded"], "value": True}] if su2_graded else [])
          + ([{"name": "real_momentum_irreps", "semantic_role": "lossless_transform", "value": True}]
             if real_momentum_irreps else [])
          + ([{"name": "translation_shape", "semantic_role": CONTROL_ROLES["translation_shape"],
               "value": list(translation_shape)},
              {"name": "translation_algebra", "semantic_role": CONTROL_ROLES["translation_algebra"],
               "value": translation_algebra}] if translation_shape is not None else []),
    }


# ---------------------------------------------------------------------------
# Rationalization and exact repair
# ---------------------------------------------------------------------------

def _rationalize(value: float, field: RF.RealQuadraticTower, limit: int) -> RF.Scalar:
    """Round to the fixed denominator ``limit`` so every rounded entry shares one small denominator."""
    if not math.isfinite(value):
        raise SDPCertificateRepairFailed("numerical proposal contains a non-finite value")
    return field.embed(Fraction(round(value * limit), limit))


def _min_eigenvalue_real_embedding(real, imaginary) -> float:
    import numpy as np
    n = len(real)
    a = np.array([[v.to_float() for v in row] for row in real])
    b = np.array([[v.to_float() for v in row] for row in imaginary])
    embedded = np.block([[a, -b], [b, a]])
    return float(np.linalg.eigvalsh((embedded + embedded.T) / 2)[0])


def _rationalize_and_absorb_pauli(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
    denominator_limit: int,
    *, fixed_operator_offset=None,
):
    """Project a numerical ordinary-Pauli proposal onto the exact affine space."""
    if SDP.basis_policy_is_u1_charge_graded(
            problem["body"]["basis_policy"]["kind"]):
        raise SDPCertificateRepairFailed("Pauli residual absorption received a charge-graded problem")
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    blocks = body["gram_blocks"]
    operators = SDP.problem_constraint_operators(problem, hamiltonian)
    # 1. rationalize
    real_parts, imaginary_parts = [], []
    for block, real, imaginary in zip(blocks, proposal["gram_real_parts"], proposal["gram_imaginary_parts"], strict=True):
        n = len(block["basis_words"])
        exact_real = [[field.zero() for _ in range(n)] for _ in range(n)]
        exact_imaginary = [[field.zero() for _ in range(n)] for _ in range(n)]
        for r in range(n):
            for c in range(r, n):
                value = _rationalize((real[r][c] + real[c][r]) / 2, field, denominator_limit)
                exact_real[r][c] = value
                exact_real[c][r] = value
                if c > r:
                    skew = _rationalize((imaginary[r][c] - imaginary[c][r]) / 2, field, denominator_limit)
                    exact_imaginary[r][c] = skew
                    exact_imaginary[c][r] = -skew
        real_parts.append(exact_real)
        imaginary_parts.append(exact_imaginary)
    multipliers = [_rationalize(v, field, denominator_limit) for v in proposal["multipliers"]]
    if len(multipliers) != len(operators):
        raise SDPCertificateRepairFailed("proposal multiplier count does not match the declared constraints")
    # The exact operator table is sparse even when the serialized coefficient
    # rows use the legacy dense encoding. Avoid repeated tower arithmetic on
    # exact zeros; retain every nonzero term and its original multiplier order.
    multiplier_rows = {}
    for k, operator in enumerate(operators):
        for word, coefficient in operator.items():
            if coefficient:
                multiplier_rows.setdefault(word, []).append((k, coefficient))
    lower = _rationalize(proposal["objective"], field, denominator_limit)
    coefficients = SDP._hamiltonian_coefficients(hamiltonian)
    identity = SDP._identity(hamiltonian)
    rows = body["coefficient_constraints"]
    offset = fixed_operator_offset or {}
    if set(offset) - {row["pauli_word"] for row in rows}:
        raise SDPCertificateRepairFailed("optimality offset is outside the ordinary affine repair span")

    def target(word: str) -> RF.Scalar:
        value = coefficients.get(word, field.zero()) - offset.get(word, field.zero())
        if word == identity:
            value = value - lower
        for k, coefficient in multiplier_rows.get(word, ()):
            value = value - multipliers[k] * coefficient
        return value

    # 2a. rows without Gram terms are fixed through a multiplier (they constrain only mu).
    for row in rows:
        if row["gram_terms"]:
            continue
        word = row["pauli_word"]
        residual = target(word)          # expansion is zero for such a word
        if not residual:
            continue
        pivot = next(((k,PH.parse_scalar(value,field)) for k,value in SDP.coefficient_multiplier_items(row)
                      if PH.parse_scalar(value, field)), None)
        if pivot is None:
            raise SDPCertificateRepairFailed("word %s has neither Gram terms nor multiplier terms" % word)
        k, coefficient = pivot
        multipliers[k] = multipliers[k] + residual / coefficient
    # 2b. A Pauli Gram variable occurs in exactly one coefficient row. Thus
    # these corrections do not disturb other equations. Minimize the sum of
    # squared Frobenius norms: an off-diagonal variable has weight two and a
    # diagonal variable weight one. Delta_j = residual (c_j/w_j)/sum(c_j^2/w_j).
    absorbed = 0
    expansion = SDP._expand_grams(problem, list(zip(real_parts, imaginary_parts)), field)
    for row in rows:
        if not row["gram_terms"]:
            continue
        word = row["pauli_word"]
        current_real, current_imaginary = expansion.get(word, (field.zero(), field.zero()))
        if current_imaginary:
            raise SDPCertificateRepairFailed("Hermitian expansion produced an imaginary coefficient")
        residual = target(word) - current_real
        if not residual:
            continue
        terms = [(term, Fraction(term["coefficient"]["numerator"], term["coefficient"]["denominator"]),
                  1 if term["row"] == term["column"] else 2) for term in row["gram_terms"]]
        norm = sum(coefficient ** 2 / weight for _, coefficient, weight in terms)
        for term, coefficient, weight in terms:
            delta = residual * (coefficient / (weight * norm))
            r, c, block = term["row"], term["column"], term["block"]
            if term["part"] == SDP.GRAM_PART_REAL:
                real_parts[block][r][c] = real_parts[block][r][c] + delta
                if r != c:
                    real_parts[block][c][r] = real_parts[block][c][r] + delta
            else:
                imaginary_parts[block][r][c] = imaginary_parts[block][r][c] + delta
                imaginary_parts[block][c][r] = imaginary_parts[block][c][r] - delta
        absorbed += 1
    return real_parts, imaginary_parts, multipliers, lower, absorbed


def _complex_multiply(left, right):
    left_real, left_imaginary = left
    right_real, right_imaginary = right
    return (
        left_real * right_real - left_imaginary * right_imaginary,
        left_real * right_imaginary + left_imaginary * right_real,
    )


def _complex_add(left, right):
    return left[0] + right[0], left[1] + right[1]


def _charge_site_indices(problem: dict[str, object], hamiltonian: dict[str, object]) -> list[int]:
    scope = problem["body"]["energy_scope"]
    labels = hamiltonian["body"]["subject"]["site_labels"]
    return (list(range(len(labels))) if scope["kind"] == SDP.SCOPE_GLOBAL else
            [labels.index(label) for label in scope["number_operator"]["site_labels"]])


def _charge_projection_groups(problem):
    """Keep independent local cones; join only a charge-complete basis family.

    Within a family there is at most one block of each charge and no repeated
    word. Its union must contain every +/- completion of each ladder support,
    so Pauli conversion and U(1) twirling are invertible on that family.
    Consecutive non-diagonal blocks close the smallest such family. Repeated
    local words in LATER families remain independent Gram coordinates.
    Unsupported interleaved families fail instead of merging local cones.
    """
    from itertools import product
    blocks = problem["body"]["gram_blocks"]
    if problem["body"]["basis_policy"]["kind"] == SDP.BASIS_POLICY_U1_CHARGE_WEIGHT:
        return [list(range(len(blocks)))]
    diagonal, families = [], []
    pending, words, required, charges = [], set(), set(), set()
    for index, block in enumerate(blocks):
        if all(set(word) <= set("IZ") for word in block["basis_words"]):
            diagonal.append([index])
            continue
        charge = SDP.u1_charge(block["basis_words"][0])
        if charge in charges or words.intersection(block["basis_words"]):
            raise SDPCertificateRepairFailed(
                "explicit U(1) projection requires charge-complete nonoverlapping families in block order")
        pending.append(index)
        charges.add(charge)
        words.update(block["basis_words"])
        for word in block["basis_words"]:
            required.update("".join(letters) for letters in product(
                *("+-" if letter in "+-" else letter for letter in word)))
        if words == required:
            families.append(pending)
            pending, words, required, charges = [], set(), set(), set()
    if pending:
        raise SDPCertificateRepairFailed("explicit U(1) projection family is not closed under Pauli basis change")
    return families + diagonal


def _charge_proposal_in_pauli_basis(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
    progress=None,
):
    """Apply ``G_pauli = T^dagger G_charge T`` to an untrusted float proposal."""
    body = problem["body"]
    pauli_bases, real_parts, imaginary_parts = [], [], []
    groups = _charge_projection_groups(problem)
    for ordinal, group in enumerate(groups, 1):
        if progress is not None:
            progress("exact projection: charge-to-Pauli family=%d/%d start" % (ordinal, len(groups)))
        pauli_words, pauli_gram = _charge_group_in_pauli_basis(
            problem, hamiltonian, proposal, group)
        pauli_bases.append(pauli_words)
        real_parts.append(pauli_gram.real.tolist())
        imaginary_parts.append(pauli_gram.imag.tolist())
        if progress is not None:
            progress("exact projection: charge-to-Pauli family=%d/%d done words=%d" %
                     (ordinal, len(groups), len(pauli_words)))
    pauli_problem = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=body["energy_scope"], gram_bases=pauli_bases,
        number_localizing=body.get("number_localizing", False),
        number_hopping_localizing=body.get("number_hopping_localizing"),
        number_neutral_degree=body.get("number_neutral_degree"),
        sparse_multipliers=body.get("sparse_multipliers",False),
        stationarity_probes=SDP.problem_stationarity_probes(problem))
    converted = dict(proposal)
    converted["gram_real_parts"] = real_parts
    converted["gram_imaginary_parts"] = imaginary_parts
    return pauli_problem, converted


def _charge_group_in_pauli_basis(problem, hamiltonian, proposal, group):
    import numpy as np
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    charge_words = [word for index in group for word in body["gram_blocks"][index]["basis_words"]]
    pauli_words = sorted({
        pauli_word
        for word in charge_words
        for pauli_word in SDP.gram_basis_operator(
            word, field, charge_graded=True)
    })
    if len(charge_words) != len(pauli_words):
        raise SDPCertificateRepairFailed(
            "U(1) basis change is not a square dimension-preserving transformation")
    declared_charge_words = set(charge_words)
    selected_sites = _charge_site_indices(problem, hamiltonian)
    reverse_words = {
        charge_word
        for pauli_word in pauli_words
        for charge_word in SDP.pauli_word_in_u1_basis(
            pauli_word, selected_sites, field)
    }
    if reverse_words != declared_charge_words:
        raise SDPCertificateRepairFailed(
            "explicit U(1) Gram bases are not closed under the exact Pauli basis change")
    pauli_index = {word: ordinal for ordinal, word in enumerate(pauli_words)}
    transformation = np.zeros((len(charge_words), len(pauli_words)), dtype=complex)
    row = 0
    full_charge_gram = np.zeros((len(charge_words), len(charge_words)), dtype=complex)
    offset = 0
    for index in group:
        block = body["gram_blocks"][index]
        real = proposal["gram_real_parts"][index]
        imaginary = proposal["gram_imaginary_parts"][index]
        size = len(block["basis_words"])
        block_matrix = np.asarray(real, dtype=float) + 1j * np.asarray(imaginary, dtype=float)
        if block_matrix.shape != (size, size):
            raise SDPCertificateRepairFailed("numerical charge Gram block has the wrong shape")
        full_charge_gram[offset:offset + size, offset:offset + size] = block_matrix
        for word in block["basis_words"]:
            for pauli_word, (real_coefficient, imaginary_coefficient) in SDP.gram_basis_operator(
                    word, field, charge_graded=True).items():
                transformation[row, pauli_index[pauli_word]] = (
                    real_coefficient.to_float() + 1j * imaginary_coefficient.to_float())
            row += 1
        offset += size
    pauli_gram = transformation.conj().T @ full_charge_gram @ transformation
    return pauli_words, pauli_gram


def _pauli_gram_in_charge_blocks(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    pauli_problem: dict[str, object],
    pauli_real,
    pauli_imaginary,
):
    """Exactly twirl the Pauli projection groups into the declared charge blocks.

    If ``v_pauli = S v_charge``, this computes the equal-charge diagonal of
    ``S^dagger G_pauli S``.  Dropping unequal-charge entries is exact U(1)
    averaging.  Because the represented operator is U(1)-invariant, the
    polynomial identity is unchanged.
    """
    field = PH.hamiltonian_field(hamiltonian)
    zero = (field.zero(), field.zero())
    selected_sites = _charge_site_indices(problem, hamiltonian)
    group_of_block = {block: group for group, blocks in enumerate(_charge_projection_groups(problem))
                      for block in blocks}
    group_sources = []
    for pauli_block in pauli_problem["body"]["gram_blocks"]:
        sources = {}
        for index, pauli_word in enumerate(pauli_block["basis_words"]):
            for charge_word, coefficient in SDP.pauli_word_in_u1_basis(
                    pauli_word, selected_sites, field).items():
                sources.setdefault(charge_word, []).append((index, coefficient))
        group_sources.append(sources)
    real_parts, imaginary_parts = [], []
    for ordinal, block in enumerate(problem["body"]["gram_blocks"]):
        group = group_of_block[ordinal]
        sources = group_sources[group]
        words = block["basis_words"]
        size = len(words)
        exact_real = [[field.zero() for _ in range(size)] for _ in range(size)]
        exact_imaginary = [[field.zero() for _ in range(size)] for _ in range(size)]
        for row, left_word in enumerate(words):
            for column, right_word in enumerate(words):
                value = zero
                for left_index, left_coefficient in sources[left_word]:
                    conjugate_left = (left_coefficient[0], -left_coefficient[1])
                    for right_index, right_coefficient in sources[right_word]:
                        gram_entry = (
                            pauli_real[group][left_index][right_index],
                            pauli_imaginary[group][left_index][right_index],
                        )
                        value = _complex_add(
                            value,
                            _complex_multiply(
                                _complex_multiply(conjugate_left, gram_entry),
                                right_coefficient,
                            ),
                        )
                exact_real[row][column], exact_imaginary[row][column] = value
        real_parts.append(exact_real)
        imaginary_parts.append(exact_imaginary)
    return real_parts, imaginary_parts


def _initial_shift(real_parts, imaginary_parts, field, denominator_limit):
    minimum = min(
        _min_eigenvalue_real_embedding(real, imaginary)
        for real, imaginary in zip(real_parts, imaginary_parts, strict=True)
    )
    epsilon = field.embed(Fraction(
        math.ceil((max(-minimum, 0.0) * 1.25 + 1e-15) * denominator_limit * 1000),
        denominator_limit * 1000,
    ))
    return epsilon or field.embed(Fraction(1, denominator_limit))


def _repair_pauli_psd(real_parts, imaginary_parts, lower, field, denominator_limit, cap, progress=None):
    """Repair ordinary unitary-Pauli blocks independently."""
    shift_total = field.zero()
    iterations = 0
    for ordinal, (real, imaginary) in enumerate(zip(real_parts, imaginary_parts, strict=True)):
        n = len(real)
        epsilon = None
        block_iterations = 0                      # the cap is per block: every block may need its own shift
        while not SDP.exact_hermitian_psd(real, imaginary, progress=progress):
            iterations += 1
            block_iterations += 1
            if block_iterations > cap:
                raise SDPCertificateRepairFailed(
                    "Gram block %d could not be made positive semidefinite within the per-block repair cap" % ordinal)
            if epsilon is None:
                epsilon = _initial_shift([real], [imaginary], field, denominator_limit)
            else:
                epsilon = epsilon * 2
            for i in range(n):
                real[i][i] = real[i][i] + epsilon
            shift_total = shift_total + epsilon * n
            lower = lower - epsilon * n
    return real_parts, imaginary_parts, lower, shift_total, iterations


def _repair_charge_psd(problem, hamiltonian, real_parts, imaginary_parts, lower,
                       field, denominator_limit, cap, progress=None):
    """Repair independent charge-complete families, paying their exact squares.

    A charged word is not unitary: a separate shift of just one charged
    block need not be scalar. Within each complete +/- family, expand ALL
    diagonal squares exactly and require a positive multiple of identity.
    This avoids charging every local cone for another family's PSD defect.
    The repair cap applies per family, as the Pauli cap applies per block.
    """
    identity = "I" * len(hamiltonian["body"]["subject"]["site_labels"])
    shift_total = field.zero()
    iterations = 0
    families = _charge_projection_groups(problem)
    for ordinal, group in enumerate(families):
        if progress is not None:
            progress("exact repair: charge family=%d/%d diagonal expansion start" % (ordinal+1,len(families)))
        expansion = {}
        for index in group:
            for word in problem["body"]["gram_blocks"][index]["basis_words"]:
                operator = SDP.gram_basis_operator(word,field,charge_graded=True)
                adjoint = {w:(r,-i) for w,(r,i) in operator.items()}
                for w,(r,i) in PH.pauli_sum_product(adjoint,operator,field).items():
                    old_r,old_i = expansion.get(w,(field.zero(),field.zero()))
                    expansion[w] = (old_r+r,old_i+i)
        expansion = {w:value for w,value in expansion.items() if value[0] or value[1]}
        if set(expansion) != {identity} or expansion[identity][1] or expansion[identity][0] <= 0:
            raise SDPCertificateRepairFailed(
                "charge-family diagonal squares did not replay as a positive scalar identity")
        scalar = expansion[identity][0]
        group_real = [real_parts[index] for index in group]
        group_imaginary = [imaginary_parts[index] for index in group]
        epsilon = None
        family_iterations = 0
        while any(not SDP.exact_hermitian_psd(real, imaginary, progress=progress)
                  for real, imaginary in zip(group_real,group_imaginary,strict=True)):
            iterations += 1
            family_iterations += 1
            if family_iterations > cap:
                raise SDPCertificateRepairFailed(
                    "charge family %d exceeded the per-family PSD repair cap" % ordinal)
            epsilon = (_initial_shift(group_real,group_imaginary,field,denominator_limit)
                       if epsilon is None else epsilon*2)
            for real in group_real:
                for index in range(len(real)):
                    real[index][index] = real[index][index]+epsilon
            paid = epsilon*scalar
            shift_total = shift_total+paid
            lower = lower-paid
        if progress is not None:
            progress("exact repair: charge family=%d/%d done shifts=%d" %
                     (ordinal+1,len(families),family_iterations))
    return real_parts, imaginary_parts, lower, shift_total, iterations


def _sector_diagonal_costs(problem, hamiltonian):
    """Prove each ordinary block's diagonal sum is scalar modulo scope equalities.

    Only subspace-annihilating, diagonal operators enter: stationarity and
    ground-state optimality are NOT sector identities. Exact column reduction
    keeps an explicit identity S_b = s_b I + sum_k alpha_bk C_k; an unresolved
    sum is unsupported, never approximated by its expectation in a test state.
    """
    if problem["body"]["energy_scope"]["kind"] != SDP.SCOPE_U1_SECTOR:
        raise SDPCertificateRepairFailed("sector-diagonal repair requires a number sector")
    if SDP.ordinary_gram_block_count(problem) != len(problem["body"]["gram_blocks"]):
        raise SDPCertificateRepairFailed("sector-diagonal costs apply only to ordinary SOS blocks")
    identity = "I"*len(hamiltonian["body"]["subject"]["site_labels"])
    operators = SDP.problem_constraint_operators(problem,hamiltonian)
    selected = [i for i,(metadata,operator) in enumerate(zip(problem["body"]["constraint_operators"],operators))
                if metadata["role"] == SDP.CONSTRAINT_ROLE and all(set(w) <= set("IZ") for w in operator)]
    vectors = [{identity:Fraction(1)}]+[{w:v.as_rational() for w,v in operators[i].items()} for i in selected]
    def subtract(target, vector, coefficient):
        for w,v in vector.items():
            value = target.get(w,Fraction(0))-coefficient*v
            if value: target[w] = value
            else: target.pop(w,None)
    pivots = {}
    for j,vector in enumerate(vectors):
        reduced = dict(vector)
        coordinates = [Fraction(int(i == j)) for i in range(len(vectors))]
        for pivot,(polynomial,coefficients) in sorted(pivots.items()):
            value = reduced.get(pivot,Fraction(0))
            subtract(reduced,polynomial,value)
            coordinates = [a-value*b for a,b in zip(coordinates,coefficients)]
        if reduced:
            pivot = min(reduced)
            value = reduced[pivot]
            pivots[pivot] = ({w:v/value for w,v in reduced.items()},[v/value for v in coordinates])
    costs = []
    for block in problem["body"]["gram_blocks"]:
        expansion = {}
        for word in block["basis_words"]:
            operator = SDP.gram_basis_operator(word,PH.RATIONAL_FIELD,charge_graded=True)
            adjoint = {w:(r,-i) for w,(r,i) in operator.items()}
            for w,(r,i) in PH.pauli_sum_product(adjoint,operator,PH.RATIONAL_FIELD).items():
                if i:
                    raise SDPCertificateRepairFailed("diagonal square expansion is not Hermitian")
                expansion[w] = expansion.get(w,Fraction(0))+r.as_rational()
        reduced = {w:v for w,v in expansion.items() if v}
        coordinates = [Fraction(0)]*len(vectors)
        for pivot,(polynomial,coefficients) in sorted(pivots.items()):
            value = reduced.get(pivot,Fraction(0))
            subtract(reduced,polynomial,value)
            coordinates = [a+value*b for a,b in zip(coordinates,coefficients)]
        if reduced or coordinates[0] < 0:
            raise SDPCertificateRepairFailed("block diagonal sum is not a nonnegative scalar modulo declared scope equalities")
        # Replay the polynomial identity independently of the elimination state.
        replay = {}
        for coefficient,vector in zip(coordinates,vectors):
            subtract(replay,vector,-coefficient)
        if replay != {w:v for w,v in expansion.items() if v}:
            raise SDPCertificateRepairFailed("sector diagonal decomposition did not replay")
        costs.append((coordinates[0],dict(zip(selected,coordinates[1:]))))
    return costs


def _repair_sector_charge_psd(problem, hamiltonian, real, imaginary, multipliers, lower,
                              field, denominator_limit, cap, progress=None):
    costs = _sector_diagonal_costs(problem,hamiltonian)
    paid,iterations = field.zero(),0
    for b,((scalar,coefficients),matrix,imag) in enumerate(zip(costs,real,imaginary,strict=True)):
        if progress:
            progress("sector-diagonal repair: block=%d/%d exact_sector_cost=%s start" % (b+1,len(costs),scalar))
        shifts,epsilon = 0,None
        while not SDP.exact_hermitian_psd(matrix,imag,progress=progress):
            shifts += 1; iterations += 1
            if shifts > cap:
                raise SDPCertificateRepairFailed("sector charge block exceeded the per-block repair cap")
            epsilon = (_initial_shift([matrix],[imag],field,denominator_limit) if epsilon is None else 2*epsilon)
            for i in range(len(matrix)):
                matrix[i][i] += epsilon
            lower -= epsilon*scalar
            paid += epsilon*scalar
            # H-L-mu*C gains epsilon*(scalar I + alpha C) on its left.
            for k,alpha in coefficients.items():
                multipliers[k] -= epsilon*alpha
        if progress:
            progress("sector-diagonal repair: block=%d/%d done shifts=%d" % (b+1,len(costs),shifts))
    return real,imaginary,multipliers,lower,paid,iterations


def exact_certificate_from_proposal(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
    *,
    denominator_limit: int = DEFAULT_DENOMINATOR_LIMIT,
    repair_iteration_cap: int = MAX_REPAIR_ITERATIONS,
    sector_diagonal_repair: bool = False,
    progress=None,
) -> tuple[dict[str, object], dict[str, object], dict[str, object]]:
    """Round, project exactly, repair positivity, and return certificate evidence."""
    SDP.validate_sdp_problem(problem, hamiltonian)
    if type(denominator_limit) is not int or denominator_limit < 1:
        raise SDPCertificateRepairFailed("denominator_limit must be a positive integer")
    if type(repair_iteration_cap) is not int or repair_iteration_cap < 1:
        raise SDPCertificateRepairFailed("repair_iteration_cap must be a positive integer")
    field = PH.hamiltonian_field(hamiltonian)
    charge_graded = SDP.basis_policy_is_u1_charge_graded(
        problem["body"]["basis_policy"]["kind"])
    if type(sector_diagonal_repair) is not bool or (sector_diagonal_repair and not charge_graded):
        raise SDPCertificateRepairFailed("sector_diagonal_repair requires a U(1)-graded problem")
    def observe(message):
        if progress is not None:
            try:
                progress(message)
            except Exception:
                pass
    ordinary_problem, ordinary_proposal = problem, proposal
    fixed_real, fixed_imaginary, offset = [], [], {}
    extra_iterations = 0
    start = SDP.ordinary_gram_block_count(problem)
    if start < len(problem["body"]["gram_blocks"]):
        # PSD multipliers of D cannot be shifted by paying a scalar trace.
        # Freeze their EXACT repaired matrices first and absorb their full
        # operator expansion in the ordinary SOHS affine correction below.
        observe("exact projection: ground-state PSD multipliers rationalization start")
        for re, im in zip(proposal["gram_real_parts"][start:], proposal["gram_imaginary_parts"][start:], strict=True):
            n = len(re)
            fixed_real.append([[_rationalize((re[r][c]+re[c][r])/2, field, denominator_limit)
                                for c in range(n)] for r in range(n)])
            fixed_imaginary.append([[_rationalize((im[r][c]-im[c][r])/2, field, denominator_limit)
                                     for c in range(n)] for r in range(n)])
        # Only the matrix repair is used here; its fictitious unitary-Pauli
        # energy accounting is discarded and replaced by the D expansion.
        fixed_real, fixed_imaginary, _, _, extra_iterations = _repair_pauli_psd(
            fixed_real, fixed_imaginary, field.zero(), field, denominator_limit,
            repair_iteration_cap, progress=observe)
        partial = {"body": dict(problem["body"], gram_blocks=problem["body"]["gram_blocks"][start:])}
        expansion = SDP._expand_grams(partial, list(zip(fixed_real, fixed_imaginary)), field,
                                      hamiltonian=hamiltonian)
        if any(i for r, i in expansion.values()):
            raise SDPCertificateRepairFailed("optimality multiplier expansion is not Hermitian")
        offset = {w: r for w, (r, _) in expansion.items() if r}
        ordinary_problem = SDP.compile_sdp_problem(
            hamiltonian, energy_scope=problem["body"]["energy_scope"],
            gram_bases=[b["basis_words"] for b in problem["body"]["gram_blocks"][:start]],
            u1_charge_graded=charge_graded,
            number_localizing=problem["body"].get("number_localizing", False),
            number_hopping_localizing=problem["body"].get("number_hopping_localizing"),
            number_neutral_degree=problem["body"].get("number_neutral_degree"),
            sparse_multipliers=problem["body"].get("sparse_multipliers",False),
            stationarity_probes=SDP.problem_stationarity_probes(problem))
        ordinary_proposal = dict(proposal, gram_real_parts=proposal["gram_real_parts"][:start],
                                  gram_imaginary_parts=proposal["gram_imaginary_parts"][:start])
    observe("exact projection: charge-to-Pauli transform start")
    projection_problem, projection_proposal = (
        _charge_proposal_in_pauli_basis(ordinary_problem, hamiltonian, ordinary_proposal, progress=observe)
        if charge_graded else (ordinary_problem, ordinary_proposal)
    )
    observe("exact projection: rationalization and affine correction start")
    pauli_real, pauli_imaginary, multipliers, lower, absorbed = _rationalize_and_absorb_pauli(
        projection_problem, hamiltonian, projection_proposal, denominator_limit, fixed_operator_offset=offset)
    if charge_graded:
        observe("exact projection: inverse basis transform and U(1) twirl start")
        real_parts, imaginary_parts = _pauli_gram_in_charge_blocks(
            ordinary_problem, hamiltonian, projection_problem,
            pauli_real, pauli_imaginary)
        if sector_diagonal_repair:
            real_parts, imaginary_parts, multipliers, lower, shift_total, iterations = _repair_sector_charge_psd(
                ordinary_problem,hamiltonian,real_parts,imaginary_parts,multipliers,lower,
                field,denominator_limit,repair_iteration_cap,progress=observe)
        else:
            real_parts, imaginary_parts, lower, shift_total, iterations = _repair_charge_psd(
                ordinary_problem, hamiltonian, real_parts, imaginary_parts, lower,
                field, denominator_limit, repair_iteration_cap, progress=observe)
    else:
        real_parts, imaginary_parts, lower, shift_total, iterations = _repair_pauli_psd(
            pauli_real, pauli_imaginary, lower, field,
            denominator_limit, repair_iteration_cap, progress=observe)
    observe("exact projection and PSD repair done; certificate assembly start")
    real_parts += fixed_real
    imaginary_parts += fixed_imaginary
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, lower, real_parts, imaginary_parts=imaginary_parts,
        multipliers=multipliers,
        method="%s:%s" % (NUMERICAL_METHOD_PREFIX, proposal["solver"]))
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate, progress=observe)
    log = {
        "solver": proposal["solver"],
        "solver_status": proposal["solver_status"],
        "numerical_objective": proposal["objective"],
        "certified_lower_bound_float": lower.to_float(),
        "residual_absorptions": absorbed,
        "psd_repair_iterations": iterations,
        "ground_state_psd_repair_iterations": extra_iterations,
        "psd_repair_cap_scope": ("sector-charge-block" if sector_diagonal_repair else
                                 "charge-complete-family" if charge_graded else "pauli-block"),
        "psd_diagonal_shift_total": shift_total.to_float(),
        "controls": list(proposal.get("controls", [])) + [
            {"name": "denominator_limit", "semantic_role": CONTROL_ROLES["denominator_limit"], "value": denominator_limit},
            {"name": "repair_iteration_cap", "semantic_role": CONTROL_ROLES["repair_iteration_cap"], "value": repair_iteration_cap},
        ] + ([{"name":"sector_diagonal_repair","semantic_role":"search_control","value":True}]
             if sector_diagonal_repair else []),
        "u1_charge_twirling_replayed": charge_graded,
        "solver_output_trusted": False,
    }
    return certificate, receipt, log


def refine_charge_certificate(hamiltonian, problem, certificate, *, target_lower_bound,
                              denominator_limit=DEFAULT_DENOMINATOR_LIMIT,
                              repair_iteration_cap=MAX_REPAIR_ITERATIONS, sector_diagonal_repair=False, progress=None):
    """Polish a reopened exact certificate without restarting its SDP solve.

    Subtract a scalar identity from ALL Gram blocks and increase L by the
    exactly expanded diagonal sum. The polynomial identity is unchanged,
    but PSD may fail. Independent charge-family repair (or opt-in exact
    per-charge sector repair) restores PSD, then
    full replay decides the candidate. The target is a search parameter,
    never an assumed bound or eigenvalue. A weaker candidate cannot replace
    the valid incumbent. No partial solver or verifier state is resumed.
    """
    def observe(message):
        if progress is not None:
            try:
                progress(message)
            except Exception:
                pass
    if (type(denominator_limit) is not int or denominator_limit < 1
            or type(repair_iteration_cap) is not int or repair_iteration_cap < 1):
        raise SDPCertificateRepairFailed("refinement requires positive integer rounding and per-family repair controls")
    if type(sector_diagonal_repair) is not bool:
        raise SDPCertificateRepairFailed("sector_diagonal_repair must be Boolean")
    observe("certificate refinement: incumbent full replay start")
    if SDP.ordinary_gram_block_count(problem) != len(problem["body"]["gram_blocks"]):
        raise SDPCertificateRepairFailed("charge refinement does not implement ground-state PSD multiplier shifts")
    incumbent_receipt = SDP.verify_sdp_certificate(hamiltonian,problem,certificate,progress=observe)
    if incumbent_receipt["body"]["status"] != SDP.STATUS_CERTIFIED_LOWER:
        raise SDPCertificateRepairFailed("refinement input certificate did not replay")
    observe("certificate refinement: incumbent full replay done; exact shift start")
    if not SDP.basis_policy_is_u1_charge_graded(problem["body"]["basis_policy"]["kind"]):
        raise SDPCertificateRepairFailed("charge refinement requires a declared U(1)-graded problem")
    field = PH.hamiltonian_field(hamiltonian)
    old_lower = PH.parse_scalar(certificate["body"]["lower_bound"],field)
    target = field.embed(target_lower_bound)
    if target < old_lower:
        raise SDPCertificateRepairFailed("refinement target must not lower the incumbent")
    diagonal = SDP.uniform_gram_diagonal_expansion(problem,hamiltonian)
    identity = "I"*len(hamiltonian["body"]["subject"]["site_labels"])
    if set(diagonal) != {identity} or diagonal[identity][1] or diagonal[identity][0] <= 0:
        raise SDPCertificateRepairFailed("refinement diagonal shift is not a positive scalar identity")
    delta = (target-old_lower)/diagonal[identity][0]
    real = [[[PH.parse_scalar(v,field) for v in row] for row in block["real_part"]]
            for block in certificate["body"]["gram_matrices"]]
    imaginary = [[[PH.parse_scalar(v,field) for v in row] for row in block["imaginary_part"]]
                 for block in certificate["body"]["gram_matrices"]]
    for matrix in real:
        for i in range(len(matrix)):
            matrix[i][i] = matrix[i][i]-delta
    multipliers = [PH.parse_scalar(v,field) for v in certificate["body"]["multipliers"]]
    observe("certificate refinement: exact shift done; PSD repair start")
    if sector_diagonal_repair:
        real,imaginary,multipliers,lower,paid,iterations = _repair_sector_charge_psd(
            problem,hamiltonian,real,imaginary,multipliers,target,field,denominator_limit,repair_iteration_cap,progress=observe)
    else:
        real,imaginary,lower,paid,iterations = _repair_charge_psd(
            problem,hamiltonian,real,imaginary,target,field,denominator_limit,repair_iteration_cap,progress=observe)
    candidate = SDP.build_gram_certificate(hamiltonian,problem,lower,real,imaginary_parts=imaginary,
        multipliers=multipliers,
        method="exact-sector-charge-certificate-refinement-v1" if sector_diagonal_repair else
               "exact-charge-family-certificate-refinement-v1")
    observe("certificate refinement: candidate full replay start")
    receipt = SDP.verify_sdp_certificate(hamiltonian,problem,candidate,progress=observe)
    if receipt["body"]["status"] != SDP.STATUS_CERTIFIED_LOWER:
        raise SDPCertificateRepairFailed("refined certificate failed exact replay")
    improved = lower > old_lower
    observe("certificate refinement: candidate full replay done; incumbent_improved=%s" % improved)
    return (candidate if improved else certificate, receipt if improved else incumbent_receipt, {
        "source_certificate_id":certificate["certificate_id"], "target_lower_bound":target.to_json(),
        "candidate_lower_bound":lower.to_json(), "incumbent_improved":improved,
        "psd_diagonal_shift_total":paid.to_float(), "psd_repair_iterations":iterations,
        "psd_repair_cap_scope":"sector-charge-block" if sector_diagonal_repair else "charge-complete-family",
        "repair_iteration_cap":repair_iteration_cap,
        "denominator_limit":denominator_limit, "numerical_solve_repeated":False,
    })


def certify_numerically(
    hamiltonian: dict[str, object],
    *,
    energy_scope: dict[str, object] | None = None,
    pauli_weight_max: int | None = None,
    gram_bases: Sequence[Sequence[str]] | None = None,
    u1_charge_graded: bool = False,
    number_localizing: bool = False,
    number_hopping_localizing: str | None = None,
    number_neutral_degree: int | None = None,
    stationarity_probes=(),
    ground_state_psd_bases=(),
    su2_graded: bool = False,
    real_gram: bool = False,
    solver: str = DEFAULT_SOLVER,
    denominator_limit: int = DEFAULT_DENOMINATOR_LIMIT,
    solver_tolerance: float = 1e-9,
    sector_diagonal_repair: bool = False,
) -> dict[str, object]:
    """Compile, solve numerically, round and repair, and replay exactly in one call."""
    problem = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=energy_scope, pauli_weight_max=pauli_weight_max,
        gram_bases=gram_bases, u1_charge_graded=u1_charge_graded,
        number_localizing=number_localizing, number_hopping_localizing=number_hopping_localizing,
        number_neutral_degree=number_neutral_degree,stationarity_probes=stationarity_probes, ground_state_psd_bases=ground_state_psd_bases)
    proposal = solve_relaxation(problem, hamiltonian, solver=solver, solver_tolerance=solver_tolerance,
                                real_gram=real_gram, su2_graded=su2_graded)
    certificate, receipt, log = exact_certificate_from_proposal(
        problem, hamiltonian, proposal, denominator_limit=denominator_limit,
        sector_diagonal_repair=sector_diagonal_repair)
    if pauli_weight_max is not None:
        log["controls"].append({"name": "pauli_weight_max", "semantic_role": CONTROL_ROLES["pauli_weight_max"], "value": pauli_weight_max})
    if u1_charge_graded:
        log["controls"].append({"name": "u1_charge_graded", "semantic_role": CONTROL_ROLES["u1_charge_graded"], "value": True})
    return {"problem": problem, "certificate": certificate, "receipt": receipt, "log": log}
# ---------------------------------------------------------------------------
# Untrusted integer Krylov proposal; exact SOS-multiplier replay is separate
# ---------------------------------------------------------------------------

def _krylov_observe(progress,message):
    if progress is not None:
        try:progress(message)
        except Exception:pass


def _modular_berlekamp_massey(sequence, prime):
    current=[1];previous=[1];degree=0;distance=1;last=1
    for ordinal,value in enumerate(sequence):
        discrepancy=(value+sum(current[j]*sequence[ordinal-j] for j in range(1,degree+1)))%prime
        if not discrepancy:distance+=1;continue
        saved=current[:];factor=discrepancy*pow(last,-1,prime)%prime
        current += [0]*max(0,len(previous)+distance-len(current))
        for j,v in enumerate(previous):current[j+distance]=(current[j+distance]-factor*v)%prime
        if 2*degree<=ordinal:
            degree=ordinal+1-degree;previous=saved;last=discrepancy;distance=1
        else:distance+=1
        current += [0]*max(0,degree+1-len(current))
    current += [0]*max(0,degree+1-len(current))
    return list(reversed(current[:degree+1]))


def propose_krylov_annihilator(system, *, max_primes=32, progress=None):
    """Modular trace recurrence proposes an integer polynomial; exact Horner checks it."""
    import numpy as np
    import scipy.sparse as sparse
    from math import isqrt
    if type(max_primes) is not int or max_primes<1:raise ValueError("positive operational prime budget required")
    rows=system["rows"];dimension=len(rows);identity=system["identity"]
    matrix=sparse.csr_matrix((np.array([v for row in rows for j,v in row],dtype=np.int64),
        ([r for r,row in enumerate(rows) for j,v in row],[j for row in rows for j,v in row])),
        shape=(dimension,dimension))
    max_row=max(sum(abs(v) for j,v in row) for row in rows)
    modulus=1;coefficients=[];degree=-1;old_centered=None;candidate_prime=1000000009
    for ordinal in range(1,max_primes+1):
        candidate_prime-=2
        while any(candidate_prime%d==0 for d in range(3,isqrt(candidate_prime)+1,2)):
            candidate_prime-=2
        prime=candidate_prime
        if max_row*(prime-1)>=2**63:raise SDPCertificateRepairFailed("modular Krylov integer accumulation exceeds int64")
        vector=np.zeros(dimension,dtype=np.int64);vector[identity]=1;sequence=[]
        _krylov_observe(progress,"Krylov modular trace prime=%d/%d moments=0/%d" % (ordinal,max_primes,2*dimension))
        for step in range(2*dimension):
            sequence.append(int(vector[identity]));vector=(matrix @ vector)%prime
        _krylov_observe(progress,"Krylov modular trace prime=%d/%d moments=%d/%d done" % (
            ordinal,max_primes,2*dimension,2*dimension))
        polynomial=_modular_berlekamp_massey(sequence,prime);current_degree=len(polynomial)-1
        if current_degree<degree:continue
        if current_degree>degree:
            degree=current_degree;modulus=1;coefficients=[0]*(degree+1);old_centered=None
        inverse=pow(modulus,-1,prime)
        coefficients=[a+modulus*((b-a)*inverse%prime) for a,b in zip(coefficients,polynomial)]
        modulus*=prime
        centered=[v if v<=modulus//2 else v-modulus for v in coefficients]
        _krylov_observe(progress,"Krylov modular recurrence prime=%d/%d degree=%d modulus_bits=%d" % (
            ordinal,max_primes,degree,modulus.bit_length()))
        if centered==old_centered or modulus.bit_length()>degree*(system["coefficient_norm"]+1).bit_length()+2:
            if SDP.krylov_annihilator_replays(system,centered,progress=progress):
                return centered,{"modular_primes":ordinal,"operational_prime_budget":max_primes,"modulus_bits":modulus.bit_length(),"annihilator_degree":degree}
        old_centered=centered
    raise SDPCertificateRepairFailed("Krylov operational prime budget exhausted without an exact annihilator")


def _rational_polynomial_divmod(numerator, denominator):
    numerator=list(map(Fraction,numerator));denominator=list(map(Fraction,denominator))
    if not denominator or not denominator[-1]:raise ValueError("nonzero polynomial divisor required")
    quotient=[Fraction(0)]*max(0,len(numerator)-len(denominator)+1)
    while numerator and len(numerator)>=len(denominator):
        offset=len(numerator)-len(denominator);factor=numerator[-1]/denominator[-1];quotient[offset]=factor
        for j,v in enumerate(denominator):numerator[offset+j]-=factor*v
        while numerator and not numerator[-1]:numerator.pop()
    return quotient,numerator


def krylov_jacobi_recurrence(polynomial, *, progress=None):
    """Exact backwards Euclid from monic p and p'/degree; refuse collapsed degrees."""
    degree=len(polynomial)-1
    if degree<1 or polynomial[-1]!=1:raise ValueError("positive-degree monic annihilator required")
    current=list(map(Fraction,polynomial))
    previous=[Fraction(j*polynomial[j],degree) for j in range(1,degree+1)]
    diagonal=[Fraction(0)]*degree;lower=[Fraction(0)]*(degree-1)
    for k in range(degree-1,-1,-1):
        if k%8==0:_krylov_observe(progress,"Krylov rational Jacobi completed_degrees=%d/%d" % (degree-k,degree))
        quotient,remainder=_rational_polynomial_divmod(current,previous)
        if len(quotient)!=2 or quotient[1]!=1:
            raise SDPCertificateRepairFailed("Krylov Euclid quotient lost its exact monic linear form")
        diagonal[k]=-quotient[0]
        if k==0:
            if remainder:raise SDPCertificateRepairFailed("Krylov Euclid terminal is not constant")
            break
        if len(remainder)!=k or remainder[-1]>=0:
            raise SDPCertificateRepairFailed("Krylov annihilator does not give a positive full-degree Jacobi recurrence")
        beta=-remainder[-1];lower[k-1]=beta
        current,previous=previous,[-v/beta for v in remainder]
    return diagonal,lower


def complete_particle_sos_proposal(hamiltonian, *, energy_scope,
                                  target_width=Fraction(1,10**6), progress=None):
    """Untrusted Cholesky bisection of the complete fixed-particle Gram.

    This is the full fixed-number hierarchy. It does not use a numerical
    reference, eigenvalue or eigenvector; exact PSD is checked separately.
    """
    import numpy as np
    width=Fraction(target_width)
    if width<=0: raise SDPCertificateRepairFailed("particle SOS target width must be positive")
    real,imaginary=SDP.complete_particle_sos_gram(hamiltonian,energy_scope=energy_scope,progress=progress)
    matrix=np.array([[complex(a.to_float(),b.to_float()) for a,b in zip(ar,br)]
                     for ar,br in zip(real,imaginary)],dtype=np.complex128)
    if not np.all(np.isfinite(matrix)):
        raise SDPCertificateRepairFailed("particle SOS numerical Gram has nonfinite entries")
    diagonal=np.real(np.diag(matrix)); d=len(diagonal)
    lo=float(np.min(diagonal-(np.sum(np.abs(matrix),axis=1)-np.abs(diagonal))))-1.0
    hi=float(np.min(diagonal)); identity=np.eye(d)
    if not math.isfinite(lo) or not lo<hi:
        raise SDPCertificateRepairFailed("particle SOS Cholesky search has no finite bracket")
    try: np.linalg.cholesky(matrix-lo*identity)
    except np.linalg.LinAlgError as exc:
        raise SDPCertificateRepairFailed("particle SOS numerical lower endpoint failed Cholesky") from exc
    steps=0
    _krylov_observe(progress,"complete particle SOS numerical Cholesky start dimension=%d" % d)
    while hi-lo>float(width):
        mid=(hi+lo)/2
        if mid==lo or mid==hi:
            raise SDPCertificateRepairFailed("particle SOS requested width exceeds numerical resolution")
        try: np.linalg.cholesky(matrix-mid*identity);lo=mid
        except np.linalg.LinAlgError: hi=mid
        steps+=1
        if steps%8==0:_krylov_observe(progress,"complete particle SOS numerical Cholesky steps=%d" % steps)
    # Exact rational slack is a proposal choice, not a bound on floating error.
    # The complete exact verifier must accept the resulting Gram independently.
    bound=Fraction.from_float(lo)-width
    _krylov_observe(progress,"complete particle SOS numerical Cholesky return steps=%d dimension=%d" % (steps,d))
    return bound,{"basis_word_count":d,"cholesky_bisection_steps":steps,
                  "target_width":str(width),"proposed_lower_bound":str(bound),
                  "representation":"equivalent-to-complete-fixed-number-space"}


def krylov_sos_multiplier_proposal(system, *, target_width=Fraction(1,10**6), max_primes=32, progress=None):
    """Exact spectral-algebra proposal with SOS multiplier; no numerical reference input."""
    target_width=Fraction(target_width)
    if target_width<=0:raise ValueError("positive physical energy width required")
    polynomial,diagnostics=propose_krylov_annihilator(system,max_primes=max_primes,progress=progress)
    _krylov_observe(progress,"Krylov rational Jacobi construction start degree=%d" % (len(polynomial)-1))
    diagonal,lower=krylov_jacobi_recurrence(polynomial,progress=progress)
    if SDP.krylov_recurrence_polynomial(diagonal,lower)!=list(map(Fraction,polynomial)):
        raise SDPCertificateRepairFailed("Krylov Jacobi recurrence changed the exact annihilator")
    _krylov_observe(progress,"Krylov rational Jacobi construction complete degree=%d" % len(diagonal))
    left=Fraction(-system["coefficient_norm"]-1);right=-left
    while not SDP.krylov_positive_pivots(diagonal,lower,left):left*=2
    if SDP.krylov_positive_pivots(diagonal,lower,right):
        raise SDPCertificateRepairFailed("Krylov annihilator conflicts with the exact operator norm bound")
    steps=0
    while right-left>target_width*system["scale"]:
        midpoint=(left+right)/2;steps+=1
        if SDP.krylov_positive_pivots(diagonal,lower,midpoint):left=midpoint
        else:right=midpoint
        if steps%8==0:_krylov_observe(progress,"Krylov exact bound bisection completed_steps=%d" % steps)
    diagnostics.update(bisection_steps=steps,target_width=str(target_width),
        original_pauli_coordinates=system["pauli_words"],retained_operator_dimension=len(system["rows"]))
    return diagonal,lower,left/system["scale"],diagnostics
