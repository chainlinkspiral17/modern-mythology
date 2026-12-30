"""common.py: what every real place is built with (from build.py, the street): cutting big triangles smaller, the way a surface's paint runs, and joining corners that are one corner"""
import numpy as np,math
srgb_to=lambda c: np.where(np.asarray(c,float)<=.04045,np.asarray(c,float)/12.92,((np.asarray(c,float)+.055)/1.055)**2.4)
srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
def quads(P): P=np.asarray(P,float); a,b,c,d=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]; return np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)])
def facing(t,n): g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); f=(g*np.asarray(n,float)).sum(-1)<0; t[f]=t[f][:,::-1]; return t
def way(PATH):
    PATH=np.asarray(PATH,float)
    def off(p): a,b=PATH[:-1],PATH[1:]; d=b-a; t=np.clip(((p[:,None]-a)*d).sum(-1)/(d*d).sum(-1),0,1); return np.linalg.norm(p[:,None]-(a+d*t[...,None]),axis=-1).min(1)
    return off
def refine(T,I,limit,most=1600000):
    for _ in range(14):
        a,b,c=T[:,0],T[:,1],T[:,2]; big=np.stack([np.linalg.norm(q-p,axis=1)>limit((p+q)/2,I) for p,q in ((a,b),(b,c),(c,a))],1); n=big.sum(1)
        if not n.any() or len(T)>most: break
        out=[T[n==0]]; src=[I[n==0]]; m=n>0; t=T[m]; B=big[m]; L=np.stack([np.linalg.norm(t[:,(k+1)%3]-t[:,k],axis=1)*B[:,k] for k in range(3)],1); k=L.argmax(1); j=np.arange(len(t)); p,q,o=t[j,k],t[j,(k+1)%3],t[j,(k+2)%3]; h=(p+q)/2; out+=[np.stack([p,h,o],1),np.stack([h,q,o],1)]; src+=[I[m],I[m]]; T=np.concatenate(out); I=np.concatenate(src)
    return T,I
def frame(n):                                           # along the wall and up it; along a floor: east and south
    flat=np.abs(n[:,1])>.97; u=np.stack([n[:,2],0*n[:,0],-n[:,0]],1); u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-6); sg=np.where(np.abs(u[:,0])>np.abs(u[:,2]),np.sign(u[:,0]),np.sign(u[:,2])); u*=np.where(sg==0,1,sg)[:,None]; v=np.cross(n,u); v*=np.sign(v[:,1:2]+1e-9); u[flat]=[1,0,0]; v[flat]=[0,0,-1]; return u,v
def weld(P,n,a,k,C,UV,own,bend=38.):
    """corners that lie together and face nearly the same way are one corner. P triangles, n their normals, a their size, k surface, C colour, UV, own: whose they are. -> places, normals, UV, surface, colour, owner, triangles"""
    q=np.round(P.reshape(-1,3)/.002).astype(np.int64); key=np.unique(q@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); fn=np.repeat(n[:,None],3,1).reshape(-1,3); kk=np.repeat(k,3); w=np.repeat(np.minimum(a,1.),3)
    order=np.argsort(key.ravel(),kind='stable'); sm=np.zeros((len(fn),3)); K2=key.ravel()[order]; cuts=np.r_[0,np.where(np.diff(K2))[0]+1,len(K2)]; big=np.diff(cuts).max(); cosmin=math.cos(math.radians(bend)); pos=np.arange(len(K2)); start=np.repeat(cuts[:-1],np.diff(cuts)); size=np.repeat(np.diff(cuts),np.diff(cuts))
    for o in range(min(big,62)): has_=o<size; j=order[start[has_]+o]; i=order[pos[has_]]; ok=((fn[i]*fn[j]).sum(1)>cosmin); np.add.at(sm,i[ok],fn[j[ok]]*w[j[ok]][:,None])
    sm/=np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1e-9); col=np.repeat(C,3,0)
    full=np.column_stack([q,np.round(sm*40).astype(int),kk,np.round(col*255).astype(int)[:,:3],np.round(UV.reshape(-1,2)*200).astype(int)]); _,first,inv=np.unique(full.astype(np.int32),axis=0,return_index=True,return_inverse=True)
    return P.reshape(-1,3)[first],sm[first],UV.reshape(-1,2)[first],kk[first],col[first],np.repeat(own,3)[first],inv.reshape(-1,3)
