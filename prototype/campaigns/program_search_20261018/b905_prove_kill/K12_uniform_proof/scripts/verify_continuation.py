#!/usr/bin/env python
"""Independent exact checks for continuation results; no producer imports."""
from fractions import Fraction as Q
import hashlib
import itertools
import json
import math
import os
from pathlib import Path

from flint import fmpz_mat
import sympy as s

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"


def read(name): return json.loads((OUT/name).read_text())


def field_data(degree):
    polys={5:37,6:67,7:131,10:1033,11:2053}
    modulus=polys[degree]; size=1<<degree
    def product(a,b):
        out=0
        for i in range(degree):
            if b&(1<<i): out^=a<<i
        for i in range(2*degree-2,degree-1,-1):
            if out&(1<<i): out^=modulus<<(i-degree)
        return out
    def exponent(a,e):
        result=1
        for bit in bin(e)[2:]:
            result=product(result,result)
            if bit=="1": result=product(result,a)
        return result
    trace=[]
    for a in range(size):
        total=0
        for i in range(degree): total^=exponent(a,1<<i)
        assert total in (0,1)
        trace.append(total)
    inv=[0]+[exponent(a,size-2) for a in range(1,size)]
    assert all(product(a,inv[a])==1 for a in range(1,size))
    kloosterman=[sum(1 if trace[x]^trace[product(t,inv[x])]==0 else -1
                    for x in range(1,size)) for t in range(size)]
    return size,product,trace,kloosterman


