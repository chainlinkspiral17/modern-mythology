"""sky.py (bayou): the evening Andy painted over her river (bungalow v005, v007; vol5_prelude_minstrals): amber where the sun stands, rose over it, violet on top, small cloud lit from under. Out: sky.png"""
import numpy as np,cv2,build as B
W,H=4096,2048; r=np.random.default_rng(12); u=((np.arange(W)+.5)/W-.5)*2*np.pi; el=90-(np.arange(H)+.5)/H*180; U,E=np.meshgrid(u,np.radians(el)); e=np.degrees(E); s=np.array(B.SUN['way'],float); s/=np.linalg.norm(s)
D=np.stack([np.sin(U)*np.cos(E),np.sin(E),-np.cos(U)*np.cos(E)],-1); flat=s*[1,0,1]; flat/=np.linalg.norm(flat); az=(D@flat)/np.maximum(np.cos(E),.05); toward=np.clip(az*.5+.5,0,1)[...,None]**1.6; x=[-90,-2,0,5,12,24,45,90]
def ramp(c): return np.stack([np.interp(el,x,[q[i] for q in c]) for i in range(3)],-1)[:,None].astype(np.float32)/255
near=ramp([(96,62,46),(244,146,72),(250,162,80),(248,150,70),(244,138,78),(214,118,98),(150,104,122),(104,92,126)]); away=ramp([(86,64,62),(206,140,112),(224,150,118),(214,136,118),(188,122,122),(146,110,130),(112,98,128),(88,86,118)])
base=near*toward+away*(1-toward)
n=2048; fy,fx=np.meshgrid(np.fft.fftfreq(n,1/n),np.fft.fftfreq(n,1/n),indexing='ij'); q=np.hypot(fx*.62,fy*1.25); A=np.where(q>0,1/np.maximum(q,9.)**1.45,0)*(q<800); F=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*A).real.astype(np.float32); F/=F.std()
inv=1/np.maximum(np.sin(np.maximum(E,np.radians(1.2))),.02); X=np.sin(U)*np.cos(E)*inv; Z=-np.cos(U)*np.cos(E)*inv
def at(X,Z,k=120.): return cv2.remap(F,np.float32((X*k+700)%n),np.float32((Z*k+300)%n),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
d=at(X,Z); cov=np.clip((d+.12)/1.3,0,1); cov=cov*cov*(3-2*cov); edge=np.clip((d-at(X+flat[0]*.16,Z+flat[2]*.16))*.45+.5,0,1)[...,None]
hot,cold=np.array([1.,.64,.34]),np.array([.50,.36,.40]); hot=hot*(.55+.45*toward)+cold*.45*(1-toward); col=cold*(1-edge)+hot*edge
a=(cov*np.clip((e-1)/6,0,1)*(.80-.35*np.clip((e-45)/40,0,1)))[...,None]; out=base*(1-a)+col*a; g=np.clip(D@s,0,1); out+=(np.exp((g-1)*18)*.30+np.exp((g-1)*260)*.55+(g>np.cos(np.radians(.8)))*1.2)[...,None]*np.array([1.,.58,.26])
k=np.maximum(out.max(-1,keepdims=True),1e-3); out=out*np.where(k>.92,(.92+.08*(1-np.exp(-(k-.92)/.5)))/k,1.)+np.clip(k-1.3,0,1)*.25      # the glow stays amber: cut off at white it would turn a greenish yellow
import os; os.makedirs('look',exist_ok=True); cv2.imwrite('sky.png',(np.clip(out,0,1)[...,::-1]*255).round().astype(np.uint8)); cv2.imwrite('look/sky.jpg',cv2.resize((np.clip(out[300:1060],0,1)[...,::-1]*255).astype(np.uint8),(2000,371)))
