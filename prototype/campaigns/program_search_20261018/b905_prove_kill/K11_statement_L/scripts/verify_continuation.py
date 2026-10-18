"""Read back new certificates and check their arithmetic and declared scope.

Root-phase rank bounds are re-enumerated with a separate row-reduction
implementation; neighbour isometries and every stored E8 maximal witness
are checked against the original exact anomaly congruence.
"""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from lattice_exact import (assert_even_unimodular,binary_basis,binary_kernel,
    binary_span,bits,bw32_basis,cocycle,compose,integral,integer_kernel,mask)
from check_certificates import type_congruences
from search_bw32 import f2_rows,witt_index

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results"


def read(name):
    return json.loads((OUT/name).read_text())


def check_glue(G,gens,record):
    T = sp.Matrix(record["basis"])
    assert integral(T) and abs(T.det()) == record["index"]
    D = smith_normal_form(T,domain=sp.ZZ)
    assert [abs(int(D[i,i])) for i in range(G.rows) if abs(D[i,i])>1] == record["invariant_factors"]
    start = 0
    product = 1
    for part in record["components"]:
        n,chi = part["rank"],part["character"]
        U = T[:,start:start+n]
        for j,S in enumerate(gens):
            assert S*U == (-1)**(chi>>j&1)*U
        assert (U.T*G*U).det() == part["determinant"]
        # Check primitivity independently from the construction's kernel routine.
        snf = smith_normal_form(U,domain=sp.ZZ)
        assert all(abs(snf[j,j])==1 for j in range(n))
        product *= part["determinant"]
        start += n
    assert start == G.rows and product == G.det()*record["index"]**2


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    glue = read("glue_neighbors.json")
    for rec in glue["sharp_actions"]:
        d = read(rec["name"]+".json")
        G = sp.Matrix(d["gram"])
        gens = [sp.Matrix(S) for S in d["lattice_image_generators"]]
        M = sp.Matrix(d["bridge"]["M_basis"])
        check_glue(G,gens,rec["L_glue"])
        check_glue(M.T*G*M/2,[M.inv()*S*M for S in gens],rec["N_glue"])
    old = read("e8_exhaustive.json")
    w = old["reflection"]["sharp_nonmaximal_toral_witness"]
    G = sp.Matrix(w["gram"])
    gens = [sp.Matrix(w["images"][i]["matrix"]) for i in [1,2]]
    check_glue(G,gens,glue["sharp_defect_one"]["L_glue"])
    for d in glue["sharp_defect_one"]["all_nonzero_toral_neighbours"]:
        T,H = sp.Matrix(d["basis"]),sp.Matrix(d["gram"])
        assert H == T.T*G*T and abs(T.det()) == 1 and not integral(T)
        assert_even_unimodular(H)
        check_glue(H,[T.inv()*S*T for S in gens],d["glue"])
        assert d["glue"]["index"]==2
    f = glue["relaxed_conditions_countermodel"]
    eqs = f["equations"]
    assert len(binary_basis(r for r,s in eqs)) == 32
    assert len(binary_basis(r|(s<<64) for r,s in eqs)) == 33
    klein = glue["klein_permutation_example"]
    check_glue(sp.Matrix(klein["gram"]),[sp.Matrix(S) for S in klein["generators"]],klein["glue"])
    assert klein["glue"]["invariant_factors"] == [2,2,4]
    print("glue certificates passed",flush=True)

    e8 = read("e8_glue_search.json")
    assert e8["image_subspaces"] == sum(e8["image_rank_counts"].values()) == 29212
    assert len(e8["orbit_records"]) == 36
    assert sum(x["orbit_size"] for x in e8["orbit_records"]) == 3621
    rootgens = [sp.Matrix(S) for S in old["sign_image"]["generators"]]
    images = [sp.eye(8)]
    for S in rootgens:
        images += [T*S for T in list(images)]
    C = cocycle(G)
    checked_witnesses = 0
    for orbit in e8["orbit_records"]:
        assert orbit["section_representatives"] == 1 << (orbit["section_affine_dimension"]-orbit["torus_conjugation_dimension"])
        if orbit["witness"] is None:
            assert orbit["type_zero_sections"] == 0
            continue
        ww = orbit["witness"]
        acts = [(sp.eye(8),0)]
        generator_actions = [(images[x],ww["phase_assignment"]>>(8*i)&255)
                             for i,x in enumerate(ww["generator_words"])]
        generator_actions += [(-sp.eye(8),0)]
        for a in generator_actions:
            assert compose(C,a,a) == (sp.eye(8),0)
            assert all(compose(C,a,z) == compose(C,z,a) for z in generator_actions)
            acts += [compose(C,z,a) for z in list(acts)]
        kb = ww["toral_basis_masks"]
        K = sp.Matrix.hstack(*(bits(x,8) for x in kb)) if kb else sp.zeros(8,0)
        rank = len(generator_actions)+len(kb)
        assert rank == orbit["maximum_rank"] <= 5
        for S,p in acts:
            assert all(x%2==0 for x in (S-sp.eye(8))*K)
            type_congruences(G,S,p,integer_kernel(S-sp.eye(8)),K)
        checked_witnesses += 1
    assert sum(x["section_representatives"] for x in e8["orbit_records"]) == 49184
    assert e8["not_excluded"] == 0
    print("E8 stored witnesses passed",checked_witnesses,flush=True)

    expanded = read("expanded_search.json")
    co = expanded["coordinate_subspace_exhaustion"]
    assert sum(co["upper_rank_counts"].values()) == co["subspaces"] == 65536
    assert max(map(int,co["upper_rank_counts"])) <= 20 and co["not_excluded"] == 0
    assert len(expanded["random_BW_records"]) == 384 and expanded["random_BW_not_excluded"] == []
    BW = bw32_basis()
    bwG = BW.T*BW/8
    for i,d in enumerate(expanded["neighbour_records"]):
        J = bwG if d["seed"]=="BW32" else sp.Matrix(d["seed_gram"])
        T,H = sp.Matrix(d["basis"]),sp.Matrix(d["gram"])
        n = H.rows
        assert H==T.T*J*T and abs(T.det())==1 and not integral(T)
        assert integral(2*T)
        assert_even_unimodular(H)
        # Intersection index: the fractional columns of T modulo Z^n span
        # exactly one nonzero binary class after multiplication by two.
        assert len(binary_basis(mask(2*T[:,j]) for j in range(n)))==1
        S = [sp.Matrix(x) for x in d["generators"]]
        for s in S:
            assert integral(s) and s*s==sp.eye(n) and s.T*H*s==H
        F = tuple(binary_kernel([r for s in S for r in f2_rows((s-sp.eye(n)).tolist())],n))
        assert list(F)==d["fixed_basis"]
        V = sp.Matrix.hstack(*(bits(x,n) for x in F)) if F else sp.zeros(n,0)
        assert witt_index(V.T*H*V)==d["singular_index"]
        if "orthogonal_root_masks" in d:
            U = [integer_kernel(s+sp.eye(n)) for s in S if s!=-sp.eye(n)]
            assert all(u.cols==1 and (u.T*H*u)[0]==2 for u in U)
            assert all((u.T*H*v)[0]==0 for j,u in enumerate(U) for v in U[:j])
            rr = len(binary_basis(mask(u) for u in U))
            assert rr==d["root_residue_rank"]
            assert d["upper_rank"]==(n//2+1 if rr==len(U) else None)
        elif i not in expanded["neighbours_not_excluded"]:
            assert d["upper_rank"] is None or 8*d["upper_rank"]<=5*n
    assert len(expanded["neighbour_records"]) == 118
    assert len({(d["seed"],d["toral_mask"]) for d in expanded["neighbour_records"]}) == 111
    print("all neighbour arithmetic passed",flush=True)

    frame = read("frame_phase_search.json")
    assert {x["neighbour_record"] for x in frame["records"]} == set(expanded["neighbours_not_excluded"])
    allword = (1<<32)-1
    total = 0
    for d in frame["records"]:
        nr = expanded["neighbour_records"][d["neighbour_record"]]
        H = sp.Matrix(nr["gram"])
        U = sp.Matrix(d["root_basis"])
        assert integral(U) and U.T*H*U==2*sp.eye(32)
        assert integral(2*U.inv())
        cb = binary_basis(mask(2*U.inv()[:,j]) for j in range(32))
        assert list(cb)==d["glue_code_basis"] and len(cb)==16
        words = d["image_sign_words"]
        b = len(words)
        for s,wrd in zip(nr["generators"],words):
            assert sp.Matrix(s)*U == U*sp.diag(*[(-1 if wrd>>j&1 else 1) for j in range(32)])
        eqs = d["root_phase_equations"]
        expected = []
        for i,wrd in enumerate(words):
            expected.extend((((p&~wrd)&allword)<<(32*i),(p&wrd).bit_count()%2) for p in cb)
            for j,v in enumerate(words[:i]):
                expected.extend((((p&v)<<(32*i))^((p&wrd)<<(32*j)),0) for p in cb)
        expected.extend((1<<(32*i+j),0) for j,i in d["phase_gauges"])
        assert [list(x) for x in expected] == eqs
        null = d["homogeneous_basis"]
        p0 = d["particular_solution"]
        assert len(binary_basis(null))==d["phase_affine_dimension"]==32*b-len(binary_basis(r for r,s in eqs))
        assert all((r&p0).bit_count()%2==s for r,s in eqs)
        assert all((r&v).bit_count()%2==0 for r,s in eqs for v in null)
        digest = hashlib.sha256()
        count = 0
        for v in binary_span(null):
            p = p0^v
            a = [p>>(32*i)&allword for i in range(b)]
            zz = [allword]+[(allword^w)&(allword^x) for w,x in zip(words,a)]
            zr = len(binary_basis(zz))
            if zr < d["certified_minimum_Z_rank"]:
                zz += [(words[i]&a[j])^(words[j]&a[i]) for i in range(b) for j in range(i)]
                zr = len(binary_basis(zz))
            assert zr>=d["certified_minimum_Z_rank"]
            digest.update(p.to_bytes(4*b,'little'))
            count += 1
        assert count==d["phase_maps_exhausted"]==1<<len(null)
        assert digest.hexdigest()==d["phase_enumeration_sha256"]
        assert b+nr["fixed_dimension"]-d["certified_minimum_Z_rank"]==d["upper_anomaly_free_rank"]<=20
        total += count
        print("independent root-phase rank check",d["neighbour_record"],count,flush=True)
    assert total==339968 and frame["not_excluded"]==0
    files = ["glue_neighbors.json","e8_glue_search.json","expanded_search.json","frame_phase_search.json"]
    result = {"status":"passed","python":sys.executable,
        "E8_image_subspaces":29212,"E8_lift_representatives":49184,
        "E8_maximal_witnesses_rechecked":checked_witnesses,
        "BW_coordinate_subspaces":65536,"BW_random_subspaces":384,
        "neighbour_trials":118,"distinct_seed_residue_pairs":111,
        "independently_reenumerated_root_phase_maps":total,
        "unexcluded_neighbour_images_after_all_stages":0,"universal_Statement_L":"open",
        "result_sha256":{f:hashlib.sha256((OUT/f).read_bytes()).hexdigest() for f in files}}
    (OUT/"continuation_verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)


if __name__ == "__main__":
    main()
