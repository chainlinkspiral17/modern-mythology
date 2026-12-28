"""sky.py: one round sky from the sky parts of Andy's paintings alone (no houses, no trees, no tower on it)"""
import sys,json,numpy as np,cv2
from scipy import ndimage as nd
G=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import lay_paint as L
A=G+'assets/concept/scenes/angles/v6_meadowlark_circle/'; V={v['k']:v for v in json.load(open(A+'views.json'))}
W,H=4096,2048                                             # az 0 = north in the middle, as laid_sky has it
def dirs():
    u=(np.arange(W)+.5)/W; v=(np.arange(H//2+60)+.5)/H; a=(u-.5)*2*np.pi; t=v*np.pi; U,T=np.meshgrid(a,t); return np.stack([np.sin(T)*np.sin(U),np.cos(T),-np.sin(T)*np.cos(U)],-1).astype(np.float32)
D=dirs(); h=D.shape[0]
def warp(k):
    im=cv2.imread(A+'painted/v%03d.png'%k).astype(np.float32)/255; hh,ww=im.shape[:2]; v=V[k]; c=L.cam([*v['pos'],*v['rot'],v['fov']],ww,hh); R=c[3:12].reshape(3,3); q=D@R; z=-q[...,2]; x=q[...,0]/np.maximum(z,1e-3)/c[12]; y=q[...,1]/np.maximum(z,1e-3)/c[13]
    ok=(z>.05)&(abs(x)<.985)&(abs(y)<.98)
    # the sky of the picture: joined to its top edge, bright enough, smooth where leaves are not
    g=cv2.GaussianBlur(im,(0,0),1.0); val=g.max(2); r,b,gr=g[...,2],g[...,0],g[...,1]; s=(val>.235)&((r+b)/2-gr>.045)
    s=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))); s[int(hh*.56):]=0; lab,n=nd.label(s); top=np.unique(lab[4:14]); sz=np.bincount(lab.ravel()); keep=[i for i in range(1,n+1) if sz[i]>40000 or (i in top and sz[i]>20000)]; s=np.isin(lab,keep).astype(np.uint8)
    s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((7,7))); s=cv2.erode(s,np.ones((13,13)))
    X=((x+1)/2*ww-.5).astype(np.float32); Y=((1-y)/2*hh-.5).astype(np.float32); o=cv2.remap(im,X,Y,cv2.INTER_CUBIC); m=(cv2.remap(s.astype(np.float32),X,Y,cv2.INTER_LINEAR)>.98)&ok; e=np.minimum(1-abs(x),1-abs(y)); return o,m,np.where(ok,e,0)
if __name__=='__main__':
    ks=[18,20,14,8,3,4,15,17,5,6,16,12]; S={k:warp(k) for k in ks}
    sh=[]
    for k in ks: o,m,e=S[k]; t=o*m[...,None]+(~m)[...,None]*.0; sh.append(cv2.resize(t[:1000],(1000,244)))
    cv2.imwrite('look/skies.jpg',np.vstack([np.hstack(sh[i:i+2]) for i in range(0,12,2)])*255); np.savez('look/skies.npz',**{'o%d'%k:(S[k][0]*255).clip(0,255).astype(np.uint8) for k in ks},**{'m%d'%k:S[k][1] for k in ks},**{'e%d'%k:S[k][2].astype(np.float16) for k in ks})
