"""Full adjoint SU(2) reduction of explicitly declared Pauli operator spans.

Each nonidentity site carries spin one under conjugation, not spin one half.
On each declared support, exact rational highest-weight kernels decompose the
FULL tensor product of these spin-one spaces. All multiplicities and magnetic
components are retained. No many-body Hilbert matrix, ground spin, or ED data
is used. Numerical congruences are untrusted; final bounds still require the
ordinary exact certificate replay.

For a highest weight h of spin J let q_r=ad(S_-)^r h/r!. Its invariant Gram
form is sum_r q_r^dag G_J q_r/binom(2J,r). This avoids introducing square-root
Clebsch--Gordan coefficients in exact assembly. Every multiplicity matrix is
an unrestricted Hermitian PSD variable.
"""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, sqrt, lcm
import time

import exact_real_field_candidate as RF
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


def _ladder(polynomial, raising):
    # '-' is physical S_+=(X+iY)/2; '+' is physical S_-.
    rules = {"Z": ("-", -2), "+": ("Z", 1)} if raising else {"Z": ("+", 2), "-": ("Z", -1)}
    result = {}
    for word, value in polynomial.items():
        for i, letter in enumerate(word):
            if letter in rules:
                replacement, factor = rules[letter]
                target = word[:i] + replacement + word[i+1:]
                result[target] = result.get(target, F(0)) + factor * value
    return {w: v for w, v in result.items() if v}


def _nullspace(matrix, columns):
    """Complete rational RREF nullspace, including an empty target space."""
    a = [[F(v) for v in row] for row in matrix]
    pivots = []
    for column in range(columns):
        pivot = next((r for r in range(len(pivots), len(a)) if a[r][column]), None)
        if pivot is None:
            continue
        row = len(pivots)
        a[row], a[pivot] = a[pivot], a[row]
        scale = a[row][column]
        a[row] = [v / scale for v in a[row]]
        for r in range(len(a)):
            if r != row and a[r][column]:
                factor = a[r][column]
                a[r] = [v - factor*u for v, u in zip(a[r], a[row])]
        pivots.append(column)
    vectors = []
    for free in sorted(set(range(columns)) - set(pivots)):
        vector = [F(0)] * columns
        vector[free] = F(1)
        for r, pivot in enumerate(pivots):
            vector[pivot] = -a[r][free]
        vectors.append(vector)
    return vectors


def _inner(left, right):
    return sum(v*right.get(w, 0)*F(1, 2**(w.count("+")+w.count("-"))) for w, v in left.items())


@lru_cache(maxsize=None)
def highest_weight_templates(support_size):
    """Exact local irreps, with complete dimensions and ladder identities checked."""
    if type(support_size) is not int or support_size < 0:
        raise ValueError("nonnegative integer support size required")
    weights = {}
    for letters in product("-Z+", repeat=support_size):
        word = "".join(letters)
        weights.setdefault(word.count("-")-word.count("+"), []).append(word)
    result = []
    for spin in range(support_size+1):
        source, target = weights.get(spin, []), weights.get(spin+1, [])
        images = [_ladder({w: F(1)}, True) for w in source]
        kernel = _nullspace([[im.get(w, 0) for im in images] for w in target], len(source))
        orthogonal = []
        for vector in kernel:
            highest = {w: v for w, v in zip(source, vector) if v}
            for previous in orthogonal:
                projection = _inner(highest, previous) / _inner(previous, previous)
                highest = {w: highest.get(w, 0)-projection*previous.get(w, 0)
                           for w in set(highest) | set(previous)}
                highest = {w: v for w, v in highest.items() if v}
            if not highest or _ladder(highest, True):
                raise RuntimeError("highest-weight kernel did not replay")
            orthogonal.append(highest)
            components = [highest]
            for r in range(1, 2*spin+1):
                component = {w: v/r for w, v in _ladder(components[-1], False).items()}
                if _ladder(component, True) != {w: (2*spin-r+1)*v for w, v in components[-1].items()}:
                    raise RuntimeError("SU(2) ladder identity failed")
                if _inner(component, component) != comb(2*spin, r)*_inner(highest, highest):
                    raise RuntimeError("SU(2) magnetic-component norm failed")
                components.append(component)
            if _ladder(components[-1], False):
                raise RuntimeError("SU(2) lowest-weight boundary failed")
            result.append((spin, tuple(components)))
    if sum(2*j+1 for j, _ in result) != 3**support_size:
        raise RuntimeError("incomplete SU(2) operator-space decomposition")
    return tuple(result)


def require_invariant_operator(operator, site_count, field):
    for letter in "XYZ":
        total_spin = {PH.pauli_word(site_count, {i: letter}): (field.one(), field.zero())
                      for i in range(site_count)}
        if PH.pauli_sum_commutator(operator, total_spin, field):
            raise ValueError("full SU(2) reduction requires exact spin-rotation invariance")


