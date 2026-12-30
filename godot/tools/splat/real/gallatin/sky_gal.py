"""sky_gal.py: Gallatin Avenue's round morning sky out of Andy's painted skies of it (0 over the tower, with the sun; 9, 13, 3, 12, 4 round the rest), nothing else of the paintings in it"""
import sys,json,numpy as np,cv2
from scipy import ndimage as nd
G=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import lay_paint as L
A=G+'assets/concept/scenes/angles/v6_water_tower/'; V={v['k']:v for v in json.load(open(A+'views.json'))}
W,H=4096,2048; h=1000; r8=lambda im,s: cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//8,im.shape[0]//8),interpolation=cv2.INTER_AREA),(0,0),s/8),(W,im.shape[0]),interpolation=cv2.INTER_CUBIC)
def fill(im,m,s):
    out=None; w=m.astype(np.float32)
    for k in s: a=r8(im*w[...,None],k); b=r8(w,k); q=a/np.maximum(b,1e-4)[...,None]; t=np.clip(b*25,0,1)[...,None]; out=q if out is None else out*(1-t)+q*t
    return out
u=((np.arange(W)+.5)/W-.5)*2*np.pi; t=(np.arange(h)+.5)/H*np.pi; U,T=np.meshgrid(u,t); EL=90-np.degrees(T)
def one(k,azc,mirror,cut):
    im=cv2.imread(A+'painted/v%03d.png'%k).astype(np.float32)/255; hh,ww=im.shape[:2]; v=V[k]; c=L.cam([0,0,0,v['rot'][0],0,v['fov']],ww,hh); R=c[3:12].reshape(3,3); a=(U-np.radians(azc)+np.pi)%(2*np.pi)-np.pi; a=-a if mirror else a
    D=np.stack([np.sin(T)*np.sin(a),np.cos(T),-np.sin(T)*np.cos(a)],-1); q=D@R; z=-q[...,2]; x=q[...,0]/np.maximum(z,1e-3)/c[12]; y=q[...,1]/np.maximum(z,1e-3)/c[13]; ok=(z>.05)&(abs(x)<.985)&(abs(y)<.975)
    g=cv2.GaussianBlur(im,(0,0),1.0); s=(g.max(2)>.50)&(g.mean(2)>.36); s[int(hh*.60):]=False; lb,_=nd.label(s); s=np.isin(lb,[q for q in np.unique(lb[:int(hh*.12)]) if q]); s=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))); s=cv2.erode(s,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    X=((x+1)/2*ww-.5).astype(np.float32); Y=((1-y)/2*hh-.5).astype(np.float32); o=np.clip(cv2.remap(im,X,Y,cv2.INTER_CUBIC),0,1); m=(cv2.remap(s.astype(np.float32),X,Y,cv2.INTER_LINEAR)>.98)&ok&(EL>cut)
    lab,n=nd.label(m); sz=np.bincount(lab.ravel()); sz[0]=0; m=sz[lab]>30000; e=np.where(ok,np.minimum(1-abs(x),1.),0)
    # holes in it (tower, trees): the same sky a little to the side
    need=(ok&(EL>cut))&~m; F=fill(o,m,(260,110,50)); dt=o-F; best=None
    for sh in range(-700,701,50):
        for mir in (0,1):
            c0=int((azc/360+.5)*W); idx=(np.arange(W)+sh)%W if not mir else (2*c0-np.arange(W)+sh)%W; mv=m[:,idx]; t_=need&mv
            if t_.sum()<1000: continue
            best=(best or [])+[(t_.sum(),idx)]
    best=sorted(best or [],key=lambda q:-q[0]); 
    det=np.zeros_like(o); ww_=np.zeros((h,W),np.float32); q_=np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),13)*2-1,0.02,1)*m; det+=dt*q_[...,None]; ww_+=q_
    for n_,idx in best[:26]:
        t_=need&m[:,idx]
        if t_.sum()<50: continue
        q_=cv2.GaussianBlur(t_.astype(np.float32),(0,0),14)*np.clip(cv2.GaussianBlur(m[:,idx].astype(np.float32),(0,0),13)*2-1,0.02,1)*m[:,idx]; det+=dt[:,idx]*q_[...,None]; ww_+=q_; need&=~t_
    o=np.clip(F+det/np.maximum(ww_,.30)[...,None],0,1)
    return o,ok&(EL>cut),e
