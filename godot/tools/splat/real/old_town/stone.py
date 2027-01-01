"""stone.py (old town): the stone of St. Jude's, cut out of Andy's painting of its wall (v5_st_jude, angle 11): blocks laid in courses, and the same stone without joints for columns, steps and cornices.
Two layers more than the shared surfaces, 3.264 m a side. usage: stone.py PAINTING OUTDIR. Out: v5_st_jude.more.png, v5_st_jude.more_slope.png (and the same under v5_armory_park)"""
import sys,cv2,numpy as np,os
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..'))+'/'; N=1024; R=np.random.default_rng(4); im=cv2.imread(sys.argv[1]).astype(np.float32)[150:850,1620:2048]/255
Q=[(242,135,338,222),(172,40,352,128),(172,240,300,322),(108,332,226,412),(238,332,425,418),(110,425,298,508),(308,430,425,530),(224,522,362,632),(106,512,216,606)]      # his blocks, one by one
def block(h,w):
    x0,y0,x1,y1=Q[R.integers(len(Q))]; p=im[y0+4:y1-4,x0+4:x1-4]; p=cv2.resize(p,(max(w+40,int(p.shape[1]*3.3)),max(h+30,int(p.shape[0]*3.3))),interpolation=cv2.INTER_CUBIC); p=p[:,::-1] if R.random()<.5 else p; p=p[::-1] if R.random()<.3 else p
    y,x=R.integers(0,p.shape[0]-h+1),R.integers(0,p.shape[1]-w+1); p=np.clip(p[y:y+h,x:x+w],.01,1)**2.2; p=p/np.median(p,(0,1)); l=p.mean(2,keepdims=True); return (p*(np.clip(l,.05,3)**-.25))**.72
kit=lambda n,f: (lambda g: g/np.maximum(cv2.GaussianBlur(np.tile(g,(3,3)),(0,0),30)[N:2*N,N:2*N],.05))(cv2.resize(cv2.imread(G+'assets/textures/surface_kit/%s/%s.jpg'%(n,f)),(N,N),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)/255)
g1,g2=kit('concrete','detail_2'),kit('plaster','detail'); rows=7; C=np.ones((N,N,3),np.float32); J=np.zeros((N,N),np.float32); tone=np.ones((N,N),np.float32)
ys=np.round(np.linspace(0,N,rows+1)).astype(int)
for i in range(rows):
    n=R.integers(3,5); e=np.sort((np.arange(n)+R.uniform(-.28,.28,n)+.5*(i%2))/n%1); e=np.round(e*N).astype(int)
    for a,b in zip(e,np.r_[e[1:],e[0]+N]):
        h,w=ys[i+1]-ys[i],b-a; p=block(h,w); ix=np.arange(a,b)%N; C[ys[i]:ys[i+1],ix]=p*R.uniform(.88,1.12); yy,xx=np.mgrid[0:h,0:w]; d=np.minimum(np.minimum(yy+.5,h-yy-.5),np.minimum(xx+.5,w-xx-.5))*3.264/N+cv2.GaussianBlur(R.normal(size=(h,w)).astype(np.float32),(0,0),3)*.006; J[ys[i]:ys[i+1],ix]=np.clip((d-.003)/.006,0,1)
plain=np.ones((N,N,3),np.float32); wgt=np.zeros((N,N,1),np.float32)+1e-4; plain*=1e-4                       # no joints: pieces laid over one another with soft edges
for _ in range(260):
    h,w=R.integers(180,270),R.integers(220,360); p=block(h,w); m=np.outer(np.hanning(h),np.hanning(w))[...,None]**.8; iy,ix=(np.arange(h)+R.integers(N))%N,(np.arange(w)+R.integers(N))%N; plain[np.ix_(iy,ix)]+=p*m; wgt[np.ix_(iy,ix)]+=m
plain/=wgt; plain=1+(plain-1)*1.35; grain=(.55+.45*np.clip(g1,.3,1.8))*(.70+.30*np.clip(g2,.4,1.6)); out=[];slo=[]
for c,j in ((C,J),(plain,np.ones_like(J))):
    c=np.clip(c,.12,2.2)*grain[...,None]; l=c.mean(2); c=(l[...,None]*.35+c*.65); c=c*j[...,None]+(1-j[...,None])*np.array([.60,.66,.72])*1.05; c*=(1/np.median(c.mean(2)))
    h=np.clip(j*.75+.18*np.clip(cv2.GaussianBlur(l,(0,0),1.5),0,1.6)*j+.07*(g1-1),0,1); z=np.tile(h,(3,3)); k=.014/(2*3.264/N); gx=(np.roll(z,-1,1)-np.roll(z,1,1))[N:2*N,N:2*N]*k; gy=(np.roll(z,-1,0)-np.roll(z,1,0))[N:2*N,N:2*N]*k
    out.append(np.dstack([np.clip(c*.5,0,1),h])); slo.append(np.dstack([np.zeros_like(h)+.5,np.clip(.5-gy*.4,0,1),np.clip(.5+gx*.4,0,1),np.ones_like(h)]))
for p in ('v5_st_jude','v5_armory_park'):
    cv2.imwrite(sys.argv[2]+'/%s.more.png'%p,(np.vstack(out)*255).round().astype(np.uint8)); cv2.imwrite(sys.argv[2]+'/%s.more_slope.png'%p,(np.vstack(slo)*255).round().astype(np.uint8))
