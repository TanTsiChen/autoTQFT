"""Exact local carrier and phase-matrix constructors for round fifteen."""
from itertools import product
from pathlib import Path
import sys
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_decomp
from lattice_exact import binary_kernel, binary_basis, cocycle, f_coeff, f_eval, integral, mask


def carrier(m, s):
    n = m+2*s
    I = sp.eye(n)
    h = sp.Matrix([1]*m+[v for _ in range(s) for v in (2, 0)])
    glue = [h]+[2*(I[:, 0]+I[:, j]) for j in range(1, m)]
    glue += [2*(I[:, 0]+I[:, m+2*j]+I[:, m+2*j+1]) for j in range(s)]
    T = hermite_normal_form(sp.Matrix.hstack(4*I, *glue))/4
    return T, glue


def system(T, B):
    n = T.rows
    I = sp.eye(n)
    signs = [T.inv()*sp.diag(*[-1 if w >> i & 1 else 1 for i in range(n)])*T for w in B]
    assert all(integral(S) for S in signs)
    rows = []
    for j, S in enumerate(signs):
        for l in range(n):
            row = [0]*(n*len(B))
            row[n*j:n*(j+1)] = list((I+S)[:, l])
            rows.append(row)
        for k in range(j):
            for l in range(n):
                row = [0]*(n*len(B))
                row[n*j:n*(j+1)] = list((signs[k]-I)[:, l])
                row[n*k:n*(k+1)] = list((I-S)[:, l])
                rows.append(row)
    return signs, sp.Matrix(rows)


def rhs_for(G, signs):
    n = G.rows
    C = cocycle(G)
    fs = [f_coeff(C, S) for S in signs]
    rhs = []
    for j, S in enumerate(signs):
        rhs += [f_eval(fs[j], S[:, l]) for l in range(n)]
        for k in range(j):
            rhs += [f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], signs[k][:, l]) for l in range(n)]
    return rhs

