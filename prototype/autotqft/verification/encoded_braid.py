"""Deterministic exact premises for a triple-block encoded universality rule.

All controls and code maps are derived from N/F/R. No input success flags,
saved rank, supplied compression, narrative proof or semantic model is read.
The mathematical implication remains conditional on a unitary braided parent
with these coordinates; this module does not manufacture its global proof.
"""
from copy import deepcopy
import json

from autotqft.backends.cyclotomic import UndecidedArithmetic
from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification.braid_capability import (
    CheckedCapability, UnsupportedRule, require, checked_representation,
    verify as verify_local, _commutant_dimension)
from autotqft.verification.fusion_braid_paths import FusionData
from autotqft.verification.joint_control import joint_lie_span


def _transpose(a):
    return [list(row) for row in zip(*a)]


def _spectrum(k, a):
    d, eye = len(a), k.eye(len(a))
    exponents = []
    for e in range(k.torsion_order):
        multiplicity = d-len(k.rref(k.sub(a,k.scale(eye,k.power(k.torsion_root,e))),d)[1])
        exponents.extend([e]*multiplicity)
    require(len(exponents)==d, 'complete root-of-unity spectrum is required by the isolation rule')
    return exponents


def _dual_pairing(k, first, second):
    d = len(first[0])
    require(all(len(g)==d for g in second), 'dual-factor dimensions differ')
    rows = []
    for a,b in zip(first,second):
        for i in range(d):
            for j in range(d):
                rows.append([k.mul(a[s][i],b[t][j])-(k.one if (s,t)==(i,j) else k.zero)
                             for s in range(d) for t in range(d)])
    kernel = k.nullspace(rows,d*d)
    require(len(kernel)==1, 'unique nonzero dual intertwiner required')
    pairing = [kernel[0][i*d:(i+1)*d] for i in range(d)]
    inverse = k.inverse(pairing)
    for a,b in zip(first,second):
        require(k.mm(k.mm(_transpose(a),pairing),b)==pairing, 'contragredient identity fails')
    return pairing,inverse


def isolated_triple_factor(category, certificate):
    """Check a paired SU(3) factor on the simultaneous triple representation."""
    cat, cert = FusionData(category), deepcopy(certificate)
    k, a, c, partner = cat.k, cert['anyon'],cert['code_charge'],cert['dual_representation_charge']
    require(a in cat.labels and c in cat.labels and partner in cat.labels and c!=partner,
            'distinct code and contragredient sectors required')
    grams = {}
    for item in cert['triple_grams']:
        require(item['total'] not in grams, 'duplicate triple metric')
        grams[item['total']] = item['matrix']
    totals = [t for t in cat.labels if cat.paths((a,)*3,t)]
    require(set(grams)==set(totals), 'metrics must cover every nonempty triple sector exactly once')
    reps, decoded, bases = {}, {}, {}
    for t in totals:
        basis,gs = cat.triple(a,t)
        raw = {'conductor':k.n,'generators':[k.encode_matrix(g) for g in gs],'gram':grams[t]}
        _,gs,q = checked_representation(raw)
        reps[t],decoded[t],bases[t] = raw,(gs,q),basis
    local = verify_local(reps[c],cert['local_density']).document
    require(local['status']=='proved' and local.get('connected_closure')=='SU(3)',
            'code-sector SU(3) density is not established')
    pairing,ji = _dual_pairing(k,decoded[c][0],decoded[partner][0])
    code_spectrum = _spectrum(k,decoded[c][0][0])
    exclusions = []
    # scientific-ref:Bouchard_SU3_tensor_representations@2026_11_09
    # Prime-dimensional SU(3) factor isolation. The finite representation
    # alternatives and its compact-group proof are recorded in the design.
    for t in totals:
        if t in (c,partner):
            continue
        gs,q = decoded[t]; d = len(gs[0])
        if d<=2:
            reason = 'no nontrivial su3 representation below dimension three'
        elif d==4:
            require(_commutant_dimension(k,gs)==1, 'four-dimensional triple representation must be irreducible')
            reason = 'irreducibility excludes a three-plus-one su3 restriction'
        elif d==3:
            spectrum = _spectrum(k,gs[0])
            require(all(sorted(spectrum)!=sorted((sign*x+phase)%k.torsion_order for x in code_spectrum)
                        for sign in (1,-1) for phase in range(k.torsion_order)),
                    'additional three-dimensional sector could share the code factor')
            reason = 'exchange spectra exclude projective fundamental and dual coupling'
        else:
            raise UnsupportedRule('local SU(3) isolation currently requires other triple dimensions at most four')
        exclusions.append({'total':t,'dimension':d,'criterion':reason})

    selector = cert['selector']
    require(type(selector['power']) is int and selector['power']>0, 'positive selector power required')
    phase = selector['code_phase_exponent']
    require(type(phase) is int, 'integer selector phase exponent required')
    omega = k.power(k.w,phase)
    require(omega!=k.one and k.power(omega,3)==k.one, 'nontrivial cube-root selector phase required')
    scalar_by_charge = {}
    for t,(gs,_) in decoded.items():
        z = k.mpow(k.word(gs,selector['word']),selector['power'])
        value = omega if t==c else k.inv(omega) if t==partner else k.one
        require(z==k.scale(k.eye(len(z)),value), 'selector word does not isolate the declared paired factor')
        scalar_by_charge[t] = value

    seed = k.matrix(cert['seed'])
    require(len(seed)==3 and len(seed[0])==3 and k.trace(seed)==k.zero, 'traceless three-dimensional seed required')
    dual = k.scale(k.mm(k.mm(ji,_transpose(seed)),pairing),-k.one)
    blocks = {}
    for t,(gs,q) in decoded.items():
        h = seed if t==c else dual if t==partner else [[k.zero]*len(gs[0]) for _ in gs[0]]
        require(k.mm(k.adj(h),q)==k.mm(q,h), 'derived continuous seed is not physically Hermitian')
        blocks[t] = h
    return cat, {'a':a,'c':c,'partner':partner,'bases':bases,'decoded':decoded,
                 'seed_blocks':blocks,'selector_word':selector['word']*selector['power'],
                 'selector_base_word':selector['word'],'selector_power':selector['power'],
                 'selector_phase':omega,'local_density':local,'exclusions':exclusions,
                 'pairing':pairing,'scalar_by_charge':scalar_by_charge}