def operator_irreps(basis, *, charge_graded=False):
    """Return exact conjugate coefficient columns of every q_r on every support."""
    if not basis or len(set(basis)) != len(basis):
        raise ValueError("SU(2) requires a nonempty distinct Pauli basis")
    n = len(basis[0])
    alphabet = "IZ+-" if charge_graded else "IXYZ"
    if any(len(w) != n or any(a not in alphabet for a in w) for w in basis):
        raise ValueError("SU(2) reduction requires the declared complete operator alphabet")
    index = {w: i for i, w in enumerate(basis)}
    supports = sorted({tuple(i for i, a in enumerate(w) if a != "I") for w in basis})
    result = {}
    field = PH.RATIONAL_FIELD
    for support in supports:
        expected = {"".join(dict(zip(support, letters)).get(i, "I") for i in range(n))
                    for letters in product("Z+-" if charge_graded else "XYZ", repeat=len(support))}
        if not expected <= index.keys():
            raise ValueError("declared Pauli span is not closed under full SU(2) on a support")
        for spin, components in highest_weight_templates(len(support)):
            columns = []
            for component in components:
                column = {}
                for local_word, factor in component.items():
                    # Construct the ladder word before its exact Pauli expansion.
                    letters = ["I"]*n
                    for site, symbol in zip(support, local_word):
                        letters[site] = symbol
                    word = "".join(letters)
                    if charge_graded:
                        column[index[word]] = (factor, F(0))
                        continue
                    for pauli, (real, imaginary) in SDP.gram_basis_operator(word, field, charge_graded=True).items():
                        a, b = column.get(index[pauli], (F(0), F(0)))
                        column[index[pauli]] = (a+factor*real.as_rational(), b-factor*imaginary.as_rational())
                columns.append({i: z for i, z in column.items() if z[0] or z[1]})
            result.setdefault(spin, []).append(columns)
    return result


def _complex_product(left, right):
    a,b = left; c,d = right
    return a*c-b*d, a*d+b*c


def _add_column(target, source, factor):
    for i, value in source.items():
        a,b = _complex_product(value, factor)
        c,d = target.get(i, (F(0), F(0)))
        value = c+a, d+b
        if any(value): target[i] = value
        else: target.pop(i, None)


def _column_inner(left, right):
    a,b = F(0),F(0)
    for i,(x,y) in left.items():
        u,v = right.get(i,(F(0),F(0)))
        a += x*u+y*v; b += x*v-y*u
    return a,b


