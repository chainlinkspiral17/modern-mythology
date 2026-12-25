"""touch.py — what the patches are made with (draft 1, 2026-12-24).

A saved painting is good but for one thing: a second Galactus, a palm in a Texas window, the diner's own sign across the road. It is patched, not
bought again. A patch is a recipe, never a picture: the pictures stay with Andy and on the Drive ("I don't want to put assets in the repo"), and
patch.py makes the patched copy from the painter's own picture, on the machine that has it. One file per place, patches/<place>.py:

  from touch import *
  OF = {0: '<md5 of ask/v000.back.png>', …}      only this very picture is patched
  def v000(p): …                                 p.im is the picture (float BGR), p.keep what no patch may touch, p.T what was touched

Only the picture itself, this file and the title pictures in assets/vn/plates are used, so it comes out the same everywhere."""
import cv2, numpy as np, os
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion, map_coordinates
PLATES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','assets','vn','plates')

def load(n):
    im=cv2.imread(os.path.join(PLATES,n)); assert im is not None,n
    return im.astype(np.float32)
def lum(im): return im@np.array([.114,.587,.299],np.float32)
def poly(im,pts):
    m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return m.astype(bool)
def ell(im,cx,cy,rx,ry,ang=0):
    m=np.zeros(im.shape[:2],np.uint8); cv2.ellipse(m,(int(cx),int(cy)),(int(rx),int(ry)),ang,0,360,1,-1); return m.astype(bool)
def rect(im,x0,y0,x1,y1):
    m=np.zeros(im.shape[:2],bool); m[y0:y1,x0:x1]=True; return m
def line(im,pts,w):
    m=np.zeros(im.shape[:2],np.uint8); cv2.polylines(m,[np.array(pts,np.int32)],False,1,int(w)); return m.astype(bool)
def dil(m,n): return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))).astype(bool) if n>0 else m
def ero(m,n): return cv2.erode(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))).astype(bool) if n>0 else m

def smooth(im,valid,sigma):
    """gaussian average of the valid pixels only"""
    w=valid.astype(np.float32); W=cv2.GaussianBlur(w,(0,0),sigma,borderType=cv2.BORDER_REFLECT)
    N=cv2.GaussianBlur(im*w[...,None],(0,0),sigma,borderType=cv2.BORDER_REFLECT)
    return N/np.maximum(W,1e-6)[...,None], W

def poisson(im,mask,guide=None,block=None,gvalid=None):
    """Solve inside mask so that gradients follow `guide` (an image, already shifted to line up)
    and the rim meets im. block = pixels (window frame, lamp...) the rim must not take colour from."""
    H,Wd=mask.shape; ys,xs=np.nonzero(mask); n=len(ys)
    if n==0: return im.copy()
    idx=-np.ones((H,Wd),np.int64); idx[ys,xs]=np.arange(n)
    if guide is None: guide=np.zeros_like(im)
    if gvalid is None: gvalid=np.ones((H,Wd),bool)
    if block is None: block=np.zeros((H,Wd),bool)
    b=np.zeros((n,3)); diag=np.zeros(n); I=[];J=[];V=[]
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        y2=ys+dy;x2=xs+dx; ok=(y2>=0)&(y2<H)&(x2>=0)&(x2<Wd)
        y2c=np.clip(y2,0,H-1);x2c=np.clip(x2,0,Wd-1)
        inside=ok&(idx[y2c,x2c]>=0); rim=ok&~inside&~block[y2c,x2c]
        use=inside|rim
        g=(guide[ys,xs]-guide[y2c,x2c])*((gvalid[ys,xs]&gvalid[y2c,x2c])[:,None])
        b+=np.where(use[:,None],g,0); diag+=use
        k=np.nonzero(inside)[0]; I.append(k);J.append(idx[y2c[k],x2c[k]]);V.append(-np.ones(len(k)))
        b+=np.where(rim[:,None],im[y2c,x2c],0)
    diag=np.maximum(diag,1e-6)+1e-7
    b+=1e-7*im[ys,xs]
    A=sparse.csc_matrix((np.concatenate(V+[diag]),(np.concatenate(I+[np.arange(n)]),np.concatenate(J+[np.arange(n)]))),shape=(n,n))
    s=splu(A); out=im.copy()
    for c in range(3): out[ys,xs,c]=s.solve(b[:,c])
    return np.clip(out,0,255)

