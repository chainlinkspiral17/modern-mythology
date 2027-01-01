"""sky_day.py: the afternoon over Harmony Creek, in the blues of Andy's paintings (v6_kwik_stop_outside, v6_cosmic_comics_outside), with a few fair-weather clouds and a sun in the southwest. Out: sky.png"""
import numpy as np,cv2
W,H=4096,2048; r=np.random.default_rng(12); u=((np.arange(W)+.5)/W-.5)*2*np.pi; el=90-(np.arange(H)+.5)/H*180; U,E=np.meshgrid(u,np.radians(el)); e=np.degrees(E)
stops=[(-90,(150,160,165)),(-2,(186,205,222)),(0,(188,214,238)),(6,(165,204,243)),(16,(140,188,243)),(32,(116,169,238)),(60,(92,146,226)),(90,(80,132,214))]; x=[a for a,_ in stops]; base=np.stack([np.interp(el,x,[c[i] for _,c in stops]) for i in range(3)],-1)[:,None].repeat(W,1).astype(np.float32)/255
# clouds lie on a level 1400 m up: their places are found there, so that they shrink toward the edge of the land as clouds do
n=2048; fy,fx=np.meshgrid(np.fft.fftfreq(n,1/n),np.fft.fftfreq(n,1/n),indexing='ij'); k=np.hypot(fx,fy); A=np.where(k>0,1/np.maximum(k,5.)**1.62,0)*(k<700); F=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*A).real.astype(np.float32); F/=F.std()
q=1/np.maximum(np.sin(np.maximum(E,np.radians(1.2))),.02); X=np.sin(U)*np.cos(E)*q; Z=-np.cos(U)*np.cos(E)*q
def at(X,Z,k=150.,o=(0,0)): return cv2.remap(F,np.float32((X*k+o[0]+700)%n),np.float32((Z*k+o[1]+300)%n),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
d=at(X,Z); cov=np.clip((d-1.05)/.9,0,1); cov=cov*cov*(3-2*cov); s=np.array([-.42,.74,.52]); s/=np.linalg.norm(s); g0=np.stack([np.sin(U)*np.cos(E),np.sin(E),-np.cos(U)*np.cos(E)],-1)@s; cov*=1-np.clip((g0-.80)/.14,0,1); lit=np.clip((d-at(X+s[0]*.10,Z+s[2]*.10))*.55+.62,0,1); col=np.array([.70,.77,.86])*(1-lit[...,None])+np.array([1.,.995,.98])*lit[...,None]
a=(cov*np.clip((e-1.5)/5,0,1)*(.92-.35*np.clip((e-40)/40,0,1)))[...,None]; hz=np.clip(1-e/12,0,1)[...,None]; col=col*(1-hz*.55)+base*hz*.55; out=base*(1-a)+col*a
D=np.stack([np.sin(U)*np.cos(E),np.sin(E),-np.cos(U)*np.cos(E)],-1)@s; g=np.clip(D,0,1); out+=(np.exp((g-1)*26)*.20+np.exp((g-1)*420)*.5+(g>np.cos(np.radians(.5)))*1.)[...,None]*np.array([1.,.96,.86])
cv2.imwrite('sky.png',(np.clip(out,0,1)[...,::-1]*255).round().astype(np.uint8)); cv2.imwrite('look/sky.jpg',cv2.resize((np.clip(out[300:1060],0,1)[...,::-1]*255).astype(np.uint8),(2000,371)))
