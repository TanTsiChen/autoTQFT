"""Measured two-ray cut purity as a quadratic on the Bloch sphere.

This is not a phase classification. A posteriori quadratic bounds accompany
numerical extrema, including nonstationarity and wrong-curvature defects.
"""
import numpy as np
from scipy.optimize import minimize

def purity_quadratic(blocks):
    c=0.;b=np.zeros(3);A=np.zeros((3,3))
    for B in blocks:
      if B.shape[0]>B.shape[1]:B=B.swapaxes(0,1)
      p=B[:,:,0] @ B[:,:,0].conj().T;q=B[:,:,1] @ B[:,:,1].conj().T;s=B[:,:,0] @ B[:,:,1].conj().T
      rho0=(p+q)/2;rho=[(s+s.conj().T)/2,(-1j*s+1j*s.conj().T)/2,(p-q)/2]
      c+=np.vdot(rho0,rho0).real
      for i in range(3):
        b[i]+=np.vdot(rho0,rho[i]).real
        for j in range(3):A[i,j]+=np.vdot(rho[i],rho[j]).real
    return c,b,A

def coefficients(r):
    # The density projector convention is c c^dagger=(I+r.sigma)/2.
    _,v=np.linalg.eigh(np.array([[r[2],r[0]-1j*r[1]],[r[0]+1j*r[1],-r[2]]]))
    return v[:,-1]

def extrema(c,b,A):
    rng=np.random.default_rng(2107);starts=np.concatenate([np.eye(3),-np.eye(3),rng.normal(size=(32,3))]);starts/=np.linalg.norm(starts,axis=1)[:,None];out={}
    cons={'type':'eq','fun':lambda r:np.dot(r,r)-1,'jac':lambda r:2*r}
    for label,sign in [('min_purity',1),('max_purity',-1)]:
      runs=[]
      for r in starts:
        opt=minimize(lambda x:(sign*(c+2*b @ x+x @ A @ x),sign*2*(b+A @ x)),r,jac=True,constraints=cons,method='SLSQP',options={'ftol':1e-14,'maxiter':400});v=opt.x/np.linalg.norm(opt.x);runs.append((sign*(c+2*b @ v+v @ A @ v),v,opt))
      _,v,opt=min(runs,key=lambda t:t[0]);p=c+2*b @ v+v @ A @ v;mu=v @ (A @ v+b);res=np.linalg.norm(A @ v+b-mu*v);eig=np.linalg.eigvalsh(A-mu*np.eye(3));bound_defect=4*res+4*max(0,-eig[0] if sign==1 else eig[-1]);out[label]={'bloch_vector':v,'coordinates':coefficients(v),'purity':p,'S2':-np.log(p),'stationarity_norm':res,'sufficient_extremum_curvature_eigenvalues':eig,'quadratic_global_bound_defect':bound_defect,'optimizer_success':bool(opt.success),'message':str(opt.message),'starts':len(starts)}
    out['S2_contrast']=out['min_purity']['S2']-out['max_purity']['S2'];out['polynomial']={'constant':c,'linear_half':b,'quadratic':A}
    return out
