"""what the sculpted hands left behind on the clothes: their skin on the coat, a strip of the old shirt at the sleeve's end.
Each such spot is painted over with the cloth further up the same sleeve (or the same coat), so a stripe goes on as a stripe."""
import numpy as np, cv2
from scipy.spatial import cKDTree
def picture(g,i):
    J=g.J; im=J['textures'][i]['source']; v=J['bufferViews'][J['images'][im]['bufferView']]; o=v.get('byteOffset',0); return im,cv2.imdecode(np.frombuffer(bytes(g.B[o:o+v['byteLength']]),'u1'),1)
def put_back(g,im,I,q=95):
    J=g.J; d=cv2.imencode('.jpg',I,[cv2.IMWRITE_JPEG_QUALITY,q])[1].tobytes(); g.B.extend(b'\0'*(-len(g.B)%4)); J['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(d))); g.B.extend(d); J['images'][im].update(bufferView=len(J['bufferViews'])-1,mimeType='image/jpeg')
def over(b,bad,src,step,say=print,grow=5):
    """bad: triangles to paint over; src: triangles to take from; step(P)->(n,3): where the cloth for a spot is looked for"""
    g=b.g; mat=g.J['materials'][b.q['material']]; im,I=picture(g,mat['pbrMetallicRoughness']['baseColorTexture']['index']); h,w=I.shape[:2]; uv=np.mod(b.U,1.0)*[w,h]
    def spots(F,n):
        A,B,C=b.P[F[:,0]],b.P[F[:,1]],b.P[F[:,2]]; a,c,e=uv[F[:,0]],uv[F[:,1]],uv[F[:,2]]; ok=(np.abs(a-c)<w/4).all(1)&(np.abs(a-e)<w/4).all(1); A,B,C,a,c,e=[x[ok] for x in(A,B,C,a,c,e)]; r=np.random.default_rng(1).random((n,len(A),2)); m=r.sum(2)>1; r[m]=1-r[m]; s,t=r[...,:1],r[...,1:]; return (A+(B-A)*s+(C-A)*t).reshape(-1,3),(a+(c-a)*s+(e-a)*t).reshape(-1,2)
    Ps,Us=spots(b.F[src],6); tree=cKDTree(Ps); mask=np.zeros((h,w),'u1'); pos=np.zeros((h,w,3),'f'); got=np.zeros((h,w),bool)
    for f in b.F[bad]:
        q=uv[f]; lo=np.floor(q.min(0)).astype(int)-1; hi=np.ceil(q.max(0)).astype(int)+1
        if (hi-lo).max()>w//4: continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); p=np.stack([X+.5,Y+.5],-1).reshape(-1,2); M=np.array([q[1]-q[0],q[2]-q[0]]).T; det=np.linalg.det(M)
        if abs(det)<1e-9: continue
        st=np.linalg.solve(M,(p-q[0]).T).T; k=(st[:,0]>-.15)&(st[:,1]>-.15)&(st.sum(1)<1.15); p=p[k].astype(int); st=st[k]; y,x=p[:,1]%h,p[:,0]%w; pos[y,x]=b.P[f[0]]+st[:,:1]*(b.P[f[1]]-b.P[f[0]])+st[:,1:]*(b.P[f[2]]-b.P[f[0]]); got[y,x]=True
    y,x=np.where(got); Q=pos[y,x].astype(float); d,i=tree.query(step(Q)); u=Us[i]; take=I[np.clip(u[:,1].astype(int),0,h-1),np.clip(u[:,0].astype(int),0,w-1)]; I[y,x]=take; out=cv2.dilate(got.astype('u1'),np.ones((grow,grow)))>0; edge=out&~got      # and the rim round each patch, which a small picture of it would show
    if edge.any():
        t2=cKDTree(np.c_[x,y]); ye,xe=np.where(edge); own=np.zeros((h,w),bool); 
        for f in b.F[src]: pass
        _,j=t2.query(np.c_[xe,ye]); I[ye,xe]=take[j]
    put_back(g,im,I); say('painted over',len(y),'spots, cloth found %.3f m off at most'%d.max())
    nt=mat.get('normalTexture')
    if nt: ni,N=picture(g,nt['index']); s=h/N.shape[0]; yy,xx=(y/s).astype(int),(x/s).astype(int); N[yy,xx]=(255,128,128); put_back(g,ni,N)

def specks(b,keep,base,say=print,far=50):
    """single bright dots on a dark coat, where its picture had something else beside it: filled with what lies round them. keep: triangles to look at"""
    g=b.g; mat=g.J['materials'][b.q['material']]; im,I=picture(g,mat['pbrMetallicRoughness']['baseColorTexture']['index']); h,w=I.shape[:2]; uv=np.mod(b.U,1.0)*[w,h]; F=b.F[keep]; a,c,e=uv[F[:,0]],uv[F[:,1]],uv[F[:,2]]; ok=(np.abs(a-c)<w/8).all(1)&(np.abs(a-e)<w/8).all(1); on=np.zeros((h,w),'u1')
    for t in np.stack([a,c,e],1)[ok]: cv2.fillConvexPoly(on,np.round(t).astype(np.int32),1)
    on=cv2.dilate(on,np.ones((3,3),'u1')); 
    if base.ndim==0 or base.dtype==object:      # no colour given: what is lighter or redder than this cloth mostly is
        Lb=cv2.cvtColor(I.astype('f')/255,cv2.COLOR_BGR2LAB); mid=np.median(Lb[on>0],0); bad=(((Lb[...,1]>mid[1]+4.5)|((Lb[...,2]>mid[2]+9)&(Lb[...,0]>mid[0]+6))|(Lb[...,0]>mid[0]+24))&(on>0)).astype('u1'); bad=cv2.dilate(bad,np.ones((5,5),'u1'))
    elif np.ndim(base)==1 and far<0:             # what is far less coloured than this cloth (Lab): paper, skin, whatever lay on it
        Lb=cv2.cvtColor(I.astype('f')/255,cv2.COLOR_BGR2LAB); bad=((np.hypot(Lb[...,1]-base[1],Lb[...,2]-base[2])>-far)&(on>0)).astype('u1'); bad=cv2.dilate(bad,np.ones((9,9),'u1'))
    else: bad=((np.abs(I.astype(int)-np.asarray(base).astype(int)).max(2)>far)&(on>0)).astype('u1'); bad=cv2.dilate(bad,np.ones((5,5),'u1'))*1
    I=cv2.inpaint(I,bad,4,cv2.INPAINT_TELEA); put_back(g,im,I); say('bright dots filled on the coat:',int(bad.sum()),'of',int(on.sum()))
def recloth(b,keep,base,say=print,near=7.,light=9.):
    """where a coat's picture has gone to another thing's colour (skin on a shoulder): that cloth's own colour again, the folds and the weave kept"""
    g=b.g; mat=g.J['materials'][b.q['material']]; im,I=picture(g,mat['pbrMetallicRoughness']['baseColorTexture']['index']); h,w=I.shape[:2]; uv=np.mod(b.U,1.0)*[w,h]; F=b.F[keep]; t=uv[F]; ok=(np.ptp(t,axis=1)<w/8).all(1); on=np.zeros((h,w),'u1')
    for q in t[ok]: cv2.fillConvexPoly(on,np.round(q).astype(np.int32),1)
    on=cv2.dilate(on,np.ones((3,3),'u1')); Lb=cv2.cvtColor(I.astype('f')/255,cv2.COLOR_BGR2LAB); m=on.astype('f'); B=lambda v,s:cv2.GaussianBlur(v*m,(0,0),s)/np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-4); lo=[B(Lb[...,i],6) for i in range(3)]
    off=np.maximum(np.hypot(lo[1]-base[1],lo[2]-base[2])/near,np.maximum(0,lo[0]-base[0])/light); k=np.clip((off-.6)/.6,0,1)*m*np.clip((lo[0]-base[0]*.6)/5,0,1); k=cv2.GaussianBlur(k,(0,0),3)*m; new=np.stack([base[0]+(Lb[...,0]-lo[0])*.8,np.full((h,w),base[1],'f'),np.full((h,w),base[2],'f')],-1).astype('f'); Lb=Lb*(1-k[...,None])+new*k[...,None]; O=np.clip(cv2.cvtColor(Lb.astype('f'),cv2.COLOR_LAB2BGR)*255,0,255).astype('u1'); I=np.where(m[...,None]>0,O,I); put_back(g,im,I); say('cloth given its colour back:',int((k>.5).sum()),'of',int(on.sum()))
