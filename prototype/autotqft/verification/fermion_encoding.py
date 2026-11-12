"""Exact centralizer and encoding checks for a fermionic interpretation.

The finite predicates here require an admitted unitary braided parent. The
joined centre entry discharges that premise. Neither a saved category verdict
nor proposed modular data is used to compute double braiding.
"""
from itertools import product

from autotqft.backends.cyclotomic import UndecidedArithmetic
from autotqft.verification.braid_capability import require
from autotqft.verification.fusion_braid_paths import FusionData


def fusion_closure(cat, generators):
    require(isinstance(generators, (list, tuple)) and generators
            and all(type(x) in (str, int) and x in cat.labels for x in generators),
            'known fusion generators required')
    closed = {cat.unit, *generators}
    while True:
        enlarged = closed | {z for x in closed for y in closed for z in cat.labels if cat.n(x,y,z)}
        if enlarged == closed:
            return [x for x in cat.labels if x in closed]
        closed = enlarged


def monodromy(centre, a, b):
    """Test the actual double exchange in every parent restriction block.

    The forgetful functor is faithful. Thus equality here tests the full
    morphism, including all multiplicity indices, without using an S entry.
    A nonzero quotient-algebra coordinate need not be nonzero at both roots:
    a negative identity witness must be a unit of that algebra.
    """
    k = centre.k
    examined = 0
    undecided = False
    for q in centre.parent.labels:
        size = len(centre.tensor_basis(a,b,q))
        if not size:
            continue
        forward, backward = centre.braid(a,b,q), centre.braid(b,a,q)
        by_middle = {}
        for (i,j), value in forward.items():
            by_middle.setdefault(i, []).append((j,value))
        actual = {}
        for (i,middle), value in backward.items():
            for j, other in by_middle.get(middle, []):
                actual[i,j] = actual.get((i,j), k.zero) + k.mul(value,other)
        for i,j in sorted(set(actual) | {(i,i) for i in range(size)}):
            residual = actual.get((i,j),k.zero) - (k.one if i == j else k.zero)
            examined += 1
            if residual:
                try:
                    k.inv(residual)
                except UndecidedArithmetic:
                    undecided = True
                    continue
                return {'trivial':False, 'checked_entries':examined,
                        'witness':{'parent_outcome':q, 'row':i, 'column':j,
                                   'identity_residual':k.encode(residual)}}
    if undecided:
        raise UndecidedArithmetic('double-braiding residual may vanish at a quadratic embedding')
    return {'trivial':True, 'checked_entries':examined}


def check_structure(centre, request, *, progress=None):
    """Derive a full fermion centralizer, conditional on category admission."""
    k, h = centre.k, request['fermion']
    require(type(h) in (str,int) and h in centre.labels and h != centre.unit,
            'a nonvacuum fermion label is required')
    require([(z,centre.n(h,h,z)) for z in centre.labels if centre.n(h,h,z)] == [(centre.unit,1)],
            'the selected object must square to the vacuum with multiplicity one')
    require(centre.R(h,h,centre.unit) == [[-k.one]], 'self-exchange is not fermionic')
    require(fusion_closure(centre,request['ambient_generators']) == list(centre.labels),
            'ambient generators do not generate the complete parent')
    checks = {}
    def check(a,b):
        key = (a,b)
        if key not in checks:
            if progress:
                try: progress({'stage':'fermion_monodromy_start','objects':[a,b]})
                except Exception: pass
            checks[key] = monodromy(centre,a,b)
        return checks[key]['trivial']
    # Centralizing a generating set implies centralizing its tensor products
    # and summands by the checked braiding coherence and naturality.
    ambient_transparent = [a for a in centre.labels
                           if all(check(a,b) for b in request['ambient_generators'])]
    require(ambient_transparent == [centre.unit], 'the ambient category is not nondegenerate')
    sector = [a for a in centre.labels if check(a,h)]
    require(fusion_closure(centre,request['sector_generators']) == sector,
            'sector generators do not generate exactly the full fermion centralizer')
    require(fusion_closure(centre,sector) == sector, 'fermion centralizer is not fusion closed')
    if 'sector_labels' in request:
        require(request['sector_labels'] == sector, 'declared fermionic sector differs from the full centralizer')
    transparent = [a for a in sector if all(check(a,b) for b in request['sector_generators'])]
    require(set(transparent) == {centre.unit,h}, 'the centralizer does not have precisely the sVec centre')
    partners = {}
    for a in sector:
        outcomes = [(b,centre.n(h,a,b)) for b in centre.labels if centre.n(h,a,b)]
        require(len(outcomes) == 1 and outcomes[0][1] == 1 and outcomes[0][0] in sector,
                'local-fermion attachment is not a permutation of the sector')
        partners[a] = outcomes[0][0]
    require(all(partners[a] != a and partners[partners[a]] == a for a in sector),
            'local-fermion attachment must give free two-element orbits')
    orbits, seen = [], set()
    for a in sector:
        if a not in seen:
            orbit = [a,partners[a]]; orbits.append(orbit); seen.update(orbit)
    # scientific-ref:Bruillard_et_al_super_modular@arxiv_1603_09294v3
    # The actual full centralizer of a fermion in a nondegenerate parent has
    # half its FP dimension. The supplied parent is its specified minimal
    # modular extension; it is not chosen from S/T or from the ranks.
    result = {'claim':'checked_fermion_centralizer_in_an_admitted_unitary_parent',
              'ambient_rank':len(centre.labels), 'ambient_transparent':ambient_transparent,
              'fermion':h, 'self_exchange':'-1', 'sector_labels':sector,
              'sector_rank':len(sector), 'transparent_sector_labels':transparent,
              'local_fermion_orbits':orbits,
              'minimal_modular_extension':'the admitted ambient category',
              'ambient_to_sector_FP_dimension_ratio':2,
              'monodromy_checks':[{'objects':list(key),**value} for key,value in checks.items()]}
    if request.get('check_split', False):
        require(request['check_split'] is True, 'split check selection must be Boolean')
        others = [pair for pair in orbits if centre.unit not in pair]
        failures, complement = [], None
        for choice in product(*others):
            selected = {centre.unit,*choice}
            obstruction = next(((a,b,z) for a in sector if a in selected
                                for b in sector if b in selected for z in sector
                                if z not in selected and centre.n(a,b,z)), None)
            if obstruction is None:
                complement = [x for x in sector if x in selected]
                break
            failures.append({'representatives':[x for x in sector if x in selected],
                             'nonclosed_product':list(obstruction)})
        # A split modular factor must select one object from each fermion
        # orbit and be fusion closed. Exhausting all such choices excludes it.
        result['splitting'] = {'split':complement is not None, 'complement':complement,
                               'possible_sections':2**len(others),
                               'excluded_sections':failures}
    return result


