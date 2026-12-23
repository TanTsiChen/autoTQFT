"""Original compact category data to an exactly checked encoded braid claim."""
from copy import deepcopy
import json

from autotqft.backends.cyclotomic import UndecidedArithmetic
from autotqft.verification.braid_capability import CheckedCapability
from autotqft.verification import centre, encoded_braid


def verify(parent_raw, metric, data, pairs, window, certificate, *, prime, root,
           environment=None, progress=None, workers=1, physics=None, native_new_session=True,
           grouped_encodings=False):
    """No parent-proof token or verifier callback is accepted by this boundary."""
    window,certificate=deepcopy(window),deepcopy(certificate)
    physics=deepcopy(physics)
    try:
        if type(grouped_encodings) is not bool:
            raise ValueError('grouped_encodings must be a Boolean')
        if physics is not None:
            if not isinstance(physics,dict) or set(physics)!={'fermionic_structure','fermionic_encoding','readout'}:
                raise ValueError('physics certificate requires structure, encoding and readout requests')
        admitted=centre.verify(parent_raw,metric,data,pairs,window,
                               environment=environment,progress=progress,workers=workers,
                               native_new_session=native_new_session,
                               fermionic_structure=None if physics is None else physics['fermionic_structure'])
        result=encoded_braid.verify(window,certificate,prime=prime,root=root,progress=progress).document
        result['global_category']=admitted
        if result['status']=='proved_conditional':
            result['status']='proved'
            result['claim']='encoded_braid_universality_in_the_verified_centre_subcategory'
            result['category_universality']='proved_for_declared_encoding_and_operations'
            result.pop('unresolved_parent_premise')
            result['discharged_bridges']=result.pop('rank_bridges_discharged_under_parent_premise')
            result['nonclaims']=['universality for arbitrary categories or encodings',
                'efficient gate compilation','laboratory preparation','fermionic parity or preparation model']
            if physics is not None:
                from autotqft.verification import fermion_encoding, fusion_readout
                binding=fermion_encoding.check_encoding(window,certificate,admitted['fermionic_structure'],
                                                         physics['fermionic_encoding'])
                readout=fusion_readout.check(window,certificate,physics['readout'])
                result['fermionic_encoding']=binding
                result['fusion_readout']=readout
                result['fermionic_universality']='proved_for_declared_even_parity_encoding_and_operations'
                result['claim']='bosonic_and_fermionic_encoded_braid_universality_with_exact_fusion_readout'
                result['nonclaims'].remove('fermionic parity or preparation model')
                result['nonclaims'].extend(['coherent control between total fermion parities',
                    'microscopic implementation of assumed preparation and readout'])
            if grouped_encodings:
                from autotqft.verification import grouped_braid
                from autotqft.verification.fusion_braid_paths import FusionData
                groups = grouped_braid.check(FusionData(window), certificate['anyon'],
                    certificate['code_charge'], structure=admitted.get('fermionic_structure'))
                groups['scope'] = 'proved_for_checked_sources_under_declared_operations'
                result['grouped_encodings'] = groups
    except (KeyError,RuntimeError) as error:
        result={'status':'unresolved','reason':str(error),'category_universality':'unresolved'}
    except (ValueError,TypeError,IndexError,ZeroDivisionError) as error:
        result={'status':'rejected_certificate','reason':str(error),'category_universality':'unresolved'}
    return CheckedCapability(json.dumps(result,sort_keys=True,allow_nan=False).encode())


def main(argv=None):
    import argparse
    import lzma
    from pathlib import Path
    import sys
    from autotqft.evidence.exact_json import loads_source_json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--prime',type=int,required=True)
    parser.add_argument('--root',type=int,required=True)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--physics',type=Path,help='optional exact fermion/encoding/readout requests')
    parser.add_argument('--grouped-encodings',action='store_true',
                        help='check grouped sources and vacuum pairs, modulo the fermion with --physics')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(argv);base=args.directory
    def read(name):
        path=base/name;raw=path.read_bytes()
        return lzma.decompress(raw) if path.suffix=='.xz' else raw
    compact=loads_source_json(read('centre.json.xz'));encoded=loads_source_json(read('encoded.json'))
    def pairs():
        # Files carry coordinates only. The centre verifier independently
        # requires exactly the full ordered-pair domain.
        for path in sorted((base/'pairs').glob('*.json.xz')):
            yield from loads_source_json(lzma.decompress(path.read_bytes()))
    result=verify(read('parent.spec.json.xz'),loads_source_json(read('metric.json')),
                  compact,pairs(),encoded['category'],encoded['certificate'],
                  prime=args.prime,root=args.root,
                  workers=args.workers,native_new_session=False,
                  grouped_encodings=args.grouped_encodings,
                  physics=None if args.physics is None else loads_source_json(args.physics.read_bytes()),
                  progress=lambda event:print(json.dumps(event),file=sys.stderr,flush=True)).document
    with args.output.open('x') as handle:json.dump(result,handle,indent=2);handle.write('\n')
    print(json.dumps({key:result.get(key) for key in ('status','claim','category_universality','reason')}),flush=True)
    return 0 if result['status']=='proved' else 2


if __name__=='__main__':raise SystemExit(main())