def _tensor(k, a, b):
    return [[k.mul(a[i][j],b[s][t]) for j in range(len(a[0])) for t in range(len(b[0]))]
            for i in range(len(a)) for s in range(len(b))]


def _local_generators(k, multiplicity):
    sl = []
    for i in range(3):
        for j in range(3):
            if i!=j:
                sl.append([[k.one if (r,s)==(i,j) else k.zero for s in range(3)] for r in range(3)])
    for i in (0,1):
        sl.append([[k.one if r==s==i else -k.one if r==s==i+1 else k.zero for s in range(3)] for r in range(3)])
    return [_tensor(k,_tensor(k,x,k.eye(3)),k.eye(multiplicity)) for x in sl]+[
            _tensor(k,_tensor(k,k.eye(3),x),k.eye(multiplicity)) for x in sl]


def _pair_sector(cat, local, t):
    k,a,c = cat.k,local['a'],local['c']
    m = cat.n(c,c,t)
    short,_,v,projection = cat.two_triples(a,c,t)
    # Recompute the right-triple representation on the complete c,a,a,a space.
    short_leaves = (c,a,a,a)
    right_a = cat.act(short_leaves,t,1,k.eye(len(short)))
    right_b = cat.act(short_leaves,t,2,k.eye(len(short)))
    for action,g in zip((right_a,right_b),local['decoded'][c][0]):
        logical = _tensor(k,g,k.eye(m))
        require(k.mm(action,v)==k.mm(v,logical), 'right local braids do not intertwine the common logical action')
        require(k.mm(projection,action)==k.mm(logical,projection), 'inverse-tree projection fails local intertwining')
    # Exact spectral projector from a real braid word, not a supplied projector.
    z = k.mpow(k.word([right_a,right_b],local['selector_base_word']),local['selector_power'])
    require(k.mpow(z,3)==k.eye(len(z)), 'right selector lacks its certified finite order')
    omega = local['selector_phase']; iz = k.scale(z,k.inv(omega))
    iz2 = k.mm(iz,iz)
    eye = k.eye(len(z))
    spectral = [[(eye[i][j]+iz[i][j]+iz2[i][j])/3
                 for j in range(len(z))] for i in range(len(z))]
    require(k.mm(v,projection)==spectral, 'code map is not the complete selector eigenspace')
    # F-derived inclusion retains every ambient path, including leakage paths.
    inclusion,inverse = cat.full_code_maps(a,c,t)
    leaves = (a,)*6
    back = cat.act(leaves,t,2,inclusion,inverse=True)
    seeded = cat.prefix_action(a,t,local['seed_blocks'],back)
    image = cat.act(leaves,t,2,seeded)
    interaction = k.mm(inverse,image)
    return {'total':t,'multiplicity':m,'code_dimension':9*m,
            'ambient_dimension':len(inclusion),'interaction':interaction}