P=[(0,180,0,4.),(9,92,0,5.),(13,38,0,4.),(3,-12,0,4.),(12,-80,0,5.),(4,-122,0,6.)]
S=[one(*p) for p in P]
ref=fill(S[0][0],S[0][1],(300,)) # tone: neighbours are led to each other's meeting colour
acc=np.zeros((h,W,3),np.float32); ws=np.zeros((h,W),np.float32); lo=0
W_=[np.where(s[1],np.clip(s[2]*1.0-.07,0,1)**2*(1.6 if i==0 else 1),0).astype(np.float32) for i,s in enumerate(S)]; best=np.argmax(np.stack(W_),0); anyw=np.stack(W_).max(0)>0
T_=[None]*len(S); low=np.zeros((h,W,3),np.float32); lw=np.zeros((h,W),np.float32); det=np.zeros((h,W,3),np.float32); dw=np.zeros((h,W),np.float32)
for i,(o,m,e) in enumerate(S):
    F=fill(o,m,(150,60)); w=r8(np.where(m,W_[i],0),90)*(m*.98+.02); w=np.where(m,w,0); low+=F*w[...,None]; lw+=w
    b=nd.gaussian_filter(((best==i)&anyw).astype(np.float32),22)*np.clip(e*8,0,1)*m; det+=(o-F)*b[...,None]; dw+=b
have=(lw>1e-5); low=fill(low/np.maximum(lw,1e-6)[...,None],have,(400,160,60,24)); full=low+det/np.maximum(dw,.40)[...,None]
# higher than any painting: the clouds under it turned over, going quiet
edge=np.array([np.argmax(have[:,x]) for x in range(W)]).astype(float); edge=nd.gaussian_filter1d(nd.maximum_filter1d(edge,61,mode='wrap'),60,mode='wrap')+14
Y,X=np.mgrid[0:h,0:W].astype(np.float32); d=np.maximum(edge[None]-Y,0).astype(np.float32); dd=full-low; Ys=(edge[None]+30+90*np.abs(np.sin(d/110))).astype(np.float32)
pic=cv2.imread(A+'painted/v003.png').astype(np.float32)/255; pic=pic[10:int(pic.shape[0]*.4),int(pic.shape[1]*.36):int(pic.shape[1]*.66)]; pic=pic-cv2.GaussianBlur(pic,(0,0),70); pic=np.concatenate([pic,pic[:,::-1]],1); pic=np.concatenate([pic,pic[::-1]],0)
q=1/np.maximum(np.cos(T),.12); PX=np.sin(T)*np.sin(U)*q; PZ=np.sin(T)*np.cos(U)*q; up=cv2.remap(pic,((PX*620+1300)%(pic.shape[1]-1)).astype(np.float32),((PZ*430+300)%(pic.shape[0]-1)).astype(np.float32),cv2.INTER_LINEAR)
lowup=cv2.remap(low.astype(np.float32),X,np.repeat(edge[None].astype(np.float32),h,0)+30,cv2.INTER_LINEAR); lowup=r8(lowup,120); k=np.clip(d/500,0,1)[...,None]*.8; lowup=lowup*(1-k*.0)+0*np.array([.62,.48,.44],np.float32)*k*.8
cov=nd.minimum_filter((dw>.6).astype(np.float32),25); cov=r8(cov,22); w=np.where(EL>9,1-np.clip(cov*1.15,0,1),0)[...,None]; w=w*w*(3-2*w); full=full*(1-w)+(lowup)*w
out=np.zeros((H,W,3),np.float32); out[:h]=np.clip(full,0,1); out[h:]=r8(out[h-64:h],60)[-1][None]*np.linspace(.6,.2,H-h)[:,None,None]
cv2.imwrite('sky_v2.png',(out*255).round().astype(np.uint8)); cv2.imwrite('look/sky.jpg',(cv2.resize(out[300:1040],(2000,361))*255).astype(np.uint8)); cv2.imwrite('look/skyc.jpg',(out[560:1040,2300:4000]*255).astype(np.uint8))