def verify_singer_congruence(r):
    row=read(f"singer_c16_congruences_r{r}.json")
    size,mul,tr,K=field_data(r)
    odd=[a for a in range(size) if tr[a]]
    values=row["residue_solution"]
    assert len(values)==len(odd)
    lookup=dict(zip(odd,values))
    for a in range(1,size):
        value=sum(K[mul(a,b)]*x for b,x in zip(odd,values))
        if tr[a]: assert (value-size//2*lookup[a])%row["modulus"]==0
        else: assert (value+32)%(size//16)==0
    assert (sum(values)-32)%(size//16)==0


def orbit_singer(r):
    size,mul,tr,K=field_data(r)
    labels=["0","A","B"]+list(range(1,size))
    rows=[]
    for a in labels:
        if a=="0": row=[1]+[size-1]*(size+1)
        elif a=="A": row=[1,size-1,-1]+[-1]*(size-1)
        elif a=="B": row=[1,-1,size-1]+[-1]*(size-1)
        else: row=[1,-1,-1]+[K[mul(a,b)] for b in range(1,size)]
        rows.append(row)
    return labels,[0,0,0]+tr[1:],rows


def verify_odd_product():
    row=read("modular_odd_singer_5_6.json")
    la,pa,fa=orbit_singer(5);lb,pb,fb=orbit_singer(6)
    labels=list(itertools.product(range(len(la)),range(len(lb))))
    odd=[(i,j) for i,j in labels if pa[i]^pb[j]]
    values=row["residue_solution"];lookup=dict(zip(odd,values))
    assert len(values)==1120 and len(labels)==2244
    for i,j in labels:
        value=sum(fa[i][k]*fb[j][l]*x for (k,l),x in zip(odd,values))
        if (i,j) in lookup: assert (value-1024*lookup[i,j])%row["modulus"]==0
        else: assert (value+32)%128==0


def polynomial_value(x,y,parity,value,vacuum,v):
    C=Q(x+2*y,2); D=Q(x*x,256); A=Q(x*(x+2*y),32)
    if parity:
        return value*A*(C*C-64*D)+Q(8192,v)*A*D
    return vacuum*(C**4-112*C*C*D+3072*D*D)+value*(C*C*D-64*D*D)+Q(65536,v)*D*D


def verify_mixed(path):
    row=json.loads(path.read_text())
    if row["result"]!="sat": return False
    a,b=row["orthogonal_rank"],row["singer_rank"]
    u=2**a; v=2**(a+b)
    local=[[1,(u*u+u-2)//2,(u*u-u)//2],[1,u//2-1,-u//2],[1,-u//2-1,u//2]]
    labels,parity,F=orbit_singer(b)
    entries=row["low_multiplicities"]
    assert len(entries)==3*len(labels)
    for t,entry in enumerate(entries):
        i,j=divmod(t,len(labels))
        assert entry["orthogonal_label"]==i and entry["singer_label"]==labels[j]
        assert entry["parity"]==int((i==2)^bool(parity[j]))
        assert isinstance(entry["value"],int) and entry["value"]>=0
    for x,y in [(1,0),(0,1),(1,1),(1,2),(2,1)]:
        values=[polynomial_value(x,y,e["parity"],e["value"],int(t==0),v) for t,e in enumerate(entries)]
        for t,e in enumerate(entries):
            i,j=divmod(t,len(labels))
            rhs=sum(local[i][k]*F[j][l]*values[k*len(labels)+l] for k in range(3) for l in range(len(labels)))
            lhs=v*polynomial_value(-y,-x,e["parity"],e["value"],int(t==0),v)
            assert lhs==rhs
    return True


def verify_hnf(c,blocks):
    data=read(f"modular_hnf_c{c}_"+"_".join(map(str,blocks))+".json")
    x,y=s.symbols("x y"); k=c//8; v=2**sum(blocks)
    C=(x+2*y)/2; D=x*x/256; A=x*(x+2*y)/32
    labels=list(itertools.product(range(3),repeat=len(blocks)))
    parity=[sum(a==2 for a in row)%2 for row in labels]
    polynomials=[[s.Poly(s.expand(C**(2*k-2*j)*D**j),x,y) for j in range(k+1)],
                 [s.Poly(s.expand(A*C**(2*k-2*j-2)*D**j),x,y) for j in range(k)]]
    offsets=list(itertools.accumulate([0]+[k+1-p for p in parity]))
    mats=[]
    for rank in blocks:
        w=2**rank
        mats.append([[1,(w*w+w-2)//2,(w*w-w)//2],[1,w//2-1,-w//2],[1,-w//2-1,w//2]])
    equations=[]; rhs=[]
    for i,p in enumerate(parity):
        if not p:
            row=[0]*offsets[-1];row[offsets[i]]=1
            equations.append(row);rhs.append(int(i==0))
    for i,label in enumerate(labels):
        for h in range(2*k+1):
            equation=[s.Rational(0)]*offsets[-1]
            for b,poly in enumerate(polynomials[parity[i]]):
                transformed=s.Poly(poly.as_expr().subs({x:-y,y:-x},simultaneous=True),x,y)
                equation[offsets[i]+b]+=v*transformed.coeff_monomial(x**h*y**(2*k-h))
            for j,other in enumerate(labels):
                factor=math.prod(mats[t][label[t]][other[t]] for t in range(len(blocks)))
                for b,poly in enumerate(polynomials[parity[j]]):
                    equation[offsets[j]+b]-=factor*poly.coeff_monomial(x**h*y**(2*k-h))
            denominator=math.lcm(*(int(a.q) for a in equation))
            row=[int(a*denominator) for a in equation];gcd=math.gcd(*row)
            if gcd: equations.append([a//gcd for a in row]);rhs.append(0)
    def row_basis(rows):
        H=fmpz_mat(rows).hnf()
        return [tuple(int(H[i,j]) for j in range(H.ncols())) for i in range(H.nrows())
                if any(H[i,j] for j in range(H.ncols()))]
    cols=[list(a) for a in zip(*equations)]
    assert row_basis(cols)!=row_basis(cols+[rhs])
    assert data["result"]=="integer_infeasible"


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    status=(ROOT/"final_message.md").read_text().splitlines()[0]
    assert status.startswith("STATUS: OPEN ")
    assert (ROOT/"ARISTOTLE_TARGETS.txt").read_text().splitlines()[0]==status
    assert (ROOT/"K12_REPORT.tex").read_text().splitlines()[0]=="% "+status
    assert len((ROOT/"final_message.md").read_text())<2500
    structural=read("continuation_structural_results.json")["charge_minimal_counterexample"]
    assert structural["glue_generator_rank_minimum"]==5
    assert structural["glue_generator_rank_minimum_at_c32"]==6
    # Independent first-t coefficient check by direct truncated substitution.
    x,y,t=s.symbols("x y t")
    for row in read("joint_half_weight_gap.json"):
        k=row["c"]//8
        for j in range(k):
            # S sends x to -y and y to -x; substitute the first theta jets.
            sx=-(1-8*t);sy=-16*t
            form=sx*(sx+2*sy)/32*((sx+2*sy)/2)**(2*k-2-2*j)*(sx*sx/256)**j
            constant=s.Rational(1,2**(2*k+3+6*j))
            assert s.expand(form).coeff(t,0)==constant
            assert s.expand(form).coeff(t,1)==constant*16*(3*k-2-4*j)
        assert row["no_half_weight_rank_upper_bound"]=={16:5,24:13,32:22,40:29}[row["c"]]
    for row in read("full_character_lp.json"):
        v=2**row["r"];ns=Q(row["seed_nonzero_singular_weight_one"])
        m=Q(row["seed_nonsingular_weight_half"])
        assert ns>=0 and m>=0 and (v-1)*ns==496
        assert v*(v-1)*m/2==v-32
        assert Q(row["exact_LP_optimum"])==0
        assert row["integer_feasible"] is False and ns.denominator>1
        assert row["all_Lagrangian_V1"]==31*row["c"]
        assert 0<=row["r"]-8<=row["c"]//2
    # Verify the root obstruction by a different pivot convention.
    root=read("root_sign_realization_rejection.json")
    def rank(rows,width):
        a=rows[:];i=0
        for bit in range(width):
            candidates=[j for j in range(i,len(a)) if (a[j]>>bit)&1]
            if not candidates: continue
            j=candidates[0];a[i],a[j]=a[j],a[i]
            for j in range(i+1,len(a)):
                if (a[j]>>bit)&1:a[j]^=a[i]
            i+=1
        return i
    coeff=root["equation_coefficient_masks"];rhs=root["equation_rhs"]
    assert rank(coeff,64)==56
    assert rank([a+(b<<64) for a,b in zip(coeff,rhs)],65)==57
    basis=root["code_generator_masks"]
    words=[0]
    for word in basis: words += [a^word for a in words]
    assert len(set(words))==16 and all(a.bit_count()>=4 for a in words if a)
    assert all((a&b).bit_count()%2==0 for a in words for b in words)
    cases=[(16,[3,4,4]),(24,[5,5,6]),(32,[7,7,7]),(40,[8,9,9])]
    for c,blocks in cases: verify_hnf(c,blocks)
    for r in (10,11): verify_singer_congruence(r)
    verify_odd_product()
    mixed=[p.name for p in sorted(OUT.glob("modular_c16_mixed_*.json")) if verify_mixed(p)]
    # Exhaustive sanity check of the single-quadratic zero-count argument.
    functions=0
    for N in (3,4):
        monomials=[lambda x,i=i:(x>>i)&1 for i in range(N)]
        monomials += [lambda x,i=i,j=j:((x>>i)&1)*((x>>j)&1) for i in range(N) for j in range(i)]
        for mask in range(2**len(monomials)):
            zeros=sum(sum(f(x) for i,f in enumerate(monomials) if (mask>>i)&1)%2==0 for x in range(2**N))
            assert zeros%2==0
            functions+=1
    for name,digest in read("run_metadata.json")["input_sha256"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    out={"status":"PASS","rational_LP_charges":[16,24,32,40],
         "independent_integer_HNF_exclusions":[{"c":c,"blocks":b} for c,b in cases],
         "independently_verified_Singer_residue_ranks":[10,11],
         "independently_verified_odd_product_congruences":[2244,1120],
         "full_S_verified_mixed_integer_vectors":mixed,"quadratic_functions_checked":functions,
         "root_phase_ranks":[56,57],"input_files_unchanged":True,"full_Statement_L_proved":False,
         "joint_half_weight_gap_bounds":[5,13,22,29],
         "unrestricted_integer_IP_optimum":"unresolved",
         "tex_sha256":hashlib.sha256((ROOT/"K12_REPORT.tex").read_bytes()).hexdigest()}
    (OUT/"continuation_verification.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out),flush=True)


if __name__=="__main__":main()
