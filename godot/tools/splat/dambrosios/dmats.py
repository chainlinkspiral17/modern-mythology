"""what D'Ambrosio's is made of, out of the author's paintings of it: the carpet, the night over the river"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import sys; sys.path[:0]=[DIN,BUNG]
import numpy as np,cv2,mats; from g2 import proj,SRC,W,H
from mats import even,quilt,tame
def plane(k,ax,at,u0,u1,v0,v1,S):
    w,h=int(round(abs(u1-u0)*S)),int(round(abs(v1-v0)*S)); U,V=np.meshgrid(u0+(np.arange(w)+.5)/w*(u1-u0),v0+(np.arange(h)+.5)/h*(v1-v0))
    if ax!=1: V=V[::-1]
    P=np.zeros((h,w,3)); P[...,ax]=at
    if ax==0: P[...,2],P[...,1]=U,V
    elif ax==1: P[...,0],P[...,2]=U,V
    else: P[...,0],P[...,1]=U,V
    x,y,z=proj(k,P); return cv2.remap(SRC[k],x.astype('f'),y.astype('f'),cv2.INTER_LANCZOS4),(z>.05)&(x>2)&(x<W-3)&(y>2)&(y<H-3)
if __name__=='__main__':
    S=420; q=[]; s=W/1400
    for k,u0,u1,v0,v1,pols in (('high',-13.6,-9.8,1.6,5.0,[[(345,560),(480,590),(484,735),(430,745),(392,740),(335,600)],[(765,645),(940,665),(1010,712),(1170,690),(1230,770),(770,775)],[(300,585),(330,640),(352,700),(290,735),(262,620)]]),('door',-12.6,-11.2,-1.4,.6,[[(440,575),(598,552),(640,640),(520,672),(335,672),(330,600)]])):
        pm=np.zeros((H,W),np.uint8); [cv2.fillPoly(pm,[(np.array(p)*s).astype(np.int32)],255) for p in pols]
        a,m=plane(k,1,0.,u0,u1,v0,v1,S); w,h=a.shape[1],a.shape[0]; X,Z=np.meshgrid(u0+(np.arange(w)+.5)/w*(u1-u0),v0+(np.arange(h)+.5)/h*(v1-v0)); x,y,z=proj(k,np.stack([X,X*0,Z],2)); pm=cv2.remap(pm,x.astype('f'),y.astype('f'),0)>0; m&=pm; ys,xs=np.nonzero(m); r=slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1); a,m=a[r],m[r]; print(k,a.shape,m.mean())
        q.append((tame(even(a,40,.95,m,wb=.6),.85,(.45,.55,1.9),.6,2.),cv2.erode(m.astype(np.uint8),np.ones((7,7)))>0))
    mats.save('carpet',quilt(q[1:],1500,1500,120,36,300,3),S,k=100)
    # the river: his window, its bars and the rail taken out of it
    im=SRC['t14'].copy(); mk=np.zeros((H,W),np.uint8)
    for a,b in ((205,240),(518,545),(795,1400)): cv2.fillPoly(mk,[(np.array([[a,0],[b,0],[b-(4 if a>300 else -4),500],[a-(4 if a>300 else -4),500]])*s).astype(np.int32)],255)
    cv2.fillPoly(mk,[(np.array([[0,205],[840,250],[840,272],[0,238]])*s).astype(np.int32)],255); cv2.fillPoly(mk,[(np.array([[0,0],[840,0],[840,95],[540,46],[230,0]])*s).astype(np.int32)],255); cv2.fillPoly(mk,[(np.array([[205,110],[330,110],[330,215],[205,215]])*s).astype(np.int32)],255)
    o=im[:int(402*s),:int(800*s)]; mk=mk[:o.shape[0],:o.shape[1]]; o=np.clip(o,0,255).astype(np.uint8); hz=int(300*s); o[:hz]=cv2.inpaint(o,cv2.dilate(mk,np.ones((9,9))),7,cv2.INPAINT_TELEA)[:hz]; o=o.astype('f'); sky=o[:hz]; big=cv2.GaussianBlur(sky,(0,0),30); w_=np.clip((mk[:hz]>0).astype('f'),0,1); w_=cv2.GaussianBlur(cv2.dilate(w_,np.ones((25,25))),(0,0),10)[...,None]; o[:hz]=sky*(1-w_)+big*w_
    for a,b in ((203,242),(516,548)):                 # a bar before the far shore: the shore beside it goes on
        a,b=int(a*s),int(b*s); n=b-a; t=np.linspace(0,1,n)[None,:,None]; o[hz:,a:b]=o[hz:,a-n:a][:,::-1]*(1-t)+o[hz:,b:b+n][:,::-1]*t
    h=int(376*s); water=o[h:]; need=int(h*.9)-len(water); rf=o[h-int(60*s):h-4][::-1]; rf=cv2.resize(rf,(o.shape[1],need),interpolation=cv2.INTER_CUBIC); rf=cv2.GaussianBlur(rf,(0,0),sigmaX=2.5,sigmaY=34); r=np.random.default_rng(2); n=cv2.GaussianBlur(r.normal(0,1,rf.shape[:2]).astype('f'),(0,0),sigmaX=16,sigmaY=1.6); n/=n.std(); y=np.linspace(1,.45,need)[:,None,None]; rf=np.maximum(rf*y*(1+.55*n[...,None])*1.25,0)+np.array([9,7,6])*y
    k=20; water[-k:]=water[-k:]*np.linspace(1,0,k)[:,None,None]+rf[:k]*np.linspace(0,1,k)[:,None,None]; p=np.concatenate([o[:h],water,rf[k:]],0); p=np.concatenate([p,p[:,::-1]],1); cv2.imwrite(mats.OUT+'river.png',np.clip(p,0,255)); print('river',p.shape,h/p.shape[0]); a_=cv2.resize(np.clip((p/255)**.6*300,0,255).astype(np.uint8),(1400,600))
    c=cv2.imread(mats.OUT+'carpet.png'); cv2.imwrite('/tmp/a.jpg',np.vstack([a_,c[:800,:1400]]))
    import json; M=json.load(open(mats.OUT+'meta.json')); M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