def check_encoding(window, certificate, structure, request):
    """Bind fixed-parity preparation, all braid paths and readout to the sector.

    The joined caller also proves the encoded braid rule on the same window.
    This function supplies the additional finite hypotheses for its fermionic
    interpretation, not an independent universality theorem.
    """
    # scientific-ref:Aasen_Lake_Walker_super_quotient@arxiv_1709_01941v2
    # The even morphisms and braids of the transparent-fermion quotient are
    # inherited. The fixed representative/total-charge choices are checked
    # below; laboratory realization of the chosen even preparation is assumed.
    cat = FusionData(window)
    a, c = certificate['anyon'], certificate['code_charge']
    sector = set(structure['sector_labels'])
    require(request['total_parity'] == 'even', 'this encoding certifies the vacuum-total even-parity register')
    require(request['readout'] == 'fusion_charge_mod_local_fermion', 'unsupported fermionic readout model')
    require(a in sector and c in sector, 'the encoding uses an object outside the fermion centralizer')
    generated = fusion_closure(cat,[a])
    require(set(generated) <= sector, 'some tensor powers of the computational anyon leave the sector')
    require([(z,cat.n(c,z,cat.unit)) for z in cat.labels if cat.n(c,z,cat.unit)] == [(c,1)],
            'code charge does not admit the declared self-dual vacuum-pair preparation')
    basis,_ = cat.triple_bases(a,a,a,c)
    outcomes = [e for e,_,_ in basis]
    require(len(outcomes) == len(set(outcomes)) and all(i == j == 0 for _,i,j in basis),
            'fusion-charge readout cannot distinguish unresolved multiplicity indices')
    e0 = request['initial_intermediate']
    require(type(e0) in (str,int) and e0 in outcomes and cat.n(a,a,e0) == cat.n(e0,a,c) == 1,
            'initialization needs an available multiplicity-one splitting path')
    orbit_index = {a:i for i,pair in enumerate(structure['local_fermion_orbits']) for a in pair}
    require(all(e in orbit_index for e in outcomes), 'readout leaves the fermionic sector')
    indices = [orbit_index[e] for e in outcomes]
    require(len(set(indices)) == len(outcomes), 'logical readout outcomes collide modulo the local fermion')
    return {'anyon':a, 'code_charge':c, 'logical_dimension':len(basis),
            'initial_intermediate':e0, 'readout_outcomes':outcomes,
            'readout_orbits':[structure['local_fermion_orbits'][i] for i in indices],
            'generated_fusion_subcategory':generated,
            'generates_entire_fermionic_sector':set(generated) == sector,
            'total_parity':'even', 'total_charge_before_local_fermion_identification':cat.unit,
            'all_strand_sector_inheritance':'fusion closure contains every tensor power and intermediate outcome',
            'parity_argument':'vacuum-total fusion morphisms and braids are even; no superposition with total fermion charge is used',
            'operation_assumptions':['vacuum pair creation of the self-dual code charge',
                'selected multiplicity-one splitting', 'fusion-charge readout modulo local-fermion attachment'],
            'nonclaims':['an ordinary modular quotient with half as many anyons',
                'coherent superpositions of total fermion parity','microscopic control of preparation or readout']}
