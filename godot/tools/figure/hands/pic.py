"""python pic.py FILE OUT [y0 y1]: a figure as it stands, from the front, both sides and behind, drawn straight from its points and paint"""
from where import *
import sys,tidy; from fit import *
import json
def draw(path,out,y0=0,y1=None,S=420):
    g=sb.Glb(path); J=g.J; P_=[];C_=[];N_=[]; rng=np.random.default_rng(0)
    for m in J["meshes"]:
        for q in m['primitives']:
            a=q['attributes']; P=g.get(a['POSITION']).astype(float); N=g.get(a['NORMAL']).astype(float); U=g.get(a['TEXCOORD_0']); F=g.get(q['indices']).reshape(-1,3).astype(int); bt=J["materials"][q["material"]].get("pbrMetallicRoughness",{}).get("baseColorTexture"); I=tidy.picture(g,bt["index"])[1] if bt else np.full((4,4,3),200,"u1"); h,w=I.shape[:2]; A,B,C=[P[F[:,i]] for i in range(3)]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; cy=P[F][:,:,1].mean(1); top=y1 or P[:,1].max()+.02; n=(rng.poisson(ar*1.3e6*(1.1/(top-y0))**2)+1)*((cy>y0-.01)&(cy<top+.01)); k=np.repeat(np.arange(len(F)),n); t=rng.random((len(k),2)); z=t.sum(1)>1; t[z]=1-t[z]; s,t=t[:,:1],t[:,1:]
            P_.append(A[k]+(B-A)[k]*s+(C-A)[k]*t); u=U[F[:,0]][k]+(U[F[:,1]]-U[F[:,0]])[k]*s+(U[F[:,2]]-U[F[:,0]])[k]*t; u=np.mod(u,1)*[w,h]; C_.append(I[u[:,1].astype(int)%h,u[:,0].astype(int)%w]); N_.append(N[F[:,0]][k])
    P,C,N=np.concatenate(P_),np.concatenate(C_),np.concatenate(N_); y1=y1 or P[:,1].max()+.02; s=(y1-y0)/900; ims=[]
    for az in(0,90,180,270):
        c,sn=np.cos(np.radians(az)),np.sin(np.radians(az)); X=P[:,0]*c-P[:,2]*sn; D=P[:,0]*sn+P[:,2]*c; x=(X/s+S).astype(int); y=((y1-P[:,1])/s).astype(int); k=(x>=0)&(x<2*S)&(y>=0)&(y<900); o=np.argsort(D[k]); im=np.full((900,2*S,3),90,'u1'); nd=(N[:,0]*sn+N[:,2]*c)[k]; sh=np.clip(.55+.45*np.abs(nd),0,1)[:,None]; im[y[k][o],x[k][o]]=(C[k]*sh)[o]; ims.append(im)
    cv2.imwrite(out,cv2.resize(np.hstack(ims),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
if __name__=='__main__': draw(sys.argv[1],sys.argv[2],*[float(x) for x in sys.argv[3:5]])
