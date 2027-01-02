"""stucco.py (old town): the plaster of the New Orleans houses, for ../../antonio_office's street: laid out of pieces of the plaster in Andy's paintings of the office (SET_WORK/bung/tex/n_plaster.png), cracked and weathered.
Two layers more than the shared surfaces, 3.264 m a side. usage: stucco.py OUTDIR. Out: v5_marigny.more.png, v5_marigny.more_slope.png"""
import sys,os,cv2,numpy as np
N=1024; R=np.random.default_rng(5); W=os.environ.get('SET_WORK',os.path.expanduser('~/set_work')); import json; M=json.load(open(W+'/bung/tex/meta.json'))['n_plaster']; im=(cv2.imread(W+'/bung/tex/n_plaster.png').astype(np.float32)/M['k'])**2; sc=N/3.264/M['S']; im=cv2.resize(im,None,fx=max(sc,.2),fy=max(sc,.2),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC); out,slo=[],[]
def laid(n,lo,hi):
    o=np.zeros((N,N,3),np.float32); g=np.zeros((N,N,1),np.float32)+1e-4
    for _ in range(n):
        h,w=[int(min(R.integers(lo,hi),q-2)) for q in im.shape[:2]]; y,x=R.integers(0,im.shape[0]-h),R.integers(0,im.shape[1]-w); p=im[y:y+h,x:x+w]; p=p[:,::-1] if R.random()<.5 else p; p=p/np.median(p,(0,1)); m=np.outer(np.hanning(h),np.hanning(w))[...,None]**.9; iy,ix=(np.arange(h)+R.integers(N))%N,(np.arange(w)+R.integers(N))%N; o[np.ix_(iy,ix)]+=p*m; g[np.ix_(iy,ix)]+=m
    return o/g
tile=lambda s,q:(lambda z:z/(z.std()+1e-6))(cv2.GaussianBlur(np.tile(R.normal(size=(N,N)).astype(np.float32),(3,3)),(0,0),s)[N:2*N,N:2*N])*q
for many in (1.,.5):
    c=laid(int(260),150,300); c=1+(c-1)*1.5; n1=tile(26,1.); n2=tile(7,1.); cr=np.exp(-(np.abs(n1+.35*n2)/.030)**2)*np.clip(tile(60,1.)*.9+.1,0,1)*many; worn=np.clip((tile(44,1.)+.3*n2-1.15)*6,0,1)*many; c=c*(1-.45*cr)[...,None]; c=c*(1-worn[...,None])+worn[...,None]*np.array([.52,.60,.78])*(.8+.2*c.mean(2,keepdims=True)); c*=(1+.05*tile(1.,1.))[...,None]; c/=np.median(c.mean(2))
    h=np.clip(.72-.40*worn-.30*cr+.05*n2+.05*tile(2.,1.),0,1); z=np.tile(h,(3,3)); k=.012/(2*3.264/N); gx=(np.roll(z,-1,1)-np.roll(z,1,1))[N:2*N,N:2*N]*k; gy=(np.roll(z,-1,0)-np.roll(z,1,0))[N:2*N,N:2*N]*k; out.append(np.dstack([np.clip(np.clip(c,.05,2.)*.5,0,1),h])); slo.append(np.dstack([np.zeros_like(h)+.5,np.clip(.5-gy*.4,0,1),np.clip(.5+gx*.4,0,1),np.ones_like(h)]))
cv2.imwrite(sys.argv[1]+'/v5_marigny.more.png',(np.vstack(out)*255).round().astype(np.uint8)); cv2.imwrite(sys.argv[1]+'/v5_marigny.more_slope.png',(np.vstack(slo)*255).round().astype(np.uint8)); cv2.imwrite(sys.argv[1]+'/stucco.jpg',(np.vstack(out)[...,:3]*255).astype(np.uint8))
