"""the torn rim of the old cloth is laid down on the new piece under it, so that it does not stand off in teeth"""
import numpy as np
from scipy.spatial import cKDTree
from flank import weld, open_edges
def go(k,V,F,pieces,own,say=print,wide=.040,far=.040,up=.0012,box=None):
    """k: metres of this body per unit; own: weights of the arm (one a point); pieces: flank's. wide: how far from the rim the cloth gives way, far: how deep a piece may lie"""
    P,N=V[:,:3].copy(),V[:,3:6].copy(); ky=weld(P); rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(P)); E=rep[open_edges(ky[F])]; used=np.zeros(len(P),bool); used[F.ravel()]=True
    L=np.linspace(0,1,4)[:,None,None]; rim=(P[E[:,0]]*(1-L)+P[E[:,1]]*L).reshape(-1,3); M=np.zeros(len(P)); MN=np.zeros_like(P); T=P.copy(); TN=N.copy(); n=0
    for x in pieces:
        A,B,C=[x['P'][x['F'][:,i]] for i in range(3)]; S=np.vstack([x['P'],(A+B+C)/3,(A+B)/2,(B+C)/2,(C+A)/2]); nn=np.vstack([x['N']]+[x['N'][x['F']].mean(1)]*4); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); t=cKDTree(S)
        dr,_=t.query(rim); r_=rim[dr<far*k]
        if len(r_)<3: continue
        d=cKDTree(r_).query(P)[0]; dp,j=t.query(P); w=np.clip(1-d/(wide*k),0,1); w=w*w*(3-2*w)*np.clip(2-dp/(far*k)*1.0,0,1)*(own<.35)*used
        if box is not None: w*=((P>np.array(box[0])*k)&(P<np.array(box[1])*k)).all(1)
        off=((P-S[j])*nn[j]).sum(1); w*=off>-.02*k; m=w>M; M[m]=w[m]; MN[m]=nn[j][m]; T[m]=(P-nn[j]*(off-up*k)[:,None])[m]; TN[m]=nn[j][m]; n+=int((w>.5).sum())
    Q=P+(T-P)*M[:,None]; V=V.copy(); V[:,:3]=Q; nm=N*(1-M[:,None])+TN*M[:,None]; V[:,3:6]=nm/np.maximum(np.linalg.norm(nm,axis=1,keepdims=True),1e-9)
    c=V[F][:,:,:3]; fn=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); bad=(M[F].min(1)>.25)&((fn*MN[F].mean(1)).sum(1)<.1*np.linalg.norm(fn,axis=1)); F=F[~bad]; say('folded back and taken off:',int(bad.sum()))
    mv=np.linalg.norm(Q-P,axis=1)/k; say('torn rim laid down: %d points, %.0f mm at most'%(n,1e3*mv.max())); return V,F