def shifted(a,dx,dy,flip=None):
    """image whose (x,y) is a's (x+dx,y+dy); flip=x-centre mirrors about that column first"""
    H,W=a.shape[:2]
    X,Y=np.meshgrid(np.arange(W),np.arange(H))
    sx=X+dx; sy=Y+dy
    if flip is not None: sx=(2*flip-X)+dx
    ok=(sx>=0)&(sx<W)&(sy>=0)&(sy<H)
    return a[np.clip(sy,0,H-1),np.clip(sx,0,W-1)],ok

def sky(im,mask,dx,dy,block=None,flip=None,bad=None,src=None):
    """fill mask with the texture of the sky dx,dy away"""
    src=im if src is None else src
    g,ok=shifted(src,dx,dy,flip)
    if bad is not None:
        b,_=shifted(bad,dx,dy,flip); ok=ok&~b
    return poisson(im,mask,g,block,ok)

def over(im,col,a,keep=None):
    a=np.clip(a,0,1)
    if keep is not None: a=a*(1-keep.astype(np.float32))
    return im*(1-a[...,None])+col*a[...,None]

def grab(im,pts,skyc=None,dark=None,sig=25,treesig=6,lo=.08,hi=.8,solid=None):
    """Cut a dark tree out of a lighter sky: returns premasked colour + alpha crop.
    pts polygon round the tree (some sky inside); solid = polygon known to be all tree."""
    P=poly(im,pts); L=lum(im)
    ys,xs=np.nonzero(P); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    s=np.array(skyc,np.float32) if skyc is not None else None
    if s is None:
        v=P&(L>np.percentile(L[P],75)); S,_=smooth(im,v,sig)
    else: S=np.ones_like(im)*s
    if dark is None: dark=np.percentile(L[P],15)
    a=(lum(S)-L)/np.maximum(lum(S)-dark,4)
    a=np.clip((a-lo)/(hi-lo),0,1)*P
    if solid is not None: a=np.maximum(a,poly(im,solid))
    f=a>.9; C,_=smooth(im,f,treesig); col=np.where(f[...,None],im,C)
    return col[y0:y1,x0:x1].copy(),a[y0:y1,x0:x1].astype(np.float32).copy()

def place(im,col,a,x,y,w,h,recol=None,gain=None,blur=0,keep=None,flip=False,rot=0,contrast=1.,alpha=1.,fadebot=0,clip=None):
    """put a cut tree with its box at x,y,w,h. recol=(b,g,r): move mean colour there keeping texture*contrast"""
    H,W=im.shape[:2]
    if flip: col=col[:,::-1];a=a[:,::-1]
    pm=np.dstack([col*a[...,None],a])
    interp=cv2.INTER_AREA if w<a.shape[1] else cv2.INTER_CUBIC
    pm=cv2.resize(pm,(int(w),int(h)),interpolation=interp)
    if rot:
        M=cv2.getRotationMatrix2D((w/2,h/2),rot,1); pm=cv2.warpAffine(pm,M,(int(w),int(h)))
    full=np.zeros((H,W,4),np.float32)
    X0,Y0=max(0,x),max(0,y);X1,Y1=min(W,x+int(w)),min(H,y+int(h))
    full[Y0:Y1,X0:X1]=pm[Y0-y:Y1-y,X0-x:X1-x]
    if blur: full=cv2.GaussianBlur(full,(0,0),blur)
    A=np.clip(full[...,3],0,1); C=full[...,:3]/np.maximum(full[...,3:],1e-3)
    m=A>.6
    if recol is not None and m.any():
        mu=C[m].mean(0); C=np.clip((C-mu)*contrast+np.array(recol,np.float32),0,255)
    if fadebot:
        yy=np.arange(H)[:,None]; A=A*np.clip((y+h-yy)/fadebot,0,1)
    A=A*alpha
    if clip is not None: A=A*clip
    return over(im,C,A,keep),A

