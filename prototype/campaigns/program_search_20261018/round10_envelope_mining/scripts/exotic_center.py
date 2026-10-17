"""Published extended-Haagerup center data and exact subcategory obstruction.

Gannon--Morrison (arXiv:1606.07165), equation (9). For any fusion
subcategory D, FPdim(C)/FPdim(D) must be an algebraic integer. In Q(zeta13)
the power basis 1,z,...,z^11 is an integral basis, so this is checked exactly.
"""
import json,pathlib,itertools
from flint import fmpq_poly as P
from wzw_corpus import Cyclo,enc
ROOT=pathlib.Path(__file__).resolve().parents[1]

def build():
    K=Cyclo(13); z=K.powers
    a=z[1]+z[-1]+z[5]+z[-5]; b=z[2]+z[-2]+z[3]+z[-3]
    s0=(P([7])-5*b)/65
    D=K.inv(s0)
    dims=[P([1]),K.mul((P([12])+5*a+5*b)/65,D),K.mul((P([7])-5*a)/65,D),
          D/5,K.mul((P([1])+a+2*b)/13,D),K.mul((P([1])+2*a+b)/13,D),K.mul((-a+b)/13,D)]
    mults=[1,1,1,7,4,4,4]
    sq=[K.mul(d,d) for d in dims]; delta=K.mul(D,D)
    assert sum((n*x for n,x in zip(mults,sq)),P([]))==delta
    row=dict(id='Center_extended_Haagerup',family='extended_Haagerup_center',modular=True,
       rank=22,invertibles=1,invertible_exponent=1,fs_exponent=65,twist_order=65,linear_T_conductor=65,
       central_charge_mod8='0',boundary_count=4,
       boundary_source='Grossman-Morrison-Penneys-Peters-Snyder arXiv:1810.06076 Theorem 1.1 and Section 2.1',
       dimension_histogram=[[enc(d),m] for d,m in zip(dims,mults)],global_dimension=enc(delta),dmax=enc(dims[1]),
       dimension_field_presentation={'conductor_containing_field':13,'generator':'z=exp(2*pi*i/13)','modulus':'Phi_13(z)'},
       adjoint_dimension=enc(delta),universal_grading_order=1,
       realization='actual center of realized extended Haagerup fusion category; Gannon-Morrison equation (9)',
       galois_orbits=None,max_fusion_multiplicity=None)
    candidates=[]; tested=0
    for counts in itertools.product(*[range(n+1) for n in mults[1:]]):
        counts=(1,)+counts; tested+=1
        subdim=sum((n*x for n,x in zip(counts,sq)),P([]))
        quotient=K.mul(delta,K.inv(subdim))
        if all(q.denominator==1 for q in quotient.coeffs()):
            candidates.append({'counts':counts,'rank':sum(counts),'dimension':enc(subdim),'quotient':enc(quotient)})
    row['fusion_subcategory_count']=2 if len(candidates)==2 else None
    row['subcategory_certificate']={'dimension_multiset_candidates_tested':tested,'passing':candidates,
        'logic':'Every fusion subcategory contains the unit and has algebraic-integer FPdim quotient. Power basis is integral for Q(zeta13). If only trivial/full spectra pass, s=2.'}
    (ROOT/'results'/'exotic_center.json').write_text(json.dumps(row,indent=2)+'\n')
    print('EH center: dimension-subset candidates',tested,'passing',[(x['counts'],x['rank']) for x in candidates],flush=True)

if __name__=='__main__':build()
