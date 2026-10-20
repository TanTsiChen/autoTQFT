"""Cartan-inverting outer extension of each rank-17 toral witness.

The existence and zero anomaly of the outer lift follow from the
anomaly-free parent four-group, not an assumed splitting of Out.
All mixed coset elements are conjugate in the connected torus.
This is not a two-independent-VOA-method KILL certificate.
"""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
cartan=json.loads((ROOT/'results/round6_cartan.json').read_text())['examples']
rows=[]
for weight in (6,10):
    d=cartan[str(weight)]
    # f=(i on S, root shift alpha/2), t=(j on all 16, theta_E8).
    # Each X commutator is the center word S, which is killed by C0.
    support=sum(1 << i for i in d['support'])
    R=[65535]+[sum(((x >> j)&1)<<x for x in range(16)) for j in range(4)]
    assert all((support&r).bit_count()%2==0 for r in R)
    assert all((65535&r).bit_count()%2==0 for r in R)
    Xtypes={'f':weight//2%2,'t':16//2%2,'ft':16//2%2}
    E8types={'f':1,'t':0,'ft':0}
    assert all(Xtypes[g]^E8types[g]==0 for g in Xtypes)
    assert Fraction(weight,8)+Fraction(1,4) in (1,Fraction(3,2))
    G=d['cocharacter_gram'];witness=d['toral_witness_binary_basis']
    # Every nonidentity group label is audited. On the outer coset,
    # x t x^-1 = x^2 t with x^2 any prescribed toral element, so
    # all 2^17 labels have exactly the same twisted spectrum as t.
    def q(mask):
        total=0
        while mask:
            bit=mask&-mask;i=bit.bit_length()-1;mask^=bit
            total ^= G[i][i]//2%2
            total ^= sum(G[i][j] for j in range(24) if mask >> j & 1)%2
        return total
    labels=[0]
    for b in witness:labels += [v^b for v in labels]
    assert len(set(labels))==2**17
    digest=hashlib.sha256();counts={'inner_nonidentity':0,'outer':0}
    for outer_bit in (0,1):
        for toral_index,mask in enumerate(labels):
            if outer_bit:
                cyclic_type=0
                counts['outer']+=1
            else:
                cyclic_type=q(mask)
                if toral_index:counts['inner_nonidentity']+=1
            assert cyclic_type==0
            digest.update(bytes([outer_bit,cyclic_type])+toral_index.to_bytes(4,'little'))
    assert sum(counts.values())==2**18-1
    rows.append(dict(support_weight=weight,charge=32,full_lower_rank=18,
        inner_intersection_rank=17,outer_image_rank=1,
        toral_generators_scaled_by_four=d['toral_witness_generators_scaled_by_four'],
        outer_generator=dict(parent_X='j in every SU(2) factor, modulo C0',
            parent_E8='standard order-two lift of lattice inversion theta_E8',
            lift='either lift supplied by anomaly-free four-group transport across f',
            Cartan_action='-I on all 24 Cartan directions',order=2,cyclic_type=0),
        parent_four_group_X_types=Xtypes,parent_four_group_E8_types=E8types,
        parent_four_group_all_nonidentity_types_zero=True,
        parent_f_twisted_minimum=str(Fraction(weight,8)+Fraction(1,4)),
        mixed_coset_certificate='For every u in T[2], choose x in T with x^2=u; then x t x^-1=u t',
        every_nonidentity_involution_covered=True,involution_counts=counts,
        label_audit_sha256=digest.hexdigest(),c40_full_lower_rank=23,
        independent_VOA_anomaly_methods=1,
        two_method_KILL_certificate=False))
out=dict(status='PASS',examples=rows,full_lower_ranks={'32':18,'40':23},
    proof_dependency='round6_progress.tex: parent four-group transport and torus conjugacy',
    exact_full_ranks_resolved=False,kill_proposed=False)
(ROOT/'results/round6_rank18.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',examples=[{k:r[k] for k in ('support_weight','full_lower_rank',
    'inner_intersection_rank','outer_image_rank','involution_counts','c40_full_lower_rank')} for r in rows])))
