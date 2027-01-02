"""a new collar for a shirt whose own came out of the sculpting in shreds: a band that stands round the neck and folds over, open in front"""
from where import *
import numpy as np
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def go(b,V,F,c,nb,say=print):
    """c: front=(z,y), back=(z,y), half=half its width, open=half the opening in front (rad), colour (Lab). Returns V,F without the shreds, and the collar"""
    import cv2; g=b.g; k=b.tall/1.9; zf,yf=c['front']; zb,yb=c['back']; hw=c['half']; zc=(zf+zb)/2; hd=(zf-zb)/2; rise=(yb-yf)/(zf-zb); up=unit(np.array([0,1,rise])); plane=lambda P:(P[...,1]/k-yf-(zf-P[...,2]/k)*rise)*up[1]
    n=72; t=np.linspace(c['open'],2*np.pi-c['open'],n); base=np.stack([hw*np.sin(t),yf+(zf-(zc+hd*np.cos(t)))*rise,zc+hd*np.cos(t)],1); out=unit(np.stack([np.sin(t)/hw,0*t,np.cos(t)/hd],1)); out=unit(out-np.outer(out@up,up)); tip=np.exp(-(np.minimum(t-c['open'],2*np.pi-c['open']-t)/.34)**2)
    prof=[(-.004,-.016,0),(-.0045,.010,0),(-.004,.026,0),(-.0015,.0305,0),(.0025,.0300,0),(.0065,.0245,0),(.0110,.010,0),(.0160,-.006,.5),(.0195,-.0125,1),(.0185,-.0140,1),(.0150,-.008,.7)]
    R=np.stack([base+out*(o+.004*tip*w)[:,None]+up*(u-.024*tip*w)[:,None] for o,u,w in prof]) if False else np.stack([base+out*(o+.006*tip*w)[:,None]+np.outer(u-.022*tip*w,up) for o,u,w in prof])
    fw=unit(np.array([0,-rise,1])); R[7:10]+=(tip[None,:,None]*np.array([.5,1,1])[:,None,None])*fw*.006
    R*=k; m=len(prof); idx=lambda i,j:i*n+j; i,j=np.meshgrid(np.arange(m-1),np.arange(n-1),indexing='ij'); q=np.stack([idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)],-1).reshape(-1,4); f=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
    for e in(0,n-1):                           # the two ends are shut
        for a in range(1,m-2): f=np.r_[f,[[idx(0,e),idx(a,e),idx(a+1,e)]]]
    P=R.reshape(-1,3); nr=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); mid=f[:,0]//n==6
    if (nr[mid]*np.tile(out,(m,1))[f[mid,0]]).sum()<0: f=f[:,::-1]; nr=-nr
    N=np.zeros_like(P); [np.add.at(N,f[:,a],nr) for a in range(3)]; N=unit(N)
    X=V[:,:3]; ce=X[F].mean(1); kd=b.kind; skin=np.zeros(len(V),bool); skin[:len(kd)]=kd==c['skin']; sf=skin[F].sum(1)>=2; h=plane(ce); near=np.abs(ce[:,0])<.135*k
    off=(~sf)&near&(h>.0015)&(ce[:,1]<1.66*k)&(np.hypot(ce[:,0]/k/(hw+.10),(ce[:,2]/k-zc)/(hd+.06))<1); r=np.hypot(ce[:,0]/k/(hw-.003),(ce[:,2]/k-zc-.004)/(hd-.002)); rr_=np.hypot(ce[:,0]/k/.0625,(ce[:,2]/k+.040)/.0635); off|=sf&(ce[:,1]>(yf-.02)*k)&(ce[:,1]<1.612*k)&(rr_>1)&(ce[:,2]<.022*k); off|=(~sf)&near&(ce[:,1]>1.585*k)&(ce[:,1]<1.70*k)&(h>.0015)
    # hair that hangs over the collar stays; what lay behind the old collar (the nape in shards, slivers of hair and lining) goes, and the new neck shows there instead
    if c.get('hair') is not None:
        ha=np.zeros(len(V),bool); ha[:len(kd)]=kd==c['hair']; hf=ha[F].sum(1)>=2; e_=np.linalg.norm(X[F]-X[np.roll(F,1,1)],axis=2).max(1)/k; back=(ce[:,2]<-.050*k)&(ce[:,1]>1.50*k)&(np.abs(ce[:,0])<.10*k)
        off&=~(hf&(e_<.014)); off|=back&hf&(e_>=.014)&(ce[:,1]<1.625*k); off|=(ce[:,2]<-.030*k)&(ce[:,1]>1.50*k)&(np.abs(ce[:,0])<.10*k)&(e_>=.040)&(ce[:,1]<1.650*k)&(np.hypot(ce[:,0]/k,ce[:,2]/k+.040)>.050); off|=back&~hf&(ce[:,1]>(yb-.005)*k)&(ce[:,1]<1.634*k)&(np.hypot(ce[:,0]/k,ce[:,2]/k+.040)>.050)
        say('hair kept over the collar:',int((hf&(ce[:,1]<1.66*k)&near).sum()),'nape shards off:',int((back&off&~hf).sum()))
    say('collar: shreds taken off',int((off&~sf).sum()),'cloth',int((off&sf).sum()),'skin'); W=np.zeros((len(P),nb)); W[:,g.id['chest']]=.78; W[:,g.id['neck']]=.22
    rng=np.random.default_rng(5); base_=np.array(c['colour'],'f'); im=np.zeros((96,512,3),'f')+cv2.cvtColor(base_.reshape(1,1,3),cv2.COLOR_LAB2BGR)*255; im*=1+.06*cv2.GaussianBlur(rng.normal(0,1,(96,512)).astype('f'),(0,0),1.1)[...,None]; im[60:66]*=.86      # a rib near its edge
    # the neck inside it, whole from the collar up to under the jaw
    a=np.linspace(0,2*np.pi,49); ys=np.linspace(yf-.03,c.get('chin',1.648),9); s=np.linspace(0,1,9); X=np.stack([np.stack([(.0565+.004*u)*np.sin(a),0*a+y,-.040+.006*u+(.0575+.004*u)*np.cos(a)],1) for y,u in zip(ys,s)])*k; ii,jj=np.meshgrid(np.arange(8),np.arange(48),indexing='ij'); q=np.stack([ii*49+jj,ii*49+jj+1,(ii+1)*49+jj+1,(ii+1)*49+jj],-1).reshape(-1,4); fn=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; Pn=X.reshape(-1,3); Nn=unit(Pn-np.repeat(X.mean(1),49,0)); wn=np.zeros((len(Pn),nb)); u=np.repeat(s,49); wn[:,g.id['neck']]=1-np.abs(u-.45)*1.1; wn[:,g.id['chest']]=np.maximum(0,.45-u)*1.1; wn[:,g.id['head']]=np.maximum(0,u-.45)*1.1; wn/=wn.sum(1,keepdims=True)
    sk_=cv2.cvtColor(np.array(c['skincolour'],'f').reshape(1,1,3),cv2.COLOR_LAB2BGR)*255; in_=np.zeros((96,256,3),'f')+sk_; in_*=1+.03*cv2.GaussianBlur(rng.normal(0,1,(96,256)).astype('f'),(0,0),2)[...,None]*2; neck=dict(P=Pn,N=Nn,W=wn,F=fn,uv=np.c_[np.tile(np.linspace(0,1,49),9),1-u],im=np.clip(in_,0,255).astype('u1'),px=None)
    return V,F[~off],neck,dict(P=P,N=N,W=W,F=f,uv=np.c_[np.tile(np.linspace(0,1,n),m),np.repeat(np.linspace(0,1,m),n)],im=np.clip(im,0,255).astype('u1'),px=None)
