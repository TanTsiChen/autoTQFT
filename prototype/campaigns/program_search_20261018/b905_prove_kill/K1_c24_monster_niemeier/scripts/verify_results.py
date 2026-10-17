"""Final cross-check of completed certificates, plus hashes for independent use."""
import json,hashlib,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import MM,Xsp2_Co1,XLeech2
from gf2 import fixed_space,quadratic_data

def read(name):return json.loads((ROOT/'results'/name).read_text())
def main():
    assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev'
    assert read('mathieu_verified_counts.json')==[1,191,2091,3643,1449,130,2]
    assert read('mathieu_elementary.json')['subgroup_count']==7507
    sylow=read('sylow_model_verified.json')
    assert sylow['faithful_semidirect_product_order']==2**21
    assert sylow['complete_Sylow_representation_verified']
    assert sylow['all_1024_permutations_preserve_Golay']
    assert read('monster_sign_bound.json')['maximum_rank']==15
    for name,count in [('conway_scan.json',504301),('conway_scan_verified.json',504301),('conway_sylow_scan.json',2040404)]:
        r=read(name);assert r['graphs_checked']==count and r['maximum_bound']==15
        assert sum(r['bound_histogram'].values())==count
        if 'candidate_parameters' in r:assert r['candidate_parameters']==0
    # The independent scan needed refinement only once; it is already
    # bounded by rank(A)+1+12=14 using the ambient plus 24-space.
    assert read('conway_scan_verified.json')['witt_calculations']==1
    exceptional=read('conway_scan_cases.json')[0]
    assert exceptional['rank_B']==1 and exceptional['sign_U']==[]
    assert exceptional['permutation_numbers']==[127232]
    fixed=fixed_space([Xsp2_Co1('p',127232).as_compressed_Co1_bitmatrix()])
    refinement=quadratic_data(fixed,lambda v:(XLeech2(v)**2).ord>>24)
    assert refinement==dict(dimension=16,polar_rank=8,radical_dimension=8,
                           q_nonzero_on_radical=False,arf_of_symplectic_part=0,
                           max_singular_dimension=12)
    assert read('e8_audit.json')['family_count']==66
    assert read('e6_audit.json')['E6_fourth_full_VOA_bound']==15
    a=read('a1_golay.json');assert a['rank']==15 and a['anomaly_counts']=={'0':32768}
    w=read('monster_rank15.json')
    assert w['rank']==15 and w['all_products_distinct']==32768 and w['all_products_square_to_one']
    gens=[MM('a',atoms) for atoms in w['generator_atoms']]
    assert len(gens)==15
    assert all(g*g==MM() and g!=MM() for g in gens)
    assert all(g*h==h*g for i,g in enumerate(gens) for h in gens[:i])
    assert len((ROOT/'final_message.md').read_text())<3000
    files=sorted(p for p in (ROOT/'scripts').iterdir() if p.suffix in ('.py','.cpp','.g','.sh'))
    files+=[ROOT/'K1_REPORT.tex',ROOT/'final_message.md',ROOT/'TODO.md']
    if (ROOT/'results/K1_REPORT.pdf').exists():files.append(ROOT/'results/K1_REPORT.pdf')
    files+=sorted(p for p in (ROOT/'results').iterdir() if p.suffix=='.json' and p.name not in ('verification.json','reproduction.json','latex_build.json'))
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    out=dict(complete=True,environment=os.environ['CONDA_DEFAULT_ENV'],python=sys.executable,
             verdict='PROVED m_2(M)=15; B905 NOT-KILLED',
             Monster_maximum_rank=15,Monster_fused_parameters=504301,Monster_unfused_parameters=2040404,
             sole_fixed_dimension_exception=dict(case=0,rank_A=1,permutation_number=127232,
                 fixed_basis=fixed,quadratic_data=refinement,ambient_bound=14),
             new_full_Niemeier_exclusions=['E8^3','E6^4'],
             remaining_Niemeier=['A1^24','A3^8','A5^4 D4','A7^2 D5^2','A9^2 D6','A11 D7 E6','A15 D9','A17 E7','D4^6','D6^4','D8^3','D10 E7^2','D12^2','D16 E8','Leech'],
             nonlattice_cases_still_open=23,hashes=hashes)
    (ROOT/'results/verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print('All completed certificates agree; verified hashes for',len(hashes),'files.')

if __name__=='__main__':main()
