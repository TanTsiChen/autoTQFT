"""Full corrected A-layer spin-vector transfer blocks and residual-controlled inverses."""
import numpy as np
from full_layer_trial import integer_action,numeric


class TransferBlock:
    def __init__(self,q,basis,terms,frame,energies,weights,threshold):
        k=tuple(map(int,q));p,den,w=integer_action(4,terms,basis,k)
        h=numeric(p,den,w);del p
        reps,digits,powers,pos,arg,stabilizer,size=basis
        phase=np.array([(4*k[0]*i+3*k[1]*j)%12 for i in range(3) for j in range(4)])
        keep=~np.any(stabilizer&(phase[:,None]!=0),axis=0)
        if keep.sum()!=len(w):raise ValueError('invalid vector-transfer orbit')
        site=np.exp(2j*np.pi*np.array([k[0]*(j%3)/3+k[1]*(j//3)/4 for j in range(12)]))
        diag=((1.5-digits) @ site)/np.sqrt(12)
        source=frame[keep]*diag[keep,None]
        self.initial=source.conj().T @ source
        ublocks=[np.linalg.qr(source)[0]];hblocks=[]
        for _ in range(10):
            b=ublocks[-1];hb=h @ b;hblocks.append(hb)
            for prior in ublocks[:-1]:hb=hb-prior @ (prior.conj().T @ hb)
            hb=hb-b @ (b.conj().T @ hb)
            for prior in ublocks:hb=hb-prior @ (prior.conj().T @ hb)
            v,s,_=np.linalg.svd(hb,full_matrices=False)
            if min(s)<1e-10:break
            ublocks.append(v)
        U=np.column_stack(ublocks[:len(hblocks)]);HU=np.column_stack(hblocks)
        data=np.column_stack((source,U,HU))
        self.gram=data.conj().T @ data
        g=8*len(w)*2**-53/(1-8*len(w)*2**-53)
        self.err=g*np.linalg.norm(data,'fro')**2+1e-8
        self.m=U.shape[1];self.n=source.shape[1]
        self.bvals=energies;self.bweights=weights;self.floor=threshold
        self.orth=np.linalg.norm(U.conj().T @ U-np.eye(self.m),'fro')+g*self.m
        if self.orth>1e-5:raise ValueError('nonorthogonal vector transfer space')

    def evaluate(self,z,offset):
        return sum(w*g for w,g in zip(self.bweights,self.unweighted(z,offset)))

    def unweighted(self,z,offset):
        p=self.n;m=self.m;G=self.gram;source=slice(0,p);basis=slice(p,p+m);hh=slice(p+m,p+2*m)
        out=[]
        for eb,wt in zip(self.bvals,self.bweights):
            c=eb+offset-z-1e-6;gap=self.floor+c
            if gap<=0:raise ValueError('nonpositive vector inverse')
            a=G[basis,hh]+c*G[basis,basis];a=(a+a.conj().T)/2
            y=np.linalg.solve(a,G[basis,source]);ny=np.linalg.norm(y,'fro')
            v=np.vstack((np.eye(p),-c*y,-y));res=v.conj().T @ G @ v
            res=(res+res.conj().T)/2
            mod=G[source,basis] @ y
            f=mod+mod.conj().T-y.conj().T @ a @ y
            # The input can have small spin leakage. Use the A-layer
            # minimum over every spin in this momentum for the residual.
            re=self.err*np.linalg.norm(v,'fro')**2+1e-8*(1+ny)**2
            err=self.err*(2*ny+(1+abs(c))*ny**2)+re/gap+2e-7*(1+ny)**2
            out.append((f+f.conj().T)/2+res/gap+err*np.eye(p))
        return out