def _translation_irreps(basis, irreps, problem, hamiltonian, shape, *, progress=None, expected_dimension=None):
    """Exact character projection of ALL SU(2) highest-weight multiplicities.

    Site permutations commute with both spin ladders. Select a complete
    independent projected highest-weight basis per momentum/support orbit,
    applying the same linear combinations to every magnetic component.
    Characters of order dividing twelve live exactly in QQ(sqrt(3), i).
    Both nonreal momenta are retained as independent Hermitian cones.
    """
    if (not isinstance(shape,(tuple,list)) or len(shape) not in (2,3)
            or any(type(v) is not int or v < 1 for v in shape)):
        raise ValueError("joint SU(2) translation shape needs positive lattice dimensions")
    lx,ly=shape[:2]; cells=shape[2] if len(shape)==3 else 1
    n=len(basis[0]); order=lcm(lx,ly)
    if lx*ly*cells != n or 12 % order:
        raise ValueError("joint SU(2) translations require matching sites and order dividing twelve")
    field=PH.hamiltonian_field(hamiltonian)
    if field.depth:
        raise ValueError("joint SU(2) translations currently require rational Hamiltonian coefficients")
    coordinates=[(x,y) for y in range(ly) for x in range(lx)]
    permutations=[[cells*((x+dx)%lx+lx*((y+dy)%ly))+a
                   for x,y in coordinates for a in range(cells)] for dx,dy in coordinates]
    def permute(word, permutation):
        result=["I"]*n
        for i,a in enumerate(word): result[permutation[i]]=a
        return "".join(result)
    coefficients={t["pauli_word"]:PH.parse_scalar(t["coefficient"],field)
                  for t in hamiltonian["body"]["subject"]["terms"]}
    operators=SDP.problem_constraint_operators(problem,hamiltonian)
    signed={tuple(sorted((w,sign*v) for w,v in op.items())) for op in operators for sign in (1,-1)}
    index={w:i for i,w in enumerate(basis)}
    actions=[]
    for permutation in permutations:
        if {permute(w,permutation):v for w,v in coefficients.items()} != coefficients:
            raise ValueError("joint SU(2) Hamiltonian is not translation invariant")
        if any(tuple(sorted((permute(w,permutation),v) for w,v in op.items())) not in signed for op in operators):
            raise ValueError("joint SU(2) constraint family is not translation invariant")
        if any(permute(w,permutation) not in index for w in basis):
            raise ValueError("joint SU(2) operator span is not translation invariant")
        actions.append([index[permute(w,permutation)] for w in basis])
    exact_field=RF.quadratic_field(3)
    root=exact_field.embed(3).square_root()/2
    half=F(1,2)
    roots=((1,0),(root,half),(half,root),(0,1),(-half,root),(-root,half),
           (-1,0),(-root,-half),(-half,-root),(0,-1),(half,-root),(root,-half))
    result=[]
    for spin,channels in sorted(irreps.items()):
        groups={}
        for channel in channels:
            first=next(iter(channel[0]))
            support=tuple(i for i,a in enumerate(basis[first]) if a!="I")
            orbit=min(tuple(sorted(permutation[i] for i in support)) for permutation in permutations)
            groups.setdefault(orbit,[]).append(channel)
        for kx,ky in coordinates:
            selected=[]
            factors=[roots[(12*(kx*x*ly+ky*y*lx)//(lx*ly))%12] for x,y in coordinates]
            for group in groups.values():
                independent=[]
                for channel in group:
                    projected=[{} for _ in channel]
                    for action,factor in zip(actions,factors):
                        for column,target in zip(channel,projected):
                            _add_column(target,{action[i]:v for i,v in column.items()},factor)
                    for previous in independent:
                        norm,zero=_column_inner(previous[0],previous[0])
                        if zero or norm <= 0: raise RuntimeError("invalid exact character norm")
                        a,b=_column_inner(previous[0],projected[0])
                        for target,column in zip(projected,previous):
                            _add_column(target,column,(-a/norm,-b/norm))
                    if not projected[0]:
                        if any(projected): raise RuntimeError("zero highest weight has a nonzero descendant")
                        continue
                    # Replay both translation generators, for every component.
                    for shift in ((1%lx,0),(0,1%ly)):
                        g=coordinates.index(shift); a,b=factors[g]
                        for column in projected:
                            expected={}; _add_column(expected,column,(a,-b))
                            if {actions[g][i]:v for i,v in column.items()} != expected:
                                raise RuntimeError("exact SU(2) character action did not replay")
                    independent.append(projected)
                selected.extend(independent)
            if selected: result.append((spin,(kx,ky),selected))
            if progress is not None:
                progress("SU(2) characters: spin=%d momentum=(%d,%d) multiplicity=%d" %
                         (spin,kx,ky,len(selected)))
    if sum((2*j+1)*len(channels) for j,k,channels in result) != (len(basis) if expected_dimension is None else expected_dimension):
        raise RuntimeError("joint SU(2)/translation decomposition omitted operator dimensions")
    return result


def _local_scalar_ground_congruences(blocks, site_count, shape, start_cone):
    """All local spin-zero channels, with complete translation-family averaging."""
    from itertools import combinations
    bases=[b["basis_words"] for b in blocks]
    columns=[]
    for block,basis in zip(blocks,bases):
        if block.get("quadratic_form")!=SDP.GROUND_STATE_FORM:
            raise ValueError("local scalar proposal requires ground-optimality form")
        support=tuple(i for i in range(site_count) if any(w[i]!="I" for w in basis))
        if len(support)!=4:raise ValueError("local scalar ground proposal requires four-site support")
        expected={"".join(dict(zip(support,letters)).get(i,"I") for i in range(site_count))
                  for letters in product("IZ+-",repeat=4)
                  if letters!=("I",)*4 and letters.count("+")==letters.count("-")}
        if set(basis)!=expected:raise ValueError("local scalar ambient span must be complete neutral nonidentity words")
        index={w:i for i,w in enumerate(basis)};channels=[]
        for degree in (2,3,4):
            for sites in combinations(support,degree):
                for spin,components in highest_weight_templates(degree):
                    if spin:continue
                    column={}
                    for word,value in components[0].items():
                        full="".join(dict(zip(sites,word)).get(i,"I") for i in range(site_count))
                        column[index[full]]=(value,F(0))
                    channels.append(column)
        if len(channels)!=13:raise RuntimeError("incomplete four-site scalar channels")
        columns.append(channels)
    if shape is None:
        return [[(c,F(1))] for c in columns], [[start_cone+i] for i in range(len(blocks))], [13]*len(blocks)
    lx,ly=shape[:2];cells=shape[2] if len(shape)==3 else 1
    actions=[[cells*((x+dx)%lx+lx*((y+dy)%ly))+a
              for y in range(ly) for x in range(lx) for a in range(cells)]
             for dy in range(ly) for dx in range(lx)]
    def translate(word,action):
        out=["I"]*site_count
        for i,a in enumerate(word):out[action[i]]=a
        return "".join(out)
    fingerprints={tuple(sorted(basis)):i for i,basis in enumerate(bases)}
    if len(fingerprints)!=len(bases):raise ValueError("duplicate local scalar ambient blocks")
    result=[[] for _ in blocks];ids=[[] for _ in blocks];sizes=[];unseen=set(range(len(blocks)))
    while unseen:
        representative=min(unseen);basis=bases[representative];mapped=[]
        for action in actions:
            words=[translate(w,action) for w in basis]
            if tuple(sorted(words)) not in fingerprints:
                raise ValueError("local scalar block family is not translation closed")
            target=fingerprints[tuple(sorted(words))]
            index={w:i for i,w in enumerate(bases[target])}
            mapped.append((target,[index[w] for w in words]))
        orbit={target for target,_ in mapped}
        unseen.difference_update(orbit)
        weight=F(len(orbit),len(actions))  # exact stabilizer average
        cone=start_cone+len(sizes);sizes.append(13)
        for target,positions in mapped:
            result[target].append(([{positions[r]:v for r,v in column.items()}
                                    for column in columns[representative]],weight))
            ids[target].append(cone)
    return result,ids,sizes


def scalar_pair_commutant(hamiltonian):
    """Complete rational kernel of [H,K] on all scalar spin-pair operators."""
    from itertools import combinations
    field=PH.hamiltonian_field(hamiltonian)
    if field.depth:raise ValueError("scalar pair commutant requires rational couplings")
    n=len(hamiltonian["body"]["subject"]["site_labels"])
    h=PH.hamiltonian_pauli_sum(hamiltonian)
    require_invariant_operator(h,n,field)
    pairs=list(combinations(range(n),2))
    operators=[{PH.pauli_word(n,{i:a,j:a}):(field.one(),field.zero()) for a in "XYZ"} for i,j in pairs]
    images=[PH.pauli_sum_commutator(h,q,field) for q in operators]
    if any(re for image in images for re,im in image.values()):raise RuntimeError("non-Hermitian scalar pair commutator")
    words=sorted({w for image in images for w in image})
    matrix=[[image.get(w,(field.zero(),field.zero()))[1].as_rational() for image in images] for w in words]
    result=[]
    for vector in _nullspace(matrix,len(pairs)):
        operator={w:(coefficient*re,field.zero()) for coefficient,q in zip(vector,operators)
                  for w,(re,im) in q.items() if coefficient}
        if PH.pauli_sum_commutator(h,operator,field):raise RuntimeError("scalar pair commutant failed exact replay")
        result.append(operator)
    return result


def _quotient_scalar_conserved_kernel(sectors, basis, problem, hamiltonian):
    """Remove conserved scalar-pair channels modulo exact stationarity terms.

    Every pair-scalar K commuting with H satisfies D(K,K)=0. An invertible
    change of probe basis exposes the full conserved space; its complementary
    principal Gram is PSD. All cross terms move to checked free operators.
    Conversely a quotient Gram injects with zero conserved rows/columns.
    """
    from itertools import combinations
    field=PH.hamiltonian_field(hamiltonian);n=len(basis[0]);index={w:i for i,w in enumerate(basis)}
    if field.depth:raise ValueError("Hamiltonian D kernel quotient requires rational couplings")
    h=PH.hamiltonian_pauli_sum(hamiltonian)
    def key(operator):return tuple(sorted((w,v.value) for w,v in operator.items() if v))
    operators={key(op) for op in SDP.problem_constraint_operators(problem,hamiltonian)}
    coordinates=[];positions=[(s,c) for s,(_,_,channels) in enumerate(sectors) for c in range(len(channels))]
    conserved=scalar_pair_commutant(hamiltonian)
    for k in conserved:
        kernel={}
        for i,j in combinations(range(n),2):
            q={PH.pauli_word(n,{i:a,j:a}):(field.one(),field.zero()) for a in "XYZ"}
            coefficient=k.get(PH.pauli_word(n,{i:"Z",j:"Z"}),(field.zero(),field.zero()))[0]
            if coefficient:
                for a,b,value in (("Z","Z",1),("+","-",2),("-","+",2)):
                    letters=["I"]*n;letters[i]=a;letters[j]=b
                    kernel[index["".join(letters)]]=(value*coefficient.as_rational(),F(0))
            entry=SDP.gram_quadratic_entry(k,q,field,hamiltonian_sum=h)
            for part in (0,1):
                required={w:-4*v[part] for w,v in entry.items() if v[part]}
                if required and key(required) not in operators:
                    raise ValueError("conserved D kernel quotient requires both exact cross-term stationarity operators")
        remaining=dict(kernel);coefficients=[]
        for spin,momentum,channels in sectors:
            for channel in channels:
                column=channel[0];overlap=_column_inner(column,kernel)
                norm,imaginary=_column_inner(column,column)
                if imaginary or norm<=0:raise RuntimeError("invalid exact scalar channel norm")
                factor=(overlap[0]/norm,overlap[1]/norm)
                if factor[1]:raise ValueError("conserved kernel quotient requires real trivial-character coordinates")
                value=factor[0].as_rational() if isinstance(factor[0],RF.Scalar) else factor[0]
                coefficients.append(value)
                if value:
                    if momentum not in (None,(0,0)):
                        raise ValueError("conserved scalar kernel is not in the trivial translation character")
                    _add_column(remaining,column,(-value,F(0)))
        if remaining:raise RuntimeError("conserved kernel failed complete scalar-pair reconstruction")
        coordinates.append(coefficients)
    # Exact pivot columns choose a complementary set of original channels.
    selected=set();rank=0
    for c in range(len(positions)):
        pivot=next((r for r in range(rank,len(coordinates)) if coordinates[r][c]),None)
        if pivot is None:continue
        coordinates[rank],coordinates[pivot]=coordinates[pivot],coordinates[rank]
        value=coordinates[rank][c];coordinates[rank]=[v/value for v in coordinates[rank]]
        for r in range(len(coordinates)):
            if r!=rank and coordinates[r][c]:
                value=coordinates[r][c];coordinates[r]=[a-value*b for a,b in zip(coordinates[r],coordinates[rank])]
        selected.add(positions[c]);rank+=1
    if rank!=len(conserved):raise RuntimeError("conserved scalar kernel rank was lost")
    return [
        (spin,momentum,[channel for c,channel in enumerate(channels) if (s,c) not in selected])
        for s,(spin,momentum,channels) in enumerate(sectors)
        if any((s,c) not in selected for c in range(len(channels)))]


def su2_congruences(problem, hamiltonian, *, translation_shape=None, progress=None, scalar_ground_probes=False,
                    scalar_ground_kernel=False):
    """Exact rational congruences and positive weights; never assume a singlet.

    scalar_ground_probes explicitly selects global spin-pair probes and,
    when declared, all scalars on local four-site neutral D blocks.
    Reduction is lossless within each explicitly restricted scalar span.
    """
    if type(scalar_ground_probes) is not bool:
        raise ValueError("scalar_ground_probes must be Boolean")
    if type(scalar_ground_kernel) is not bool or (scalar_ground_kernel and not scalar_ground_probes):
        raise ValueError("scalar_ground_kernel requires scalar ground probes")
    if problem["body"]["energy_scope"]["kind"] != SDP.SCOPE_GLOBAL:
        raise ValueError("full SU(2) requires a spin-invariant scope, not a fixed Sz/number sector")
    field = PH.hamiltonian_field(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    if scalar_ground_probes and any(SDP.pauli_weight(t["pauli_word"])>2 for t in hamiltonian["body"]["subject"]["terms"]):
        raise ValueError("scalar-pair proposal is qualified for two-local Hamiltonians")
    require_invariant_operator(PH.hamiltonian_pauli_sum(hamiltonian), n, field)
    # Scalar constraints are a qualified supported subdomain. Non-scalar
    # constraint multiplets require an explicit closure map, not silent loss.
    for operator in SDP.problem_constraint_operators(problem, hamiltonian):
        require_invariant_operator({w: (v, field.zero()) for w, v in operator.items()}, n, field)
    exact, cone_ids, sizes, spins = [], [], [], []
    charge_graded = SDP.basis_policy_is_u1_charge_graded(problem["body"]["basis_policy"]["kind"])
    if charge_graded:
        all_blocks = problem["body"]["gram_blocks"]
        ordinary_count=SDP.ordinary_gram_block_count(problem)
        blocks=all_blocks[:ordinary_count]
        if scalar_ground_probes:
            if len(all_blocks)<ordinary_count+1:
                raise ValueError("scalar proposal requires a global pair ground-optimality block")
        elif ordinary_count!=len(all_blocks):
            raise ValueError("joint SU(2)/charge reduction requires ordinary blocks unless scalar-pair probes are declared")
        charges = [SDP.u1_charge(b["basis_words"][0]) for b in blocks]
        if len(set(charges)) != len(charges):
            raise ValueError("joint SU(2)/charge reduction requires one shared block per charge")
        basis = [w for b in blocks for w in b["basis_words"]]
        positions = [(b, i) for b, block in enumerate(blocks) for i in range(len(block["basis_words"]))]
        irreps = operator_irreps(basis, charge_graded=True)
        sectors = (_translation_irreps(basis, irreps, problem, hamiltonian, translation_shape, progress=progress)
                   if translation_shape is not None else [(j, None, c) for j,c in sorted(irreps.items())])
        exact, cone_ids = [[] for _ in blocks], [[] for _ in blocks]
        for spin, momentum, channels in sectors:
            cone = len(sizes)
            sizes.append(len(channels)); spins.append(spin)
            for r in range(2*spin+1):
                target = charges.index(r-spin)
                columns = []
                for channel in channels:
                    column = {}
                    for original, value in channel[r].items():
                        b, i = positions[original]
                        if b != target:
                            raise RuntimeError("SU(2) magnetic component crossed its exact charge block")
                        column[i] = value
                    columns.append(column)
                exact[target].append((columns, F(1, comb(2*spin,r))))
                cone_ids[target].append(cone)
        if scalar_ground_probes:
            from itertools import combinations
            ground=all_blocks[ordinary_count]
            if ground.get("quadratic_form")!=SDP.GROUND_STATE_FORM:
                raise ValueError("scalar-pair proposal requires the ground-optimality form")
            basis=ground["basis_words"]; index={w:i for i,w in enumerate(basis)}
            channels=[];expected=set()
            for i,j in combinations(range(n),2):
                column={}
                for a,b,value in (("Z","Z",1),("+","-",2),("-","+",2)):
                    word=["I"]*n;word[i]=a;word[j]=b;word="".join(word)
                    expected.add(word)
                    if word not in index:raise ValueError("scalar-pair ambient block is incomplete")
                    column[index[word]]=(F(value),F(0))
                channels.append([column])
            if set(basis)!=expected:raise ValueError("scalar-pair ambient block has undeclared probes")
            # An explicit proposal restriction: 3*C(n,2) ambient neutral words
            # contain C(n,2) independent invariant dot-product probes. This is
            # not an equivalence to unrestricted ground-D on all ambient words.
            sectors=(_translation_irreps(basis,{0:channels},problem,hamiltonian,translation_shape,
                        progress=progress,expected_dimension=len(channels)) if translation_shape is not None
                     else [(0,None,channels)])
            if scalar_ground_kernel:
                before=sum(len(group) for _,_,group in sectors)
                sectors=_quotient_scalar_conserved_kernel(sectors,basis,problem,hamiltonian)
                if progress is not None:progress("scalar-pair ground kernel: conserved_directions=%d removed; full free-operator lift checked" %
                                                (before-sum(len(group) for _,_,group in sectors)))
            matrices=[];ids=[]
            for spin,momentum,group in sectors:
                ids.append(len(sizes));sizes.append(len(group));spins.append(0)
                matrices.append(([channel[0] for channel in group],F(1)))
            exact.append(matrices);cone_ids.append(ids)
            if progress is not None:
                progress("scalar-pair ground proposal: probes=%d ambient_words=%d; explicit restriction" %
                         (len(channels),len(basis)))
            local=all_blocks[ordinary_count+1:]
            if local:
                matrices,ids,local_sizes=_local_scalar_ground_congruences(local,n,translation_shape,len(sizes))
                exact.extend(matrices);cone_ids.extend(ids);sizes.extend(local_sizes);spins.extend([0]*len(local_sizes))
                if progress is not None:
                    progress("local scalar ground proposal: blocks=%d probes_per_block=13 ambient_words_per_block=69 shared_cones=%d" %
                             (len(local),len(local_sizes)))
        return exact, cone_ids, sizes, spins
    if scalar_ground_probes:
        raise ValueError("scalar-pair proposal requires charge-graded ordinary and ground blocks")
    if translation_shape is not None:
        raise ValueError("joint SU(2)/translation reduction currently requires shared charge blocks")
    for block in problem["body"]["gram_blocks"]:
        matrices, ids = [], []
        for spin, channels in sorted(operator_irreps(block["basis_words"]).items()):
            cone = len(sizes)
            sizes.append(len(channels))
            spins.append(spin)
            for r in range(2*spin+1):
                matrices.append(([channel[r] for channel in channels], F(1, comb(2*spin, r))))
                ids.append(cone)
        exact.append(matrices)
        cone_ids.append(ids)
    return exact, cone_ids, sizes, spins


@lru_cache(maxsize=65536)
def _weighted_outer(lr,li,rr,ri,weight):
    return weight*(lr*rr+li*ri), weight*(li*rr-lr*ri)


@lru_cache(maxsize=65536)
def _coefficient_product(left,right):
    return left*right


def packed_gram_map(blocks, variable_index, exact, cone_ids, sizes, *, progress=None):
    """All original Hermitian entries as exact rational reduced coordinates."""
    offsets, count = [], 0
    for m in sizes:
        offsets.append(count)
        count += m*m
    result = [{} for _ in variable_index]
    for b, (block, matrices, ids) in enumerate(zip(blocks, exact, cone_ids)):
        if progress is not None:
            progress("SU(2) exact Gram map blocks=%d/%d start" % (b, len(blocks)))
        n = len(block["basis_words"])
        last_observed=time.monotonic()
        pairs=n*(n+1)//2
        for component,((columns, weight), cone) in enumerate(zip(matrices, ids)):
            m = sizes[cone]
            row_entries = [[] for _ in range(n)]
            for c, column in enumerate(columns):
                for r, value in column.items():
                    row_entries[r].append((c, value))
            for r in range(n):
                if progress is not None and r%32==0 and time.monotonic()-last_observed >= 2:
                    progress("SU(2) exact Gram map block=%d/%d completed_pairs=%d/%d" %
                             (b+1,len(blocks),component*pairs+r*n-r*(r-1)//2,len(matrices)*pairs))
                    last_observed=time.monotonic()
                for c in range(r, n):
                    for a, (lr, li) in row_entries[r]:
                        for d, (rr, ri) in row_entries[c]:
                            i, j = min(a, d), max(a, d)
                            real_col = offsets[cone] + i*m-i*(i+1)//2+j
                            re, im = _weighted_outer(lr,li,rr,ri,weight)
                            contributions = [(real_col, re, im)]
                            if a != d:
                                imaginary_col = offsets[cone]+m*(m+1)//2+i*(m-1)-i*(i-1)//2+j-i-1
                                sign = 1 if a < d else -1
                                contributions.append((imaginary_col, -sign*im, sign*re))
                            for col, re, im in contributions:
                                for part, value in ((SDP.GRAM_PART_REAL, re), (SDP.GRAM_PART_IMAGINARY, im)):
                                    if value and (r != c or part == SDP.GRAM_PART_REAL):
                                        entries = result[variable_index[b, r, c, part]]
                                        entries[col] = entries[col]+value if col in entries else value
        if progress is not None:
            progress("SU(2) exact Gram map blocks=%d/%d done" % (b+1,len(blocks)))
    for row in result:
        for i in [i for i,v in row.items() if not v]: del row[i]
    return result, count


def assemble_system(problem, hamiltonian, variable_index, packed, count, *, progress=None):
    """Cancel transformed coefficient rows exactly BEFORE conversion to floats."""
    import scipy.sparse as sparse
    field = PH.hamiltonian_field(hamiltonian)
    rows, columns, values = [], [], []
    rational = field.depth == 0
    for row_index, equation in enumerate(problem["body"]["coefficient_constraints"]):
        if progress is not None and row_index % 1024 == 0:
            progress("SU(2) exact coefficient rows=%d/%d" % (row_index, len(problem["body"]["coefficient_constraints"])))
        entries = {}
        for term in equation["gram_terms"]:
            key = (term["block"], term["row"], term["column"], term["part"])
            coefficient = PH.as_scalar(term["coefficient"], field)
            coefficient = coefficient.as_rational() if rational else coefficient
            for col, value in packed[variable_index[key]].items():
                term_value=_coefficient_product(coefficient,value)
                entries[col] = entries[col]+term_value if col in entries else term_value
        for col, value in entries.items():
            if value:
                rows.append(row_index)
                columns.append(col)
                values.append(value.to_float() if isinstance(value,RF.Scalar) else float(value))
    return sparse.csr_matrix((values, (rows, columns)), shape=(len(problem["body"]["coefficient_constraints"]), count))


def invariant_row_orbits(problem, hamiltonian, translation_shape):
    """Exact signed Pauli-row orbits of the already qualified joint Gram span.

    Proper signed axis permutations are a subgroup of adjoint SU(2).
    Together with lattice translations they make all rows in a signed orbit
    equal on every joint Gram variable. The caller must pass the same frozen
    translation shape used to qualify its character congruences. A negative stabilizer, or an absent
    Pauli row in the full original expansion, proves that orbit identically
    zero. Every original equation is assigned and its exact RHS is checked.
    Free-operator columns are not Gram variables: the caller must separately
    average and check each such column against these signed row identities.
    """
    from itertools import permutations
    field=PH.hamiltonian_field(hamiltonian)
    if field.depth or problem["body"]["energy_scope"]["kind"]!=SDP.SCOPE_GLOBAL:
        raise ValueError("invariant row folding requires rational global scope")
    n=len(hamiltonian["body"]["subject"]["site_labels"])
    require_invariant_operator(PH.hamiltonian_pauli_sum(hamiltonian),n,field)
    lx,ly=translation_shape[:2]; cells=translation_shape[2] if len(translation_shape)==3 else 1
    if lx*ly*cells!=n: raise ValueError("row orbit translation shape mismatch")
    positions=[(x,y,a) for y in range(ly) for x in range(lx) for a in range(cells)]
    translations=[[cells*((x+dx)%lx+lx*((y+dy)%ly))+a for x,y,a in positions]
                  for dy in range(ly) for dx in range(lx)]
    def translate(word,action):
        result=["I"]*n
        for i,a in enumerate(word):result[action[i]]=a
        return "".join(result)
    h={t["pauli_word"]:PH.parse_scalar(t["coefficient"],field).as_rational()
       for t in hamiltonian["body"]["subject"]["terms"]}
    if any({translate(w,t):v for w,v in h.items()}!=h for t in translations):
        raise ValueError("row orbit Hamiltonian is not translation invariant")
    rotations=[]
    for axes in permutations("XYZ"):
        parity=(-1)**sum(axes[i]>axes[j] for i in range(3) for j in range(i+1,3))
        for signs in product((-1,1),repeat=3):
            if signs[0]*signs[1]*signs[2]!=parity:continue
            rotations.append((str.maketrans(dict(zip("XYZ",axes))),dict(zip("XYZ",signs))))
    equations=problem["body"]["coefficient_constraints"]
    index={r["pauli_word"]:i for i,r in enumerate(equations)}
    if any(w not in index for w,value in h.items() if value):
        raise ValueError("complete coefficient table omits a Hamiltonian word")
    membership=[None]*len(equations);representatives=[];sizes=[];zero_rows=0
    for row,equation in enumerate(equations):
        if membership[row] is not None:continue
        word=equation["pauli_word"]; orbit={};zero=False
        for axes,signs in rotations:
            rotated=word.translate(axes)
            sign=(-1)**sum(word.count(a) for a in "XYZ" if signs[a]<0)
            for action in translations:
                target=translate(rotated,action)
                if target in orbit and orbit[target]!=sign:zero=True
                orbit[target]=sign
        if any(w not in index for w in orbit):zero=True
        present=[(index[w],sign) for w,sign in orbit.items() if w in index]
        target=-1 if zero else len(representatives)
        if not zero:
            representatives.append(row);sizes.append(len(present))
        reference=PH.as_scalar(equation["right_hand_side"],field).as_rational()
        bound=equation["lower_bound_coefficient"]
        for old,sign in present:
            rhs=PH.as_scalar(equations[old]["right_hand_side"],field).as_rational()
            coefficient=equations[old]["lower_bound_coefficient"]
            inconsistent = bool(rhs or coefficient) if zero else (rhs!=sign*reference or coefficient!=sign*bound)
            if inconsistent:
                raise ValueError("exact equation RHS violates proved invariant orbit")
            if membership[old] is not None:raise RuntimeError("overlapping signed row orbits")
            membership[old]=(target,0 if zero else sign)
        if zero:zero_rows+=len(present)
    if any(v is None for v in membership):raise RuntimeError("incomplete original row accounting")
    return {"membership":membership,"representatives":representatives,"sizes":sizes,
            "original_rows":len(equations),"zero_rows":zero_rows,
            "kind":"exact-proper-spin-rotations-and-lattice-translations"}


def assemble_joint_system(problem, hamiltonian, variable_index, exact, cone_ids, sizes, *, progress=None, row_orbits=None):
    """Stream every original equation through joint congruences over Q(sqrt(3)).

    A common denominator turns the entire accumulation into Python integer
    arithmetic. The two field components cancel separately before conversion
    to floats. No original Gram map or coefficient row is dropped.
    """
    import scipy.sparse as sparse
    field = PH.hamiltonian_field(hamiltonian)
    if field.depth != 0:
        raise ValueError("joint integer assembly requires rational Hamiltonian coefficients")
    root_field = RF.quadratic_field(3)
    def pair(value):
        if isinstance(value, RF.Scalar):
            if value.field.depth == 0:
                return value.as_rational(), F(0)
            if value.field != root_field:
                raise ValueError("joint coefficient outside Q(sqrt(3))")
            return value.value
        return F(value), F(0)
    def multiply(a, b):
        return a[0]*b[0]+3*a[1]*b[1], a[0]*b[1]+a[1]*b[0]
    def outer(left, right, weight):
        a,b = left; c,d = right
        ac,bd,bc,ad = multiply(a,c),multiply(b,d),multiply(b,c),multiply(a,d)
        return tuple(weight*x for x in (ac[0]+bd[0],ac[1]+bd[1],bc[0]-ad[0],bc[1]-ad[1]))
    offsets, count = [], 0
    for m in sizes:
        offsets.append(count); count += m*m
    # Intern field values once. RF.Scalar hashing serializes the full field;
    # neither that nor field arithmetic belongs in the pair accumulation loop.
    templates=[]; products={}; denominator=1
    for matrices, ids in zip(exact,cone_ids):
        group=[]
        for (columns,weight),cone in zip(matrices,ids):
            values=sorted({(pair(a),pair(b)) for column in columns for a,b in column.values()})
            index={v:i for i,v in enumerate(values)}
            table=[]
            for left in values:
                row=[]
                for right in values:
                    key=(left,right,weight)
                    if key not in products:
                        products[key]=outer(left,right,weight)
                        denominator=lcm(denominator,*(v.denominator for v in products[key]))
                    row.append(key)
                table.append(row)
            entries={}
            for c,column in enumerate(columns):
                for r,(a,b) in column.items():
                    entries.setdefault(r,[]).append((c,index[pair(a),pair(b)]))
            group.append((cone,entries,table))
        templates.append(group)
    products={k:tuple(int(v*denominator) for v in values) for k,values in products.items()}
    templates=[[(cone,entries,[[products[k] for k in row] for row in table])
                for cone,entries,table in group] for group in templates]
    equations=problem["body"]["coefficient_constraints"]
    coefficient_cache={}; coefficient_denominator=1
    for equation in equations:
        for term in equation["gram_terms"]:
            raw=term["coefficient"]; key=(raw["numerator"],raw["denominator"])
            if key not in coefficient_cache:
                value=PH.as_scalar(raw,field).as_rational()
                coefficient_cache[key]=value
                coefficient_denominator=lcm(coefficient_denominator,value.denominator)
    coefficient_cache={k:int(v*coefficient_denominator) for k,v in coefficient_cache.items()}
    incidence=[[] for _ in variable_index]
    for row,equation in enumerate(equations):
        target,sign=(row,1) if row_orbits is None else row_orbits["membership"][row]
        if target<0:continue  # Exact negative stabilizer or absent-row proof above.
        for term in equation["gram_terms"]:
            key=(term["block"],term["row"],term["column"],term["part"])
            raw=term["coefficient"]
            incidence[variable_index[key]].append((target,sign*coefficient_cache[raw["numerator"],raw["denominator"]]))
    if row_orbits is not None:
        # Different Pauli terms of one original Gram coordinate can land in
        # the same signed orbit. Combine them once before all congruences.
        for variable,links in enumerate(incidence):
            combined={}
            for row,value in links:combined[row]=combined.get(row,0)+value
            incidence[variable]=[(row,value) for row,value in combined.items() if value]
    result=[{} for _ in (equations if row_orbits is None else row_orbits["representatives"])]
    total=sum(len(entries)*(len(entries)+1)//2 for group in templates for _,entries,_ in group)
    completed=0; observed=time.monotonic()
    if progress is not None:
        progress("SU(2) streamed exact assembly start rows=%d active_pairs=%d columns=%d" % (len(equations),total,count))
    real_part,imaginary_part=SDP.GRAM_PART_REAL,SDP.GRAM_PART_IMAGINARY
    def add(links,col,a,b):
        # Separate rational and radical slots; arbitrary precision integers
        # prevent overflow regardless of the complete accumulation count.
        if not a and not b: return
        for row,coefficient in links:
            target=result[row]
            if a:
                key=2*col; target[key]=target.get(key,0)+coefficient*a
                if not target[key]: del target[key]
            if b:
                key=2*col+1; target[key]=target.get(key,0)+coefficient*b
                if not target[key]: del target[key]
    for block,group in enumerate(templates):
        for cone,entries,table in group:
            m=sizes[cone]; offset=offsets[cone]; active=sorted(entries)
            for ri,r in enumerate(active):
                for c in active[ri:]:
                    real_links=incidence[variable_index[block,r,c,real_part]]
                    imag_links=incidence[variable_index[block,r,c,imaginary_part]] if r!=c else ()
                    if not real_links and not imag_links:continue
                    for a,left in entries[r]:
                        for d,right in entries[c]:
                            i,j=min(a,d),max(a,d)
                            col=offset+i*m-i*(i+1)//2+j
                            re0,re1,im0,im1=table[left][right]
                            add(real_links,col,re0,re1); add(imag_links,col,im0,im1)
                            if a!=d:
                                col=offset+m*(m+1)//2+i*(m-1)-i*(i-1)//2+j-i-1
                                sign=1 if a<d else -1
                                add(real_links,col,-sign*im0,-sign*im1)
                                add(imag_links,col,sign*re0,sign*re1)
                completed+=len(active)-ri
                if progress is not None and time.monotonic()-observed>=2:
                    progress("SU(2) streamed exact assembly blocks=%d/%d active_pairs=%d/%d" %
                             (block+1,len(templates),completed,total))
                    observed=time.monotonic()
        if progress is not None:
            progress("SU(2) streamed exact assembly blocks=%d/%d active_pairs=%d/%d done" %
                     (block+1,len(templates),completed,total))
    rows=[]; columns=[]; values=[]; divisor=denominator*coefficient_denominator
    for row,entries in enumerate(result):
        for col in sorted({key//2 for key in entries}):
            a,b=entries.get(2*col,0),entries.get(2*col+1,0)
            rows.append(row); columns.append(col)
            row_divisor=divisor*(1 if row_orbits is None else row_orbits["sizes"][row])
            values.append(float(F(a,row_divisor))+sqrt(3)*float(F(b,row_divisor)))
    if progress is not None:
        progress("SU(2) streamed exact assembly done original_rows=%d retained_rows=%d columns=%d nonzero=%d" % (len(equations),len(result),count,len(values)))
    return sparse.csr_matrix((values,(rows,columns)),shape=(len(result),count))


def numerical_congruences(exact, cone_ids, sizes, *, basis_sizes=None):
    """Normalized floating coordinates AFTER exact coefficient cancellation."""
    import scipy.sparse as sparse
    scales = [None]*len(sizes)
    matrices = []
    for ordinal,(group, ids) in enumerate(zip(exact, cone_ids)):
        transformed = []
        n = (basis_sizes[ordinal] if basis_sizes is not None else
             1+max(r for columns, _ in group for column in columns for r in column))
        for (columns, weight), cone in zip(group, ids):
            if scales[cone] is None:
                norms = [sum(a*a+b*b for a,b in column.values()) for column in columns]
                scales[cone] = [1/sqrt(v.to_float() if isinstance(v,RF.Scalar) else float(v)) for v in norms]
            rows, cols, values = [], [], []
            for c, column in enumerate(columns):
                for r, (a, b) in column.items():
                    rows.append(r); cols.append(c)
                    values.append(complex(a.to_float() if isinstance(a,RF.Scalar) else float(a),
                                          b.to_float() if isinstance(b,RF.Scalar) else float(b))
                                  *sqrt(float(weight))*scales[cone][c])
            transformed.append(sparse.csr_matrix((values, (rows, cols)), shape=(n, sizes[cone])))
        matrices.append(transformed)
    packed_scale = []
    for scale in scales:
        m = len(scale)
        packed_scale.extend(scale[i]*scale[j] for i in range(m) for j in range(i, m))
        packed_scale.extend(scale[i]*scale[j] for i in range(m) for j in range(i+1, m))
    return matrices, packed_scale
