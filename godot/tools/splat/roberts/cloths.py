import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import cv2,numpy as np
O=RB+'/orig/'; D=RB+'/plates/'
def quad(f,q,w,h): M=cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])); return cv2.warpPerspective(cv2.imread(O+f),M,(w,h),flags=cv2.INTER_CUBIC).astype('f')
def level(im,s,k=1.,hi=1.35):
    lum=im@np.array([.11,.59,.3],'f'); b=cv2.GaussianBlur(cv2.medianBlur(lum.clip(0,255).astype(np.uint8),9).astype('f'),(0,0),s); r=(b.mean()/np.maximum(b,4))**k; o=im*r[...,None]; m=np.median(o.reshape(-1,3),0); return np.minimum(o,m*hi)
def chroma(im,s):                                        # the sun's own yellow goes too
    c=im/np.maximum(im.mean(-1,keepdims=True),1); b=cv2.GaussianBlur(c,(0,0),s); return im*(np.median(c.reshape(-1,3),0)/b)
def put(n,im): cv2.imwrite(D+'cloth_%s.png'%n,im.clip(0,255).astype(np.uint8)); print(n,im.shape[:2],np.median(im.reshape(-1,3),0)[::-1].round())
p=cv2.imread(D+'post.png'); p=p[:,95:390]; put('wood',cv2.rotate(p,cv2.ROTATE_90_CLOCKWISE).astype('f'))
X=lambda x,y,x0,y0,ox: [x0+x*1.27-ox,y0+y*1.27]
a=1360; q=[X(1205,44,500,520,a),X(1555,118,500,520,a),X(1555,160,500,520,a),X(1205,78,500,520,a)]; oak=quad('v009.png',q,900,110); put('oak',level(oak,60))
v=cv2.imread(O+'v016.png').astype('f'); d=v[420:1120,1800:1960]; cr=cv2.rotate(cv2.resize(d,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),cv2.ROTATE_90_CLOCKWISE); put('cream_a',chroma(level(cr,50),40))
v=cv2.imread(O+'v001.png').astype('f'); d=v[800:1010,1110:1215]; put('cream_b',cv2.rotate(cv2.resize(d,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),cv2.ROTATE_90_CLOCKWISE))
v=cv2.imread(O+'v013.png').astype('f'); d=v[300:700,300:520]; put('enamel_a',d); d=v[1000:1130,140:420]; put('enamel_b',d)
v=cv2.imread(O+'v017.png').astype('f'); d=v[720:1100,60:400]; put('cream_c',d); d=v[40:420,60:420]; put('cream_d',d)
a=cv2.imread(D+'cloth_cream_a.png').astype('f'); c=level(a[70:228,310:1030],70); put('cream',c)
b=cv2.imread(D+'cloth_cream_b.png').astype('f'); put('chips',level(b[6:128,54:300],45,.9)); b2=level(b[138:186,60:400],60,.9); 
o=cv2.imread(D+'cloth_oak.png').astype('f'); put('oak',o[14:86,120:830])
e=cv2.imread(D+'cloth_enamel_b.png').astype('f'); e=level(e[10:120,10:225],22,1.,1.12); e=chroma(e,40); e=np.maximum(e,cv2.GaussianBlur(e,(0,0),9)*.945); e=cv2.resize(e,None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC); put('enamel',e)
r=np.random.default_rng(2); n=sum(cv2.GaussianBlur(r.standard_normal((400,700)).astype('f'),(0,0),s)*s*m for s,m in ((1.2,.5),(4,.9),(14,1.1))); n=(n-n.min())/np.ptp(n); d=np.array([22,32,46.],'f')+(n**2)[...,None]*np.array([62,98,140.],'f'); put('bronze',d)
k=cv2.imread(D+'isle.png'); put('butcher',k.astype('f'))
import os
for q in ('cream_a','cream_b','cream_c','cream_d','enamel_a','enamel_b'): os.remove(D+'cloth_%s.png'%q)

t=np.load(RB+'/plaster.npy').astype('f'); put('plaster',t*np.array([92,138,178.],'f'))
# a big piece of the chipped paint: the door's own, with the island's chips strewn over it where it takes the knocks
c=cv2.imread(D+'cloth_cream.png').astype('f'); h,w=c.shape[:2]; r=np.random.default_rng(9); W,H=2200,900; big=np.zeros((H,W,3),'f'); wt=np.zeros((H,W,1),'f')
for y in range(-60,H,90):
    for x in range(-200,W,360):
        q=c[:,::-1] if r.random()<.5 else c; q=q[::-1] if r.random()<.5 else q; x0=x+int(r.integers(-60,60)); m=np.minimum.outer(np.minimum(np.arange(h)+1,np.arange(h)[::-1]+1)/30.,np.ones(w)).clip(0,1); m=m*np.minimum(np.arange(w)+1,np.arange(w)[::-1]+1)[None].clip(0,60)/60; m=(m**2*(.2+r.random())).astype('f')[...,None]
        a,b=max(0,y),max(0,x0); e,f=min(H,y+h),min(W,x0+w)
        if e<=a or f<=b: continue
        big[a:e,b:f]+=(q*m)[a-y:e-y,b-x0:f-x0]; wt[a:e,b:f]+=m[a-y:e-y,b-x0:f-x0]
big/=np.maximum(wt,1e-4); big*=1+.10*(cv2.resize(r.standard_normal((9,22)).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*.5)
k=cv2.imread(D+'cloth_chips.png').astype('f'); k=cv2.resize(k,None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA); med=np.median(k.reshape(-1,3),0); lum=(k/med).mean(-1); mk=(lum<.80).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(mk,connectivity=8); S_=[i for i in range(1,n) if 6<st[i,4]<900]
for _ in range(520):
    i=S_[r.integers(len(S_))]; x,y,w_,h_=st[i,:4]; p=3; y0,y1,x0,x1=max(0,y-p),min(k.shape[0],y+h_+p),max(0,x-p),min(k.shape[1],x+w_+p); s=k[y0:y1,x0:x1]/med; a=cv2.GaussianBlur((l[y0:y1,x0:x1]==i).astype('f'),(0,0),.9)[...,None]; X,Y=int(r.integers(0,W-s.shape[1])),int(H*abs(r.beta(.55,.55))); Y=min(Y,H-s.shape[0]-1); t=big[Y:Y+s.shape[0],X:X+s.shape[1]]; t[:]=t*(1-a)+np.median(big.reshape(-1,3),0)*s*a
put('chips',big)
