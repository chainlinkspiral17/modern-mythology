"""relight.py: a small change of shape or stuff without baking again. Lays every patch's light, as it was baked (out/geo.npz, out/light_d.npy), where the patch lies now: same patches, same order.
Run it in the set's folder after the change and before comp.py; the light as baked is kept beside it (light_d.baked.npy) and is always what it starts from"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,re,numpy as np,cv2; sys.argv=['x']
exec(re.split(r"exec\(open\((HERE|BUNG)\+'/tail\.py'\)",open('build.py').read())[0])
for q in R.L: q['spec']=V(q['spec'],res=q['spec']['res']*RES.get(q['tag'],1.))
WD=globals().get('WIDE',8192); H=int(np.ceil(R.pack(WD,RS)/512)*512); now=np.array([(q['x'],q['y'],q['tw'],q['th']) for q in R.L])
GEO='out/geo.baked.npz'; GEO=GEO if os.path.exists(GEO) else 'out/geo.npz'      # the shapes the light was baked on: put a copy there before the set is built again, for the build writes over its own
g=np.load(GEO); U,F,K=g['U'],g['F'],g['K']; SRC='out/light_d.baked.npy'
if not os.path.exists(SRC) or os.path.getmtime(SRC)<os.path.getmtime(GEO): os.replace('out/light_d.npy',SRC); os.utime(SRC)
L=np.load(SRC); s=WD//L.shape[1]; H0=L.shape[0]*s; n=len(R.L); assert K.max()<n,(K.max(),n)
lo=np.full((n,2),9.); hi=np.full((n,2),-9.)
for c in range(3): np.minimum.at(lo,K,U[F[:,c]]); np.maximum.at(hi,K,U[F[:,c]])
span=lambda v:(0.,1.) if v is None or np.ptp(v)<1e-9 else (float(np.min(v)),float(np.ptp(v))); ext=np.array([(span(q.get('U'))[0],span(q.get('W'))[0],span(q.get('U'))[1],span(q.get('W'))[1]) for q in R.L]); 
raw=np.concatenate([lo,hi-lo],1)*[WD,H0,WD,H0]; tw_,th_=raw[:,2]/ext[:,2],raw[:,3]/ext[:,3]                 # a wall whose openings reach below it runs past its own sheet: the sheet's size is the corners' span over their share of it
was=np.round(np.stack([raw[:,0]-ext[:,0]*tw_,raw[:,1]-ext[:,1]*th_,tw_,th_],1)).astype(int); gone=lo[:,0]>8; was[gone]=now[gone]; print('moved',int((was!=now).any(1).sum()),'of',n,'high',H0,H)
N=np.zeros((H//s,WD//s,3),L.dtype)
for (x,y,w,h),(X,Y,W_,H_),new_ in zip(was,now,gone):
    if new_: continue                                        # came after the light: it brings its own (kind 'glow')
    a=L[max(0,y//s-1):-(-(y+h)//s)+1,max(0,x//s-1):-(-(x+w)//s)+1].astype('f'); x0,y0=max(0,X//s-2),max(0,Y//s-2); m=np.array([[(W_/w),0,X/s-(x/s-max(0,x//s-1))*(W_/w)-x0],[0,(H_/h),Y/s-(y/s-max(0,y//s-1))*(H_/h)-y0]],'f')
    ww,hh=min(W_//s+5,N.shape[1]-x0),min(H_//s+5,N.shape[0]-y0); t=cv2.warpAffine(a,m,(ww,hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    X1,Y1=min(N.shape[1],-(-(X+W_)//s)+1),min(N.shape[0],-(-(Y+H_)//s)+1); xa,ya=max(0,X//s-1),max(0,Y//s-1); N[ya:Y1,xa:X1]=t[ya-y0:Y1-y0,xa-x0:X1-x0]
np.save('out/light_d.npy',N)
