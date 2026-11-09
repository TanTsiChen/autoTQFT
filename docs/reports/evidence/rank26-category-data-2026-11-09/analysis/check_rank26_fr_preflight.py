"""Small end-to-end check before the full fusion-basis export completes."""
import argparse
import hashlib
import json
from pathlib import Path
import time

from rank26_fusion_coordinates import Fusion, ROOT, require
from rank26_fr_coordinates import FR
from rank26_centre_coordinates import field_decode, ONE
from rank26_braiding_probe import RADICAL_BASIS


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',nargs='+',type=int,default=[5])
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();started=time.perf_counter();half=ROOT/'source-data/rank26-centre-all26-20261108.json'
    f=Fusion(half);triples=[(x,x,x,6) for x in a.objects];needed=set()
    for x,y,z,d in triples:
        needed.add((x,y));needed.add((y,z))
        needed.update((e,z) for e in f.ids if f.N[x-1][y-1][e-1])
        needed.update((x,e) for e in f.ids if f.N[y-1][z-1][e-1])
    pairs=[f.pair(x,y) for x,y in sorted(needed)]
    path=a.output.with_name('preflight-fusion-bases.json')
    path.write_text(json.dumps({'schema':'rprime4-centre-fusion-bases-v1',
       'script_sha256':hashlib.sha256(Path(__file__).with_name('rank26_fusion_coordinates.py').read_bytes()).hexdigest(),
       'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,'pairs':pairs},separators=(',',':'))+'\n')
    fr=FR(half,[path]);blocks=[fr.check_braid(x,d) for x,y,z,d in triples]
    for block in blocks:
        if (block['anyon'],block['total'])==(5,6):
            require(field_decode(block['trace_AB_inverse_squared'])==-6*ONE+4*RADICAL_BASIS[1],
                    'agreement with independently extracted physical braid operation')
            require(field_decode(block['trace_commutator'])==-RADICAL_BASIS[1],
                    'agreement with independent commutator invariant')
    result={'schema':'rprime4-FR-preflight-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'half_braidings_sha256':f.source_sha256,'basis_sha256':fr.basis_hashes,
            'blocks':blocks,'elapsed_seconds':time.perf_counter()-started}
    a.output.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print('derived F/R and independent braid invariants agree',flush=True)


if __name__=='__main__':main()
