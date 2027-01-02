"""parts.py FILE OUT y0 y1 AZ..: a figure's pieces each in its own colour, its inside magenta, from given sides"""
from where import *
import sys; from fit import *
COL={'hero':(128,118,108),'Material_0':(128,118,108),'hand':(128,168,216),'arm':(140,190,230),'sleeve':(115,175,115),'coat':(200,140,90),'cuff':(240,240,240)}
def go(path,out,y0,y1,azs,S=420):
    g=sb.Glb(path); J=g.J; P_=[];C_=[];N_=[]; rng=np.random.default_rng(0)
    for m in J['meshes']:
        for q in m['primitives']:
            P=g.get(q['attributes']['POSITION']).astype(float); F=g.get(q['indices']).reshape(-1,3).astype(int); A,B,C=[P[F[:,i]] for i in range(3)]; n=np.cross(B-A,C-A); ar=np.linalg.norm(n,axis=1)/2; cy=P[F][:,:,1].mean(1); c=rng.poisson(ar*2e6*(1.1/(y1-y0))**2)+1; c=c*((cy>y0-.01)&(cy<y1+.01)); k=np.repeat(np.arange(len(F)),c); t=rng.random((len(k),2)); z=t.sum(1)>1; t[z]=1-t[z]; P_.append(A[k]+(B-A)[k]*t[:,:1]+(C-A)[k]*t[:,1:]); C_.append(np.tile(COL.get(J['materials'][q['material']].get('name'),(90,90,160)),(len(k),1))); N_.append((n/np.maximum(2*ar[:,None],1e-12))[k])
    P,C,N=np.concatenate(P_),np.concatenate(C_).astype(float),np.concatenate(N_); s=(y1-y0)/900; ims=[]
    for az in azs:
        c,sn=np.cos(np.radians(az)),np.sin(np.radians(az)); X=P[:,0]*c-P[:,2]*sn; D=P[:,0]*sn+P[:,2]*c; x=(X/s+S).astype(int); y=((y1-P[:,1])/s).astype(int); k=(x>=0)&(x<2*S)&(y>=0)&(y<900); o=np.argsort(D[k]); nd=(N[:,0]*sn+N[:,2]*c); col=np.where(nd[:,None]>0,C*(.45+.55*np.abs(nd[:,None])),(255,0,255)); im=np.full((900,2*S,3),40,'u1'); im[y[k][o],x[k][o]]=col[k][o]; ims.append(im)
    cv2.imwrite(out,cv2.resize(np.hstack(ims),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
go(sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),[float(a) for a in sys.argv[5:]])
