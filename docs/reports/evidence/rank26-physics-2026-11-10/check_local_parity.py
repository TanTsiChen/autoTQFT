"""Exact local even/odd channel counts for the supplied fermionic encoding.

This independently replayable finite supplement uses the original fusion
coefficients. Global category validity and the distinguished fermion are
established by the joined original-data certificate, not by this operation.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification.braid_capability import require
from autotqft.verification.fusion_braid_paths import FusionData


def check(encoded, request):
    cat=FusionData(encoded['category'])
    a,c=encoded['certificate']['anyon'],encoded['certificate']['code_charge']
    h=request['fermionic_structure']['fermion']
    e0=request['fermionic_encoding']['initial_intermediate']
    def partner(x):
        rows=[(z,cat.n(h,x,z)) for z in cat.labels if cat.n(h,x,z)]
        require(len(rows)==1 and rows[0][1]==1,'unique local-fermion partner required')
        return rows[0][0]
    def triple(t):return sum(cat.n(a,a,e)*cat.n(e,a,t) for e in cat.labels)
    basis,_=cat.triple_bases(a,a,a,c)
    dimensions={'even':triple(c),'odd':triple(partner(c))}
    require(dimensions=={'even':3,'odd':0},'the selected local qutrit must have dimension 3|0')
    vertices=[]
    for x,y,z in [(a,a,e0),(e0,a,c),(c,c,cat.unit)]:
        row={'objects':[x,y,z],'even':cat.n(x,y,z),'odd':cat.n(x,y,partner(z))}
        require(row['even']==1 and row['odd']==0,'the selected preparation vertex must have dimension 1|0')
        vertices.append(row)
    readout=[]
    for e,_,_ in basis:
        row={'outcome':e,'partner':partner(e),'even':cat.n(a,a,e),'odd':cat.n(a,a,partner(e))}
        require(row['even']==1 and row['odd']==0,'each selected first-pair readout channel must have dimension 1|0')
        readout.append(row)
    return {'local_qutrit':dimensions,'code_charge_partner':partner(c),
            'preparation_vertices':vertices,'pair_readout_channels':readout,
            'scope':'specified charge representatives; no assertion about all parity sectors or microscopic preparation'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('encoded',type=Path);p.add_argument('physics',type=Path)
    p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    raw=args.encoded.read_bytes();request_raw=args.physics.read_bytes()
    encoded=loads_source_json(raw);request=loads_source_json(request_raw)
    result=check(encoded,request)
    # Inject an extra odd fusion outcome without changing the even qutrit.
    corrupted=deepcopy(encoded)
    corrupted['category']['N'].append([5,5,49,1])
    try:check(corrupted,request)
    except ValueError as error:negative={'rejected':True,'reason':str(error)}
    else:raise AssertionError('an extra odd fusion channel escaped the finite parity check')
    # The first mutation can collide with an explicit zero coordinate; this
    # second one changes the actual nonzero fusion multiplicity unambiguously.
    corrupted=deepcopy(encoded);rows=corrupted['category']['N']
    rows[:]=[row for row in rows if row[:3]!=[21,5,49]];rows.append([21,5,49,1])
    try:check(corrupted,request)
    except ValueError as error:negative_triple={'rejected':True,'reason':str(error)}
    else:raise AssertionError('an extra odd triple channel escaped the finite parity check')
    result.update(encoded_sha256=hashlib.sha256(raw).hexdigest(),physics_sha256=hashlib.sha256(request_raw).hexdigest(),
        checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        adverse_controls=[negative,negative_triple])
    with args.output.open('x') as handle:json.dump(result,handle,indent=2);handle.write('\n')
    print(json.dumps({'local_qutrit':result['local_qutrit'],'adverse_controls':result['adverse_controls']}))


if __name__=='__main__':main()
