"""Independent certificates, legacy-equation indexing, and full control pentagons."""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import sympy as sp

from associator_linear import ExactLinear
from associator_cubic import cubic
from izumi_experiment import affine_basis, cubic_block, trivial_branch
from spherical_experiment import cuntz_matrices
from target_survey import from_blocks
from trivial_branch_exact import exact_z3_plus_6, z3_plus_6_data


def main():
    out = Path("results/associator_6_4")
    patterns = json.loads((out/"integrated_patterns.json").read_text())
    for r in patterns:
        A = sp.Matrix(r["A"])
        b0,b1 = sp.Matrix(r["b0"]),sp.Matrix(r["b1"])
        if "y" in r:
            y=sp.Matrix([sp.Rational(v) for v in r["y"]])
            assert y.T*A == sp.zeros(1,A.cols)
            assert (y.T*b0)[0] == 2 and (y.T*b1)[0] == 1
        else:
            for key,rhs in (("v0",b0),("v1",b1)):
                assert A*sp.Matrix([sp.Rational(v) for v in r[key]]) == rhs
    manifest=json.loads((out/"paired_branches.json").read_text())
    linear=[json.loads(line) for line in (out/"linear_exact.jsonl").read_text().splitlines()]
    assert len(manifest)==len(linear)==1404
    assert {r["id"] for r in manifest} == {r["id"] for r in linear}
    assert all(r["status"]=="survives_linear" for r in linear)
    print("All saved integrated certificates/witnesses and linear inventory coverage verified",flush=True)

    engine=ExactLinear()
    linear_checks=[]
    cases=[from_blocks(6,[(0,0,1),(1,1,2),(3,2,1)],beta=b,refinement=a)
           for b,a in product((1,5),(0,1))]
    cases += [from_blocks(6,[(0,0,2),(2,2,2)],epsilon=-1,beta=b,refinement=a)
              for b,a in product((1,5),(0,1))]
    for br in cases:
        r=engine.run(br,keep=True)
        b0,Z,err,hd=affine_basis(br)
        assert r["homogeneous_dimension"]==hd
        assert r["affine_dimension"]==Z.shape[-1]
        assert err<1e-12
        # An independent legacy C*-coordinate basis is a real form of the
        # exact linear solution space. Compare all dimensions and phases.
        a,ch,c=engine.phases(br)
        bp,ap,chp,cp=br.phases()
        zeta=np.exp(2j*np.pi/72)
        phase_error=max(np.max(abs(zeta**np.array(a)-ap)),
                        np.max(abs(zeta**np.array(ch)-chp)),
                        np.max(abs(zeta**np.array(c)-cp)))
        assert phase_error<1e-13
        linear_checks.append({"id":br.label(),"homogeneous":hd,
                              "affine":Z.shape[-1],"phase_error":float(phase_error)})

    # Compare the new algebraic cubic polynomials, specialized to constants,
    # with the independent pre-existing tensor-contraction implementation.
    rng=np.random.default_rng(96004)
    worst=0.0
    for br in cases:
        array=rng.normal(size=(6,4,4,4,4))+1j*rng.normal(size=(6,4,4,4,4))
        B={node:{():array[node]} for node in product(range(6),*[range(4)]*4)}
        C={node:{():array[node].conjugate()} for node in B}
        phase=engine.phases(br)
        numerical=SimpleNamespace(phases=lambda _:phase,
            zpow=np.exp(2j*np.pi*np.arange(72)/72),sqrt6=np.sqrt(6))
        for h,ell in ((0,0),(1,2),(3,5)):
            legacy=cubic_block(br,array,h,ell)
            for _ in range(5):
                ix=tuple(int(v) for v in rng.integers(0,4,size=6))
                value=cubic(numerical,br,(B,C,1/br.d),h,ell,ix).get((),0)
                worst=max(worst,abs(value-legacy[ix]))
    assert worst<2e-11,worst
    print("Nontrivial-character/FS/phase linear and cubic indexing cross-checks passed",flush=True)

    exact=exact_z3_plus_6()
    field,q,ii,z,c,d,a,b,reverse=z3_plus_6_data()
    arr=np.empty((3,2,2,2,2),complex)
    for node in product(range(3),*[range(2)]*4):
        arr[node]=complex(field.to_sympy(b(*node)).evalf())
    trees,M=cuntz_matrices(trivial_branch(3,2),arr)
    full36=trees.verify()
    F=trees.F[3,3,3,3]
    full36["specified_reverse_error"]=float(max(np.max(abs(F @ M-np.eye(len(F)))),np.max(abs(M @ F-np.eye(len(F))))))
    assert full36["pentagon_max"]<1e-12 and full36["specified_reverse_error"]<1e-12

    scalar=[]
    for sign in (1,-1):
        br=replace(trivial_branch(3,1),dimension_sign=sign)
        t=1/br.d
        omega=np.exp(2j*np.pi/3)
        x=np.sqrt(complex((t+1)/4))
        bs=np.array([-t,omega*(t/2+1j*x),omega*(t/2-1j*x)])
        rev=np.array([1,omega,omega])*bs[(-np.arange(3))%3]
        trees,M=cuntz_matrices(br,bs.reshape(3,1,1,1,1),rev.reshape(3,1,1,1,1))
        result=trees.verify()
        F=trees.F[3,3,3,3]
        result.update(dimension_sign=sign,specified_reverse_error=float(max(
            np.max(abs(F @ M-np.eye(len(F)))),np.max(abs(M @ F-np.eye(len(F)))))))
        assert result["pentagon_max"]<1e-12 and result["specified_reverse_error"]<1e-12
        scalar.append(result)
    print("Exact Z3+6 equations and all fusion-tree control pentagons passed, including negative dimension",flush=True)
    results={"integrated_patterns_checked":len(patterns),"linear_entries_checked":len(linear),
             "independent_linear_checks":linear_checks,"cubic_crosscheck_max":float(worst),
             "Z3_plus_6_exact":exact,"Z3_plus_6_full_pentagons":full36,
             "Z3_k1_full_pentagons":scalar}
    (out/"validation.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__=="__main__":
    main()
