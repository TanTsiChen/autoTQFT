import sympy as sp
x=sp.symbols('x')
for k,sub,lab,poly in [(4,19,'SU3_4',x**3-69*x**2-1500*x-5993),(6,38,'SU3_6',x**3-615*x**2-11706*x-33337)]:
    K=k+3
    D=3*K**2/(64*sp.sin(sp.pi/K)**4*sp.sin(2*sp.pi/K)**2)
    val=sp.N(D-sub,30)
    print(lab, val, sp.N(poly.subs(x,val),20), sp.Poly(poly,x).is_irreducible, [sp.N(r,12) for r in sp.Poly(poly,x).nroots()])
    # exact: minimal polynomial via cos
    c=sp.cos(2*sp.pi/K)
    mp_=sp.minimal_polynomial(D-sub,x); print('  exact minpoly',mp_)
K=7; D=3*K**2/(64*sp.sin(sp.pi/K)**4*sp.sin(2*sp.pi/K)**2)
print('PSU3_4 minpoly', sp.minimal_polynomial(D/3-5+2-6,x))
