"""GAP input for the monomial centralizer of the BW32 rank-20 witness."""
from pathlib import Path
import json
import numpy as np
import sympy as sp
from binary import echelon, pack, unpack
from lattices import Lattice,barnes_wall,integer_matrix
from search_lattices import polynomial_words

ROOT=Path(__file__).resolve().parents[1]

def main():
    data=json.loads((ROOT/'results'/'bw_rank20.json').read_text())
    Awords=list(echelon(pack(np.array(data['toral_basis']))));A=unpack(Awords,32)
    lattice=Lattice('BW32',*barnes_wall());_,words=polynomial_words()
    generators=[lattice.sign(w) for w in words]+[-np.eye(32,dtype=np.int64)]
    maps=[]
    for j in (2,3,4): maps.append([x^(1<<j) for x in range(32)])
    for source in range(5):
        for target in (2,3,4):
            if source!=target:
                maps.append([x^(((x>>source)&1)<<target) for x in range(32)])
    for mapping in maps:
        P=sp.zeros(32)
        for i,j in enumerate(mapping): P[i,j]=1
        generators.append(integer_matrix(lattice.basis*P*lattice.inverse))
    monomial_generator_count=len(generators)
    # A double Hadamard in the last three coordinates preserves BW32 and
    # commutes with every function of x0,x1. Together with the affine and
    # phase generators it supplies the Omega^+(6,2) factor of the centralizer.
    H=sp.zeros(32)
    for i in range(32):
        for j in range(32):
            if i&~12==j&~12:
                H[i,j]=sp.Rational((-1)**((i&j&12).bit_count()),2)
    generators.append(integer_matrix(lattice.basis*H*lattice.inverse))
    restrictions=[]
    for S in generators:
        assert np.array_equal(S @ lattice.gram @ S.T,lattice.gram)
        assert all(np.array_equal(S @ np.array(T),np.array(T) @ S) for T in data['sign_generators'])
        image=[]
        for v in pack(A @ S):
            coeff=0
            for j,w in enumerate(Awords):
                if v&(1<<(w.bit_length()-1)): v^=w;coeff^=1<<j
            assert v==0
            image.append(coeff)
        restrictions.append(unpack(image,16).tolist())
    input_record={'monomial_centralizer_order':2**25*168,
                  'full_clifford_centralizer_order':2**22*20160,
                  'monomial_generator_count':monomial_generator_count,
                  'restriction_generators':restrictions,
                  'interpretation':'RM(2,5) signs semidirect affine maps fixing x0,x1 pointwise; order 2^16 * 2^9 * |GL(3,2)|.'}
    (ROOT/'results'/'centralizer_input.json').write_text(json.dumps(input_record,indent=2)+'\n')
    code='gens := '+str(restrictions)+' * One(GF(2));;\n'
    code+='G := Group(gens{[1..'+str(monomial_generator_count)+']});;\nPrint("MONOMIAL_IMAGE_ORDER=",Size(G),"\\n");\n'
    code+='G := Group(gens);;\nPrint("FULL_IMAGE_ORDER=",Size(G),"\\n");\nQUIT;\n'
    (ROOT/'results'/'centralizer.g').write_text(code)

if __name__=='__main__': main()
