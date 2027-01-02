"""zoom.py FILE OUT x y z size AZ..: a close look at one place of a body (units of tall/1.9), in its own paint"""
from where import *
import sys; from fit import *; import tidy
def prims(g):
    for m in g.J['meshes']:
        for q in m['primitives']: yield q
f,out=sys.argv[1:3]; x,y,z,s=map(float,sys.argv[3:7]); g=sb.Glb(f); J=g.J; PP=[];CC=[];NN=[]; k=max(g.get(q['attributes']['POSITION'])[:,1].max() for q in prims(g))/1.9; c0=np.array([x,y,z])*k; s*=k
for q in prims(g):
    P=g.get(q['attributes']['POSITION']).astype(float); F=g.get(q['indices']).reshape(-1,3).astype(int); m=(np.abs(P[F].mean(1)-c0)<s*.9).all(1); F=F[m]
    if not len(F): continue
    A,B,C=[P[F[:,i]] for i in range(3)]; n=np.cross(B-A,C-A); ar=np.linalg.norm(n,axis=1)/2; t=J['materials'][q['material']]['pbrMetallicRoughness'].get('baseColorTexture'); I=tidy.picture(g,t['index'])[1]; h,w=I.shape[:2]; U=g.get(q['attributes']['TEXCOORD_0']).astype(float)*[w,h]
    px=s/500; r=np.repeat(np.arange(len(F)),np.minimum((ar/px**2*2.5).astype(int)+2,4000)); d=np.random.default_rng(0).random((len(r),2)); v=d.sum(1)>1; d[v]=1-d[v]; u=U[F[r,0]]+(U[F[r,1]]-U[F[r,0]])*d[:,:1]+(U[F[r,2]]-U[F[r,0]])*d[:,1:]; u=np.mod(u.astype(int),[w,h]); PP.append(A[r]+(B-A)[r]*d[:,:1]+(C-A)[r]*d[:,1:]); CC.append(I[u[:,1],u[:,0]]); NN.append((n/np.maximum(2*ar[:,None],1e-12))[r])
P,C,N=np.concatenate(PP)-c0,np.concatenate(CC).astype(float),np.concatenate(NN); ims=[]
for az in map(float,sys.argv[7:]):
    c,sn=np.cos(np.radians(az)),np.sin(np.radians(az)); X=P[:,0]*c-P[:,2]*sn; D=P[:,0]*sn+P[:,2]*c; i=(X/s*350+350).astype(int); j=(350-P[:,1]/s*350).astype(int); m=(i>=0)&(i<700)&(j>=0)&(j<700); o=np.argsort(D[m]); nd=N[:,0]*sn+N[:,2]*c; col=np.where(nd[:,None]>-.02,np.clip(C*1.6+12,0,255)*(.55+.45*np.abs(nd[:,None])),(255,0,255)); im=np.full((700,700,3),60,'u1'); im[j[m][o],i[m][o]]=col[m][o]; ims.append(cv2.medianBlur(im,3))
cv2.imwrite(out,np.hstack(ims))
