"""Compare the spin and translation reductions with direct physical-site actions."""
import math
import numpy as np
from scipy.linalg import null_space
from singlet_coordinates import Layer, MOMENTA, ZERO, add, coefficients


def embed(layer,s,k):
    reps,dr,powr,pos,arg,stab,size=layer.basis(s)
    states=np.flatnonzero(pos>=0)
    _,lookup=layer.selection(s,k)
    ix=lookup[pos[states]]; use=ix>=0
    ph=np.array([np.exp(2j*np.pi*(k[0]*x/3+k[1]*y/4)) for x,y in MOMENTA])
    u=np.zeros((len(states),layer.dim(s,k)),complex)
    u[np.flatnonzero(use),ix[use]]=ph[arg[states[use]]]/np.sqrt(size[pos[states[use]]])
    return states,u


def orbital():
    l=Layer(2); mx=0.
    for s in range(6):
        for k in MOMENTA:
            states,u=embed(l,s,k)
            p=l.basis(s)[2]
            n=(states[:,None]//p)%2
            for q in (ZERO,(1,1),(2,3),(0,2)):
                kp=add(k,q); tar,v=embed(l,s+1,kp)
                phase=np.exp(2j*np.pi*np.array([q[0]*(i%3)/3+q[1]*(i//3)/4 for i in range(12)]))/np.sqrt(12.)
                image=np.zeros((len(tar),u.shape[1]),complex)
                for j in range(12):
                    use=n[:,j]==1
                    image[np.searchsorted(tar,states[use]-p[j])]+=u[use]*phase[j]
                mat=l.plus(s,k,q).toarray()
                mx=max(mx,float(np.linalg.norm(image-v @ mat)))
                _,v0=embed(l,s,kp)
                direct=((.5-n) @ phase)[:,None]*u
                mx=max(mx,float(np.linalg.norm(direct-v0 @ l.z(s,k,q,np.eye(u.shape[1])))))
    if mx>2e-11:raise ValueError(f'incorrect translation transfer {mx}')
    return mx


def cartesian():
    n=4; dim=2**n
    z=np.diag([.5,-.5]); plus=np.array([[0.,1.],[0.,0.]])
    def placed(mat,i):
        out=1
        for j in range(n):
            out=np.kron(out,mat if j==i else np.eye(2))
        return out
    js=sum(placed(plus,i) for i in range(n)); jz=sum(placed(z,i) for i in range(n))
    gen=np.random.default_rng(391)
    couplings=gen.normal(size=(n,n))
    h=sum(couplings[i,j]*(np.kron(placed(z,i),placed(z,j))+
          .5*np.kron(placed(plus,i),placed(plus,j).T)+.5*np.kron(placed(plus,i).T,placed(plus,j)))
          for i in range(n) for j in range(n))
    frames=[]; singlets=[]
    for s in range(3):
        m=np.flatnonzero(jz.diagonal()==s)
        uf=np.eye(dim)[:,m] @ null_space(js[:,m])
        frames.append(uf); ladder={s:uf}
        for t in reversed(range(-s+1,s+1)):
            ladder[t-1]=js.T @ ladder[t]/np.sqrt((s+t)*(s-t+1))
        singlets.append(sum((-1)**(s-m)*np.kron(ladder[m],ladder[-m]) for m in range(-s,s+1))/np.sqrt(2*s+1))
    mx=0.
    for s,u in enumerate(frames):
        physical=singlets[s].T @ h @ singlets[s]
        selfblock=(sum(couplings[i,j]*np.kron(u.T @ placed(z,i) @ u,u.T @ placed(z,j) @ u)
                       for i in range(n) for j in range(n))*(-(s+1)/s) if s else np.zeros_like(physical))
        mx=max(mx,float(np.linalg.norm(physical-selfblock)))
        if s<2:
            v=frames[s+1]
            upward=-.5*math.sqrt((2*s+3)/(2*s+1))*sum(couplings[i,j]*np.kron(v.T @ placed(plus,i) @ u,
                    v.T @ placed(plus,j) @ u) for i in range(n) for j in range(n))
            mx=max(mx,float(np.linalg.norm(singlets[s+1].T @ h @ singlets[s]-upward)))
    if mx>2e-12:raise ValueError(f'incorrect scalar recoupling {mx}')
    return mx


def spin_three_half_transfer():
    l=Layer(4); mx=0.
    for s in (15,16,17):
        for k,q in [((0,0),(1,1)),((2,1),(2,3)),((1,2),(0,1))]:
            states,u=embed(l,s,k)
            tar,v=embed(l,s+1,add(k,q))
            p=l.basis(s)[2]; digits=(states[:,None]//p)%4
            ph=np.exp(2j*np.pi*np.array([q[0]*(i%3)/3+q[1]*(i//3)/4 for i in range(12)]))/np.sqrt(12.)
            image=np.zeros((len(tar),u.shape[1]),complex)
            for j in range(12):
                use=digits[:,j]>0
                n=digits[use,j]
                image[np.searchsorted(tar,states[use]-p[j])]+=(ph[j]*np.sqrt(n*(4-n)))[:,None]*u[use]
            mx=max(mx,float(np.linalg.norm(image-v @ l.plus(s,k,q).toarray())))
    # Character inversion reconstructs each real-space coupling of the model.
    from whole_layer_upper import transfer
    c=coefficients(); direct=np.array(transfer(),float)
    for i in range(12):
        for j in range(12):
            actual=sum(v*np.exp(2j*np.pi*(q[0]*(i%3-j%3)/3+q[1]*(i//3-j//3)/4))
                       for q,v in c.items())/12
            mx=max(mx,abs(actual-direct[i,j]))
    if mx>2e-11:raise ValueError('spin-three-half transfer or real-space exchange mismatch')
    return mx


if __name__=='__main__':
    print('direct Cartesian recoupling error',cartesian(),flush=True)
    print('direct B orbit Fourier-transfer error',orbital(),flush=True)
    print('direct A and physical Fourier-kernel error',spin_three_half_transfer(),flush=True)
