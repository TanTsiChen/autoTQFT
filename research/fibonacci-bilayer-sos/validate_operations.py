"""Arithmetic envelope for complete Fourier product transfers and compressed Gram."""
from math import sqrt
import numpy as np
from band_audit import gamma,up,fro,matrix_bound

def small_norms(matrix):
    e,V=np.linalg.eigh((matrix+matrix.conj().T)/2)
    orth=up(fro(V.conj().T @ V-np.eye(len(e)))+gamma(8*len(e)+16)*matrix_bound(V)*fro(V))
    r=up(fro(matrix @ V-V*e)+gamma(8*len(e)+16)*matrix_bound(matrix)*fro(V))
    delta=up((r+2*max(abs(e))*orth)/(1-orth))
    return e,delta

def product_transfer_error(op_cap,n,columns):
    """Physical-coordinate Fourier compression, then Vout* M Vin[:,columns].

    The frame used here is the unpolarized input frame, of norm < 1.001.
    The error in moving to its polar factor is counted once for the complete
    global transfer. The exact momentum Fourier blocks are orthonormal.
    """
    # Each point spin is diagonal or a weighted partial permutation. Its
    # C3^2 block has at most nine nonzeros per basis column. Local H has at
    # most 73 distinct outputs per configuration, independently of terms.
    # Combining momentum orbit sums can enlarge |M| by at most nine in norm.
    sparse_absolute=9*op_cap
    thin_frob=1.001*sqrt(columns)
    # Complete frame Vout has entrywise absolute spectral norm <= sqrt(n)*1.001.
    # The two factors of sqrt(n) that a naive norm-product bound would assign
    # to Vin and Vout are unnecessary: M Vin is bounded in Frobenius norm first.
    err_in=up((gamma(8*9*180+160)*sparse_absolute+gamma(8*180+160)*sparse_absolute)*thin_frob)
    return up(1.001*err_in+gamma(8*n+16)*sqrt(max(n,1))*1.002*(op_cap*thin_frob+err_in))

def reference_and_transfer_errors(b,audit,layout,K,sub):
    # Bound concatenated (H-E)P errors in Frobenius norm without loading B.
    from index_coercivity import transfer
    oa,ob=[x['orth'] for x in audit['sides']]
    # h<=262.35. Tensor polar-frame error is at most (oa+ob+oa*ob).
    polar=up((oa+ob+oa*ob)*(2+oa+ob+oa*ob)*262.35)
    # Reference-diagonal replacement changes the D operator on P by delta0.
    d0=up(sum(z['reference_error'] for z in audit['sides'])+4e-13)
    blocks=[]
    for n in range(-9,10,2):
        for kp in range(9):
            lp=sub(K,kp);na=len(b[0].E[n,kp]);nb=len(b[1].E[-n,lp])
            if not na or not nb:continue
            block=0.
            for m,k,l,i,j,e,sl in layout:
                if abs(n-m)>2:continue
                count=len(i);ai=len(np.unique(i));bi=len(np.unique(j))
                aerr=product_transfer_error(2.,na,ai)
                berr=product_transfer_error(1.,nb,bi)
                # Each individual column index is repeated at most the number
                # of opposite-species states in this source block.
                rep_a=int(np.bincount(i).max());rep_b=int(np.bincount(j).max())
                norm=9*transfer(sub(kp,k))*(1 if n==m else .5)
                # Use column 2-norm and the separable exact product; the one-spin
                # bounds 2 and 1 also cover the raising and lowering operators.
                x=norm*(1.004*aerr*sqrt(rep_a)+2.008*berr*sqrt(rep_b)+aerr*berr*sqrt(count)+gamma(25)*2.01*sqrt(count))
                if n==m and k==kp:
                    # Intralayer triangle bounds for exchange and chirality.
                    hbound=(210.,45.)
                    x+=product_transfer_error(hbound[0],na,ai)*sqrt(rep_a)+product_transfer_error(hbound[1],nb,bi)*sqrt(rep_b)
                    x+=gamma(32)*350*sqrt(count)
                block+=x*x
            if block:blocks.append(block)
    ncols=sum(len(s[3]) for s in layout)
    arith=up(sqrt(sum(blocks)))
    # Use operator rather than Frobenius norm for the two global polar and
    # reference errors. Both projectors onto the selected coordinates have norm 1.
    return up(arith+polar+d0),d0,dict(arithmetic=arith,polar=polar,reference=d0)

def schur_error(moments,b_error,d0,level):
    H,G,E=moments['H'],moments['G'],moments['E']
    g=float(moments['cut'])-level-d0
    if g<=0:raise ValueError('nonpositive complement')
    # In the coordinate representation of the unpolarized frame, the output
    # transfers have been compared to exactly polar-orthonormal coordinates.
    # A scalar reference shift on the full Hilbert space requires no change
    # of the product projections or cut selection.
    he,he_error=small_norms(H)
    hnorm=up(max(abs(he))+he_error)
    hraw=b_error+up(float(moments['source_hermiticity_error']))/2
    t_floor=float(he[0])-he_error-hraw
    if t_floor<=0:raise ValueError('P*D P is not certified positive')

    wt=up(sqrt(float(moments['weighted_frob2']))+1e-8)
    gamma_weight=up(1/g**.5*b_error+wt*(d0+2e-12)/(2*g)+2e-10)
    gerr=up(2*wt*gamma_weight+gamma_weight**2+2*float(moments['gram_error'])+gamma(2000)*wt**2)
    mnorm,mdiff=small_norms(H+G)
    mu=up(hraw+gerr+gamma(4)*hnorm)
    margin=float(mnorm[0])-mdiff-mu
    if margin<=0:raise ValueError('uncertified Schur inverse')
    from scipy.linalg import solve
    Y=solve(H+G,H,assume_a='her')
    resid=up(fro((H+G) @ Y-H)+gamma(8*len(H)+24)*matrix_bound(H+G)*fro(Y))
    yn=up(hnorm/(float(mnorm[0])-mdiff)+resid/(float(mnorm[0])-mdiff))
    # Exact Y is close to the retained solve. Bound H T^{-1} H by two
    # applications of the inverse perturbation identity in operator norm.
    solver=up((hnorm+hraw)*(resid+hraw+mu*yn)/margin+hraw*yn)
    A=np.diag(E-level)+H @ Y
    mul=up(gamma(8*len(H)+28)*matrix_bound(H)*fro(Y)+3e-11)
    e,ediff=small_norms((A+A.conj().T)/2)
    delta=up(solver+mul+ediff+d0)
    return list(e[:4]),delta,dict(transfer=b_error,weighted_gram=gerr,normal_matrix=mu,compression_positive_floor=t_floor,normal_positive_floor=margin,solve=solver,roundoff=mul+ediff,reference=d0)