def verify(category, certificate, *, prime, root, progress=None, grouped_encodings=False):
    """Prove the implication from a unitary braided parent to encoded universality.

    No status of that parent is accepted in this input format. Admission of an
    actual category needs its independent proof and coordinate binding.
    """
    category,certificate = deepcopy(category),deepcopy(certificate)
    def observe(stage, **values):
        if progress:
            try:
                progress({'stage':stage,**values})
            except Exception:
                pass
    try:
        require(type(grouped_encodings) is bool, 'grouped_encodings must be a Boolean')
        require(certificate['rule']=='paired_su3_triple_register_v1', 'unsupported encoded rule')
        cat,local = isolated_triple_factor(category,certificate)
        k,a,c = cat.k,local['a'],local['c']
        observe('isolated_factor_verified',sectors=len(local['decoded']))
        # These finite premises fix a compositional preparation/readout rule.
        require(cat.n(c,c,cat.unit)==1, 'self-dual code charge with unique vacuum channel required')
        basis = local['bases'][c]
        require(len(basis)==3 and len({e for e,_,_ in basis})==3 and
                all(cat.n(a,a,e)==cat.n(e,a,c)==1 and mu==nu==0 for e,mu,nu in basis),
                'three distinct multiplicity-one readout paths required')
        totals = [t for t in cat.labels if cat.n(c,c,t)]
        records = []
        for t in totals:
            observe('pair_sector_start',total=t,completed=len(records),count=len(totals))
            records.append(_pair_sector(cat,local,t))
            observe('pair_sector_verified',total=t,completed=len(records),count=len(totals),
                    ambient_dimension=records[-1]['ambient_dimension'])
        local_blocks = [_local_generators(k,r['multiplicity']) for r in records]
        seeds = [[k.encode_matrix(blocks[i]) for blocks in local_blocks] for i in range(16)]
        interactions = [k.encode_matrix(r['interaction']) for r in records]
        lie_input = {'conductor':k.n,'block_dimensions':[r['code_dimension'] for r in records],
                     'seeds':seeds,'adjoint_actions':seeds+[interactions]}
        rank = joint_lie_span(lie_input,prime=prime,root=root,progress=progress)
        if rank['status']!='proved':
            return CheckedCapability(json.dumps({'status':'unresolved','reason':'joint rank did not reach the sufficient target',
                'rank':rank,'category_universality':'unresolved'}).encode())
        # scientific-ref:DAlessandro_compact_Lie_generation@quant_ph_0111133v1
        # The conditional implication, finite averaging and tensor-register
        # argument are proved locally in docs/design/exact-braid-capability.md.
        result = {'claim':'unitary_braided_parent_implies_encoded_braid_universality',
                  'status':'proved_conditional','category_universality':'unresolved',
                  'rule':'paired_su3_triple_register_v1','anyon':a,'code_charge':c,
                  'logical_dimension':3,'local_density':local['local_density'],
                  'isolated_factor_exclusions':local['exclusions'],
                  'pair_sectors':[{x:r[x] for x in ('total','multiplicity','code_dimension','ambient_dimension')} for r in records],
                  'joint_rank':rank,
                  'rank_bridges_discharged_under_parent_premise':[
                      'all pair-charge sectors and multiplicities enumerated from N',
                      'code inclusions and inverse projections derived from F',
                      'paired continuous factor isolated on every triple sector',
                      'boundary interaction derived from R and F on every ambient path',
                      'finite braid-selector averaging gives a code-preserving reachable control',
                      'unitary real form and coherent tensor-register composition'],
                  'derived_interactions':interactions,
                  'register':{'block_size':3,'supported_block_counts':'all positive even integers; pad odd counts by one block',
                              'total_charge':cat.unit,'readout_intermediates':[e for e,_,_ in basis],
                              'gate_operations':'braiding only, with arbitrary-accuracy final leakage suppression',
                              'external_fusion_action':'identity with a common phase across every pair-charge sector'},
                  'operational_assumptions':['pair creation of the self-dual code charge',
                      'splitting through the verified multiplicity-one paths','measurement of their distinct fusion outcomes'],
                  'unresolved_parent_premise':'an independently verified unitary braided fusion category with exactly these N/F/R coordinates',
                  'nonclaims':['global category validity from the finite coordinate window','efficient gate compilation','laboratory preparation']}
        if grouped_encodings:
            from autotqft.verification import grouped_braid
            result['grouped_encodings'] = grouped_braid.check(cat, a, c)
            result['grouped_encodings']['scope'] = 'conditional_on_the_same_unitary_braided_parent'
    except UnsupportedRule as error:
        result = {'status':'unsupported','reason':str(error),'category_universality':'unresolved'}
    except (KeyError,UndecidedArithmetic) as error:
        result = {'status':'unresolved','reason':str(error),'category_universality':'unresolved'}
    except (ValueError,TypeError,IndexError,ZeroDivisionError) as error:
        result = {'status':'rejected_certificate','reason':str(error),'category_universality':'unresolved'}
    observe('encoded_rule_complete',status=result['status'])
    return CheckedCapability(json.dumps(result,sort_keys=True,allow_nan=False).encode())


def main(argv=None):
    import argparse
    from pathlib import Path
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('--prime',type=int,required=True)
    parser.add_argument('--root',type=int,required=True)
    parser.add_argument('--grouped-encodings',action='store_true',
                        help='derive conditional group encodings and exact-charge vacuum-pair protocols')
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args(argv)
    data = loads_source_json(args.input.read_bytes(),label='encoded braid input')
    result = verify(data['category'],data['certificate'],prime=args.prime,root=args.root,
        grouped_encodings=args.grouped_encodings,
        progress=lambda event: print(json.dumps(event),file=sys.stderr,flush=True)).document
    with args.output.open('x') as handle:
        json.dump(result,handle,indent=2); handle.write('\n')
    print(json.dumps({key:result.get(key) for key in ('status','claim','category_universality','reason')}),flush=True)
    return 0 if result['status']=='proved_conditional' else 2


if __name__=='__main__':
    raise SystemExit(main())