def oak(w,h,seed=0,lobes=11,leaf=3.2,density=1.0,holes=.5,trunk=True,trunk_h=.28,flat=.8,ss=3):
    """Broad crown made of leaf clumps on limbs. returns shade(0..1),alpha at w x h."""
    r=np.random.default_rng(seed); W,H=int(w*ss),int(h*ss); a=np.zeros((H,W),np.float32); sh=np.full((H,W),.5,np.float32)
    ch=H*(1-trunk_h) if trunk else H
    cx=W/2; base=(cx+r.normal(0,W*.02),H-1); fork=(cx+r.normal(0,W*.02),ch*.92)
    L=[]
    for i in range(lobes):
        t=np.pi*(i+.5)/lobes; rad=r.uniform(.6,.78)
        L.append((cx+np.cos(t)*W*.5*rad+r.normal(0,W*.02),ch*.62-np.sin(t)*ch*.62*rad*r.uniform(.8,1.02),W*r.uniform(.13,.21),ch*r.uniform(.15,.24)))
    for i in range(lobes//2):
        L.append((cx+r.uniform(-.24,.24)*W,ch*r.uniform(.35,.68),W*r.uniform(.16,.24),ch*r.uniform(.18,.26)))
    if trunk:
        tw=max(2,W*.045)
        cv2.line(a,tuple(map(int,base)),tuple(map(int,fork)),1.,int(tw)); cv2.line(sh,tuple(map(int,base)),tuple(map(int,fork)),.35,int(tw))
        for (x,y,rx,ry) in L:
            mid=((fork[0]+x)/2+r.normal(0,W*.02),(fork[1]+y)/2+ch*.05)
            for p,q,t in((fork,mid,tw*.45),(mid,(x,y),tw*.25)):
                cv2.line(a,tuple(map(int,p)),tuple(map(int,q)),1.,max(1,int(t))); cv2.line(sh,tuple(map(int,p)),tuple(map(int,q)),.3,max(1,int(t)))
    order=np.argsort([l[1]*-1 for l in L])
    for j in order:
        x,y,rx,ry=L[j]
        n=int(density*2.2*rx*ry/(leaf*ss)**2*3)
        # sub clumps inside a lobe
        sub=[(x+r.normal(0,rx*.5),y+r.normal(0,ry*.5),r.uniform(.25,.5)) for _ in range(14)]
        for _ in range(n):
            if r.random()<holes: sx,sy,k=sub[r.integers(len(sub))]; px=r.normal(sx,rx*k*.5); py=r.normal(sy,ry*k*.5)
            else:
                th=r.uniform(0,2*np.pi); rr=np.sqrt(r.random())*r.uniform(.8,1.08); px=x+np.cos(th)*rx*rr; py=y+np.sin(th)*ry*rr
            s=leaf*ss*r.uniform(.45,1.1); an=r.uniform(0,180)
            v=np.clip(.5-.33*(py-y)/ry+r.normal(0,.1),0,1)
            c=(int(px),int(py)); ax=(max(1,int(s)),max(1,int(s*r.uniform(.4,.75))))
            cv2.ellipse(a,c,ax,an,0,360,1.,-1); cv2.ellipse(sh,c,ax,an,0,360,float(v),-1)
    a=cv2.GaussianBlur(a,(0,0),ss*.35)
    pm=cv2.resize(np.dstack([sh*a,a]),(int(w),int(h)),interpolation=cv2.INTER_AREA)
    al=np.clip(pm[...,1],0,1); return pm[...,0]/np.maximum(al,1e-3),al

def put_oak(im,x,y,w,h,dark,light=None,blur=.6,keep=None,alpha=1.,grain=0,fadebot=0,flip=False,clip=None,**k):
    """draw a procedural oak; dark/light BGR for shade 0/1"""
    s,a=oak(w,h,**k)
    if flip: s=s[:,::-1];a=a[:,::-1]
    light=dark if light is None else light
    col=np.array(dark,np.float32)*(1-s[...,None])+np.array(light,np.float32)*s[...,None]
    if grain: col=col+np.random.default_rng(5).normal(0,grain,col.shape[:2])[...,None]
    return place(im,col.astype(np.float32),a.astype(np.float32),x,y,w,h,blur=blur,keep=keep,alpha=alpha,fadebot=fadebot,clip=clip)

def fill(im,parts,block=None,bad=None,src=None,flip=None,tgt=None,lam=0.):
    """one Poisson solve over several masks, each with its own donor offset: parts=[(mask,dx,dy[,source image]),...].
    later parts win where masks overlap. bad = donor pixels whose gradients must not be used."""
    H,Wd=im.shape[:2]; M=np.zeros((H,Wd),bool); own=-np.ones((H,Wd),int)
    for i,p in enumerate(parts): M|=p[0]; own[p[0]]=i
    ys,xs=np.nonzero(M); n=len(ys); idx=-np.ones((H,Wd),np.int64); idx[ys,xs]=np.arange(n)
    if block is None: block=np.zeros((H,Wd),bool)
    o=own[ys,xs]; DX=np.array([p[1] for p in parts])[o]; DY=np.array([p[2] for p in parts])[o]
    srcs=[(p[3] if len(p)>3 and p[3] is not None else (im if src is None else src)) for p in parts]
    b=np.zeros((n,3)); diag=np.zeros(n); I=[];J=[];V=[]
    def samp(y,x):
        out=np.zeros((n,3)); ok=np.zeros(n,bool)
        for i,S in enumerate(srcs):
            k=o==i; h,w=S.shape[:2]; yy=y[k]+DY[k]; xx=x[k]+DX[k]
            g=(yy>=0)&(yy<h)&(xx>=0)&(xx<w); yy=np.clip(yy,0,h-1); xx=np.clip(xx,0,w-1)
            out[k]=S[yy,xx]
            if bad is not None and S.shape[:2]==bad.shape: g&=~bad[yy,xx]
            ok[k]=g
        return out,ok
    s0,k0=samp(ys,xs)
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        y2=ys+dy;x2=xs+dx; ok=(y2>=0)&(y2<H)&(x2>=0)&(x2<Wd); yc=np.clip(y2,0,H-1);xc=np.clip(x2,0,Wd-1)
        inside=ok&(idx[yc,xc]>=0); rim=ok&~inside&~block[yc,xc]; use=inside|rim
        s1,k1=samp(y2,x2); g=(s0-s1)*((k0&k1)[:,None])
        b+=np.where(use[:,None],g,0); diag+=use
        k=np.nonzero(inside)[0]; I.append(k);J.append(idx[yc[k],xc[k]]);V.append(-np.ones(len(k)))
        b+=np.where(rim[:,None],im[yc,xc],0)
    diag=np.maximum(diag,1e-6)+1e-7; b+=1e-7*im[ys,xs]
    if tgt is not None: diag+=lam; b+=lam*tgt[ys,xs]
    A=sparse.csc_matrix((np.concatenate(V+[diag]),(np.concatenate(I+[np.arange(n)]),np.concatenate(J+[np.arange(n)]))),shape=(n,n))
    s=splu(A); out=im.copy()
    for c in range(3): out[ys,xs,c]=s.solve(b[:,c])
    return np.clip(out,0,255)

class Pic:
    def __init__(p,im):
        p.o=im.astype(np.float32); p.im=p.o.copy(); p.T=np.zeros(p.o.shape[:2],bool); p.keep=np.zeros(p.o.shape[:2],bool)
    def fill(p,parts,block=None,bad=None,src=None,hp=0,tgt=None,lam=.002):
        """like fill(), leaving p.keep pixels alone (rim takes nothing from them either).
        hp: take only detail finer than hp px from the donor, for big patches (stops colour drifting)"""
        if hp:
            v=np.ones(p.o.shape[:2],bool) if bad is None else ~bad
            S=p.im if src is None else src; src=S-smooth(S,v,hp)[0]; src=.8*lum(src)[...,None]+.2*src
        parts=[(q[0]&~p.keep,)+tuple(q[1:]) for q in parts]
        bl=p.keep if block is None else (p.keep|block)
        p.im=fill(p.im,parts,bl,bad,src,tgt=tgt,lam=lam)
        for q in parts: p.T|=q[0]
    def oak(p,*a,**k):
        k['keep']=p.keep if k.get('keep') is None else (k['keep']|p.keep)
        p.im,A=put_oak(p.im,*a,**k); p.T|=A>0
    def place(p,*a,**k):
        k['keep']=p.keep if k.get('keep') is None else (k['keep']|p.keep)
        p.im,A=place(p.im,*a,**k); p.T|=A>0
    def put(p,layer,a):
        """lay a finished layer (BGR picture as large as the painting) over it by the mask a (0..1)"""
        a=np.clip(a.astype(np.float32),0,1)*(1-p.keep.astype(np.float32)); p.im=over(p.im,layer,a); p.T|=a>0
    def done(p):
        """the picture as it is saved. What lies outside the patches is the painter's own, to the last pixel"""
        o=np.clip(np.rint(p.im),0,255).astype(np.uint8); s=p.o.astype(np.uint8); return np.where(p.T[...,None],o,s)
def title(im,x0,y0,x1,y1,sat=45,val=110,grow=3):
    """title lettering: light, coloured pixels in a box"""
    b=im[y0:y1,x0:x1]; m=np.zeros(im.shape[:2],bool); m[y0:y1,x0:x1]=(b.max(2)>val); return dil(m,grow)

def rowtone(im,x0,x1,valid=None,sig=10):
    """row by row sky colour measured between columns x0..x1, spread over the whole width"""
    v=np.ones(im.shape[:2],bool) if valid is None else valid
    w=v[:,x0:x1].astype(np.float32); n=(im[:,x0:x1]*w[...,None]).sum(1); d=w.sum(1)
    n=cv2.GaussianBlur(n[:,None],(0,0),sigmaX=.1,sigmaY=sig); d=cv2.GaussianBlur(d[:,None],(0,0),sigmaX=.1,sigmaY=sig)
    return np.repeat(n.reshape(-1,1,3)/np.maximum(d.reshape(-1,1,1),1e-3),im.shape[1],1).astype(np.float32)
def sharpen(col,a,amt=1.,sig=1.2,edge=1.6):
    m=cv2.GaussianBlur(col,(0,0),sig); return np.clip(col+amt*(col-m),0,255),np.clip((a-.5)*edge+.5,0,1)
def rimlight(col,a,tint,ramp,seed=4,leaf=1.3,cut=.7):
    """coloured light caught by scattered leaf clumps; ramp 0..1 over the crop"""
    r=np.random.default_rng(seed); n=cv2.GaussianBlur(r.normal(0,1,a.shape).astype(np.float32),(0,0),leaf*1.5,sigmaY=leaf); n/=n.std()
    g=cv2.GaussianBlur(r.normal(0,1,a.shape).astype(np.float32),(0,0),leaf*6); g/=g.std()
    d=np.clip(n+.6*g-cut,0,2.2)*np.clip((a-.6)*3,0,1)
    return col+np.array(tint,np.float32)*(d*ramp)[...,None]
def wire(shape,pts,w=1.2,ss=4):
    """anti-aliased thin line as an alpha map; pts joined by a smooth curve"""
    p=np.array(pts,np.float32); t=np.linspace(0,1,len(p)); q=np.linspace(0,1,60); k=min(3,len(p)-1)
    c=[np.poly1d(np.polyfit(t,p[:,i],min(k,2) if len(p)>2 else 1))(q) for i in(0,1)]
    a=np.zeros((shape[0]*ss,shape[1]*ss),np.float32)
    cv2.polylines(a,[np.round(np.stack(c,1)*ss).astype(np.int32)],False,1.,max(1,int(round(w*ss))),cv2.LINE_AA)
    return cv2.resize(a,(shape[1],shape[0]),interpolation=cv2.INTER_AREA)
def _wire(p,pts,col,w=1.2,alpha=.8,within=None,blur=0):
    a=wire(p.o.shape[:2],pts,w)*alpha
    if blur: a=cv2.GaussianBlur(a,(0,0),blur)
    if within is not None: a=a*within
    p.im=over(p.im,np.ones_like(p.im)*np.array(col,np.float32),a,p.keep); p.T|=(a>0)&~p.keep
Pic.wire=_wire
def tree(p,c,a,x,y,w,h,col=None,contrast=1.,sharp=0,mul=None,**k):
    """scale a cut tree, optionally recolour (col = mean BGR), sharpen, and stand it at x,y"""
    if mul is not None: c=c*np.array(mul,np.float32)
    c=cv2.resize(c,(int(w),int(h)),interpolation=cv2.INTER_AREA if w<a.shape[1] else cv2.INTER_CUBIC); a=cv2.resize(a,(int(w),int(h)),interpolation=cv2.INTER_AREA if w<a.shape[1] else cv2.INTER_CUBIC)
    if sharp: c,a=sharpen(c,a,sharp,1.2,1.+.6*sharp)
    p.place(c,np.clip(a,0,1),x,y,int(w),int(h),recol=col,contrast=contrast,**k)
Pic.tree=tree

def tile(im,x0,y0,x1,y1,sig=6):
    """fine texture of a clean stretch of sky, mirrored and repeated over the whole frame, as a fill source"""
    b=im[y0:y1,x0:x1]; b=b-cv2.GaussianBlur(b,(0,0),sig,borderType=cv2.BORDER_REFLECT)
    b=np.vstack([b,b[::-1]]); b=np.hstack([b,b[:,::-1]]); H,W=im.shape[:2]
    return np.tile(b,(H//b.shape[0]+1,W//b.shape[1]+1,1))[:H,:W].astype(np.float32)


# ---- pictures on a wall -------------------------------------------------------------------------------------------------------------------------
def warp_to(art,quad,shape,ss=2):
    """a flat picture (BGR, any size) laid on the four corners quad = [top left, top right, bottom right, bottom left] of the painting: (layer, mask)"""
    h,w=art.shape[:2]; H,W=shape[:2]; q=np.array(quad,np.float32); long=max(np.hypot(*(q[1]-q[0])),np.hypot(*(q[2]-q[3])))*ss
    if w>long: art=cv2.resize(art.astype(np.float32),(max(2,int(long)),max(2,int(h*long/w))),interpolation=cv2.INTER_AREA); h,w=art.shape[:2]
    M=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],np.float32),q); one=np.ones((h,w),np.float32)
    lay=cv2.warpPerspective(cv2.copyMakeBorder(art.astype(np.float32),2,2,2,2,cv2.BORDER_REPLICATE),M@np.array([[1,0,-2],[0,1,-2],[0,0,1.]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=np.zeros((H*4,W*4),np.uint8); cv2.fillPoly(m,[np.round(q*4).astype(np.int32)],255); return lay,cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255

def grain(shape,amp,seed=3,sig=.7):
    n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,shape[:2]).astype(np.float32),(0,0),sig); return (n/n.std()*amp)[...,None]


# ---- trees, cut from the title pictures -----------------------------------------------------------------------------------------------------------
def leafrim(shape,pts,seed=1,leaf=3.,n=900,soft=.6,spread=6):
    """polygon whose outline is built of leaf clumps"""
    r=np.random.default_rng(seed); ss=3; H,W=shape; a=np.zeros((H*ss,W*ss),np.float32)
    q=(np.array(pts,np.float32)*ss).astype(np.int32); cv2.fillPoly(a,[q],1.)
    pts=np.array(pts,np.float32); seg=np.roll(pts,-1,0)-pts; ln=np.hypot(*seg.T); cum=np.cumsum(ln)/ln.sum()
    twig=[]
    for _ in range(max(3,n//14)):
        i=np.searchsorted(cum,r.random()); t=r.random(); c=pts[i]+seg[i]*t; twig.append(c+r.normal(0,spread*.8,2))
    for _ in range(n):
        c=twig[r.integers(len(twig))]+r.normal(0,spread*.45,2); s=leaf*ss*r.uniform(.4,1.)
        cv2.ellipse(a,(int(c[0]*ss),int(c[1]*ss)),(max(1,int(s)),max(1,int(s*r.uniform(.4,.8)))),r.uniform(0,180),0,360,1.,-1)
    a=cv2.resize(cv2.GaussianBlur(a,(0,0),ss*soft),(W,H),interpolation=cv2.INTER_AREA); return a
def warp(pm,seed,amp,sig=28):
    """push the outline about at random so that two uses of one tree differ"""
    r=np.random.default_rng(seed); h,w=pm.shape[:2]; d=[]
    for _ in range(2):
        n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sig); d.append(n/n.std()*amp)
    Y,X=np.mgrid[0:h,0:w].astype(np.float32); fade=np.clip((h-Y)/60.,0,1)      # the foot stays put
    return cv2.remap(pm,X+d[0]*fade,Y+d[1]*fade,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def oak23(trunk=True,seed=1):
    """the big oak outside the ch23 kitchen window: crown, limbs and trunk (its left side is cut by the window frame)"""
    im=load('chapter_v6_ch23.jpg'); L=lum(cv2.GaussianBlur(im,(0,0),.5)); H,W=L.shape; Y=np.arange(H)[:,None].astype(np.float32)
    P=poly(im,[(694,10),(700,18),(730,12),(812,18),(850,35),(885,62),(895,95),(925,95),(932,130),(955,150),(958,174),(934,186),(925,196),(694,196)])
    v=(L>62)&rect(im,694,0,1090,150)&~ell(im,968,110,45,60); S,_=smooth(im,v,30); SL=lum(S)
    a=np.clip(((SL*.86-L)/(SL*.86-34)-.12)/.8,0,1)*P
    pts=[(690,150),(740,150),(800,150),(860,150),(905,163),(930,180),(938,200),(915,222),(885,226),(862,238),(842,232),(815,243),(795,236),(770,240),(745,230),(722,226),(690,214)]
    c=leafrim((H,W),pts,seed,leaf=3.4,n=2200,spread=9)
    a=np.maximum(a*np.clip((192-Y)/12,0,1),c*np.clip((Y-160)/10,0,1)).astype(np.float32)
    # colour: crown pixels; below y 188 (house lights show there) leaf texture from higher in the same crown
    f=ero(a>.93,1)&(L<56); C,_=smooth(im,f&(Y<185),4); 
    nz=np.random.default_rng(9).normal(0,1,(H,W)).astype(np.float32); nz=cv2.GaussianBlur(nz,(0,0),1.1); nz/=nz.std()
    g=cv2.GaussianBlur(f.astype(np.float32),(0,0),.8)[...,None]; col=im*g+(C*.72+5*nz[...,None])*(1-g)
    low=col[np.clip(368-np.arange(H),0,H-1)]; w=np.clip((Y-178)/14,0,1)[...,None]; col=col*(1-w)+low*w*.9
    if trunk:
        t=np.zeros((H*4,W*4),np.float32); s=lambda p:tuple(int(round(k*4)) for k in p)
        bark=np.array([27,28,30],np.float32)
        r=np.random.default_rng(seed)
        cv2.fillPoly(t,[np.array([s(q) for q in [(763,316),(768,303),(769,285),(767,266),(784,264),(784,285),(786,303),(792,316)]],np.int32)],1.)
        for path in ([(775,272),(763,252),(742,232)],[(774,272),(772,250),(766,225)],[(777,270),(790,250),(806,232)],[(779,274),(800,254),(836,232)]):
            for i in range(2): cv2.line(t,s(path[i]),s(path[i+1]),1.,[26,17][i])
        t=cv2.resize(cv2.GaussianBlur(t,(0,0),2),(W,H),interpolation=cv2.INTER_AREA)
        n=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.0,sigmaY=3); n/=n.std()
        b=bark*(1+.22*n[...,None]); tt=t*(1-np.clip(c,0,1)*.85); den=np.maximum(a+tt*(1-a),1e-3)
        A=np.maximum(a,t); col=np.where((tt>.02)[...,None],col*(1-tt[...,None])+b*tt[...,None],col); a=A
    y0,y1,x0,x1=0,316,694,966
    return col[y0:y1,x0:x1].astype(np.float32),np.clip(a,0,1)[y0:y1,x0:x1].astype(np.float32)
def fulloak(sx=.86,sy=.86,seed=2,trunk=True,low=0,amp=6):
    """a whole free-standing oak: the ch23 oak's clean right side, plus a mirrored, squeezed copy of it for the lost left side"""
    c,a=oak23(trunk=False,seed=seed); h,w=a.shape; ax=62                      # ax = where the two sides meet
    pm=np.dstack([c*a[...,None],a]); R=pm
    F=warp(pm[:,::-1].copy(),seed+50,amp*1.3); F=cv2.resize(F,(int(w*sx),int(h*sy)),interpolation=cv2.INTER_AREA)
    fx=int((w-ax)*sx)                                                         # mirror seam column in F
    off=fx; W=off+w-ax; out=np.zeros((h,W,4),np.float32); y0=int(h*(1-sy)*.62)+low
    lay=np.zeros_like(out); xs=min(F.shape[1],W); hh=min(F.shape[0],h-y0); lay[y0:y0+hh,:xs]=F[:hh,:xs]
    r=np.random.default_rng(seed); n=cv2.GaussianBlur(r.normal(0,1,(h,W)).astype(np.float32),(0,0),5); n/=n.std()
    X=np.arange(W)[None,:]; rt=np.zeros_like(out); rt[:,off-ax:]=R[:,:]if off>=ax else R[:,ax-off:]
    t=np.clip((X-(off-22)+n*7)/16,0,1)[...,None]                                # ragged change-over
    out=np.maximum(rt[...,3:]*t,0)*0+rt*t+lay*(1-rt[...,3:]*t)
    out=warp(np.pad(out,((0,0),(14,14),(0,0))),seed+90,amp*.7); X=np.arange(W+28)[None,:]; off+=14; W+=28
    if trunk:
        C,A=oak23(trunk=True,seed=seed); T=np.dstack([C*A[...,None],A]); m=np.zeros((h,W,4),np.float32); q=T[:,:W-(off-ax)]; m[:,off-ax:off-ax+q.shape[1]]=q
        y=np.clip((np.arange(h)[:,None,None]-222)/8.,0,1); lim=(np.abs(X-(off-ax+82))<34)[...,None]
        out=np.where(lim&(m[...,3:]>.02)&(y>0),m*y+out*(1-m[...,3:]*y),out)
    al=np.clip(out[...,3],0,1)
    n,lab,st,_=cv2.connectedComponentsWithStats((al>.12).astype(np.uint8),connectivity=8)            # no leaves hanging in the air
    al=al*(lab==1+int(np.argmax(st[1:,4]))); 
    col=out[...,:3]/np.maximum(out[...,3:],1e-3); return col.astype(np.float32),al.astype(np.float32)
def grey(c,k=1.): return (lum(c)[...,None]*np.ones(3,np.float32)*k).astype(np.float32)
