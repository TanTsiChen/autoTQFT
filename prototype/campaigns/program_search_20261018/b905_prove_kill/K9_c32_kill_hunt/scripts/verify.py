"""Reproduce K9 certificates; --full additionally repeats every finite search.

Run after activating instrMCPdev. PASS is an arithmetic/artifact result,
not a classification of all lattice VOAs or all elementary subgroups.
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import numpy as np
import sympy as sp
from binary import rank,pack,unpack,quadratic_index,singular_basis
from lattices import Lattice,barnes_wall
from search_lattices import polynomial_words,fixed_equations
from extraspecial import polar_data

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'

def run_script(name,*args):
    print('RUN',name,flush=True)
    subprocess.run([sys.executable,str(ROOT/'scripts'/name),*args],cwd=ROOT,check=True)

def algebra_checks():
    assert unpack([],0).shape==(0,0)
    rng=np.random.default_rng(905)
    count=0
    for n in range(1,11):
        for _ in range(20):
            upper=np.triu(rng.integers(0,2,size=(n,n)),1)
            G=upper+upper.T+np.diag(2*rng.integers(0,2,size=n))
            info=quadratic_index(G);A=unpack(singular_basis(G),n)
            assert len(A)==info['index'] and rank(pack(A))==len(A)
            assert np.all((A @ G @ A.T)%2==0) and np.all(np.diag(A @ G @ A.T)%4==0)
            words=unpack(range(1<<n),n)
            zeros=int(np.count_nonzero((np.einsum('ij,jk,ik->i',words,G,words)//2)%2==0))
            expected=(1<<(n-1)) if info['radical_linear'] else (
                (1<<n)+(-1)**info['arf']*(1<<(n-info['polar_rank']//2)))//2
            assert zeros==expected
            count+=1
    return {'random_quadratic_forms_checked_exhaustively':count,
            'dimensions':list(range(1,11)),'seed':905}

def gap_checks():
    env=os.environ.copy()
    env['DYLD_LIBRARY_PATH']=':'.join(['/opt/homebrew/lib','/opt/homebrew/opt/readline/lib',
                                     str(Path(sys.prefix)/'lib')])
    gap=ROOT.parent/'K1'/'gap'/'bin'/'gap'
    args=[str(gap),'-A','-q','-l',str(gap.parent.parent/'share'/'gap')]
    result=subprocess.run(args+[str(OUT/'centralizer.g')],cwd=ROOT,env=env,
                          text=True,capture_output=True,check=True,timeout=120)
    (OUT/'centralizer_gap.log').write_text(result.stdout+result.stderr)
    assert 'Error' not in result.stdout+result.stderr
    orders={k:int(v) for k,v in re.findall(r'(MONOMIAL_IMAGE_ORDER|FULL_IMAGE_ORDER)=(\d+)',result.stdout)}
    assert orders=={'MONOMIAL_IMAGE_ORDER':352321536,'FULL_IMAGE_ORDER':5284823040}
    omega10=2**20*31*sp.prod(2**(2*i)-1 for i in range(1,5))
    frame_count=527*270
    full_centralizer=int(omega10//frame_count*2**9)
    assert full_centralizer==2**22*20160==16*orders['FULL_IMAGE_ORDER']
    assert 2**25*168==16*orders['MONOMIAL_IMAGE_ORDER']
    proof={'omega10_order':int(omega10),'ordered_singular_pairs':frame_count,
           'full_centralizer_order':full_centralizer,'restriction_image_order':orders['FULL_IMAGE_ORDER'],
           'restriction_kernel_order':16,'witness_image_order':16,
           'witness_maximal_by_inclusion':True,'global_rank_bound_claimed':False}
    (OUT/'centralizer_certificate.json').write_text(json.dumps(proof,indent=2)+'\n')
    bw=json.loads((OUT/'bw_rank20.json').read_text())
    d32=json.loads((OUT/'d32_rank20.json').read_text())
    lines=['Check:=function(c,s) if not c then Error(s); fi; end;;',
           'Print("GAP_VERSION=",GAPInfo.Version,"\\n");',
           'G:='+str(bw['lattice']['gram'])+';;',
           'A:='+str(bw['toral_basis'])+';;',
           'Check(DeterminantMat(G)=1,"BW determinant");',
           'Check(RankMat(A*One(GF(2)))=16,"toral independence");',
           'Check(DeterminantMat('+str(d32['lattice']['gram'])+')=1,"D32 determinant");']
    lattice=Lattice('BW32',*barnes_wall());_,words=polynomial_words()
    masks=[1,2,3,7,31,33,35,63,255,1023,32767]
    rng=np.random.default_rng(90519)
    masks+=list(map(int,rng.integers(1,32768,size=29)))
    mixed=0
    for mask in masks:
        generators=[lattice.sign(words[i]) for i in range(15) if mask>>i&1]
        # Independent GAP elimination of the complete fixed-space equations.
        equations=[row for S in generators for row in (S-np.eye(32,dtype=np.int64)).T.tolist()]
        from binary import nullspace
        F=unpack(nullspace([x for S in generators for x in fixed_equations(S)],32),32)
        lines+=['F:='+str(F.tolist())+';;',
                'Q:='+str(equations)+';;',
                f'Check(RankMat(Q*One(GF(2)))={32-len(F)},"fixed-space rank");',
                f'Check(RankMat(F*One(GF(2)))={len(F)},"fixed basis rank");',
                'Check(IsZero(F*TransposedMat(Q)*One(GF(2))),"fixed basis equations");']
        for S in generators[:2]:
            W=F @ (np.eye(32,dtype=np.int64)+S)//2
            expected=rank(pack(W @ lattice.gram @ W.T))
            lines+=['S:='+str(S.tolist())+';;',
                    'W:=F*(S+IdentityMat(32))/2;;',
                    'Check(ForAll(Concatenation(W),IsInt),"integral projection");',
                    f'Check(RankMat(W*G*TransposedMat(W)*One(GF(2)))={expected},"mixed polar rank");']
            mixed+=1
    lines+=['Print("INDEPENDENT_CHECKS_PASS\\n");','QUIT;']
    (OUT/'independent_checks.g').write_text('\n'.join(lines)+'\n')
    result=subprocess.run(args+[str(OUT/'independent_checks.g')],cwd=ROOT,env=env,
                          text=True,capture_output=True,check=True,timeout=120)
    (OUT/'independent_gap.log').write_text(result.stdout+result.stderr)
    assert 'Error' not in result.stdout+result.stderr and 'INDEPENDENT_CHECKS_PASS' in result.stdout
    return {'centralizer':proof,'independent_fixed_spaces':len(masks),
            'independent_mixed_polar_ranks':mixed,'log':result.stdout.strip()}

def scope_checks():
    bw=json.loads((OUT/'bw_monomial_search.json').read_text())['monomial_exhaustion']
    bwr=json.loads((OUT/'bw_random_search.json').read_text())
    assert bw['subspaces']==32768 and not bw['survivors_for_rank21']
    assert not bwr['survivors_for_rank21'] and len(bwr['samples'])==2200
    codes=json.loads((OUT/'code_neighbours.json').read_text())
    assert codes['codes_checked']==85 and len(codes['extremal_codes'])==5
    assert all(x['basis_subset_survivors']==x['sample_survivors']==0 for x in codes['extremal_codes'])
    catalogue=json.loads((OUT/'catalogue_search.json').read_text())
    cat=[x for x in catalogue if 'search' in x]
    assert len(cat)==15 and all(x['unexcluded_images']==0 for x in cat)
    assert sum(x['search']['images_checked_with_repetitions'] for x in cat)==7751
    assert sum(x['search']['distinct_involutions'] for x in cat)==3909
    roots=json.loads((OUT/'root_lattice_sign_search.json').read_text())
    assert sum(len(x['search']['samples']) for x in roots)==7200
    assert sum(len(x['search']['survivors_for_rank21']) for x in roots)==2597
    neighbours=json.loads((OUT/'e8_neighbours.json').read_text())['orbits']
    assert len(neighbours)==8 and sum(x['samples'] for x in neighbours)==4260
    assert sum(x['unexcluded_images'] for x in neighbours)==1382
    for name in ['bw_rank20','d32_rank20']:
        witness=json.loads((OUT/(name+'.json')).read_text())
        assert witness['rank']==20 and witness['all_spectra_in_half_Z']
        assert witness['nonidentity_elements']==1048575
    return {'basis_subset_projection_tests':6*32768,'code_sign_samples':7700,
            'catalogue_image_tests_with_repetitions':7751,'catalogue_lattices':15,
            'catalogue_sampled_involutions':3909,'root_lattice_samples':7200,
            'root_filter_survivors_not_actions':2597,'e8_neighbour_orbits':8,
            'e8_neighbour_samples':4260,'neighbour_filter_survivors_not_actions':1382,
            'quebbemann_unimodular_overlattices':2,'best_certified_rank':20,
            'best_rootless_certified_rank':20,'verdict':'NOT-KILLED'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    assert Path(sys.prefix).name=='instrMCPdev','Activate the requested instrMCPdev environment.'
    started=time.time();algebra=algebra_checks()
    if args.full:
        run_script('fetch_sources.py')
        run_script('search_lattices.py','--samples','200')
        run_script('codes_neighbours.py')
        run_script('catalogue.py')
    run_script('witnesses.py');run_script('extraspecial.py');run_script('centralizer.py')
    run_script('quebbemann.py')
    gap=gap_checks();scope=scope_checks()
    sources=json.loads((OUT/'sources'/'manifest.json').read_text())
    for entry in sources:
        path=ROOT/entry['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256']
    assert len((ROOT/'final_message.md').read_text())<2500
    tex=(ROOT/'K9_REPORT.tex').read_text()
    assert 'NOT-KILLED' in tex and 'bw_rank20.json' in tex
    citation_keys=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    cited=set(k for group in re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}',tex) for k in group.split(','))
    assert cited<=citation_keys
    files=list((ROOT/'scripts').glob('*.py'))+list((ROOT/'inputs').glob('*'))
    files += [ROOT/'K9_REPORT.tex']
    files += [p for p in OUT.glob('*.json') if p.name!='verification.json']
    files += list(OUT.glob('*.g'))+list(OUT.glob('*gap.log'))+[OUT/'sources'/'manifest.json']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(files))}
    result={'status':'PASS','full_searches_regenerated':args.full,
            'python':sys.version,'executable':sys.executable,'numpy':np.__version__,'sympy':sp.__version__,
            'elapsed_seconds':round(time.time()-started,3),'algebra':algebra,'gap':gap,'scope':scope,
            'source_files_verified':len(sources),'sha256':hashes,
            'meaning':'Arithmetic and finite-scope certificates; no global proof of B905.'}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS',json.dumps(scope,sort_keys=True),flush=True)

if __name__=='__main__':main()
