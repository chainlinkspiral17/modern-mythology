"""weave.py OUT.png: what the things of a room are like to the touch, for where the camera comes closer than their paint is fine (painted_set.gdshader "woven").
Seven squares of 1024, one under the other, each of which goes on past its own edge: red how light a spot is (half is no change), green and blue which way it slopes.
wood (grain down), cloth, board, plaster, paper, rug, leather. Drawn here from nothing: no picture of anybody's in it."""
import sys,numpy as np,cv2
N=1024; y,x=np.mgrid[0:N,0:N].astype('f'); pi2=2*np.pi
def noise(R,gx,gy=None,p=1.):
    """soft noise that goes round: gx, gy how many lumps across and down"""
    gy=gy or gx; f=np.fft.rfft2(R.normal(0,1,(N,N))); ky=np.fft.fftfreq(N)*N; kx=np.fft.rfftfreq(N)*N; k=np.hypot(kx[None]/gx,ky[:,None]/gy); a=np.fft.irfft2(f*np.exp(-k**2*p),(N,N)); return (a/a.std()).astype('f')
def band(R,gx,gy=None): f=np.fft.rfft2(R.normal(0,1,(N,N))); gy=gy or gx; ky=np.fft.fftfreq(N)*N; kx=np.fft.rfftfreq(N)*N; k=np.hypot(kx[None]/gx,ky[:,None]/gy); a=np.fft.irfft2(f*np.exp(-np.log(np.maximum(k,1e-3))**2*2.2),(N,N)); return (a/a.std()).astype('f')
def out(h,tone,deep):
    """h the height, deep how far it stands up (spots)"""
    h=h*deep; gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2; return np.stack([np.clip(.5+.5*tone,0,1),np.clip(.5+.5*gx,0,1),np.clip(.5+.5*gy,0,1)],2)
L=[]
# wood: long fibres, open pores, the soft of each ring worn a little lower, a scratch or two
R=np.random.default_rng(1); fib=band(R,210,5)*.6+band(R,90,3)*.5; ring=np.sin(pi2*(x/N*14+.35*noise(R,3,1.2)+.05*noise(R,12,2))); pore=np.zeros((N,N),'f')
for _ in range(2600): px,py,l=R.integers(N),R.integers(N),int(R.uniform(14,70)); c=(np.arange(py,py+l))%N; pore[c,px]=np.maximum(pore[c,px],np.sin(np.linspace(0,np.pi,l))*R.uniform(.5,1))
pore=pore*(.35+.65*(ring>0)); pb=cv2.GaussianBlur(np.tile(pore,(3,3)),(0,0),.9)[N:2*N,N:2*N]; h=.35*fib+.5*ring-3.2*pb; L.append(out(h,np.clip(.16*fib-.16*ring-.75*pb+.06*noise(R,20,3),-1,1),.30))
# cloth: threads over and under, some thicker than others
n=64; R=np.random.default_rng(2); u=x/N*n+.10*noise(R,9); v=y/N*n+.10*noise(R,9); odd=(np.floor(u)+np.floor(v))%2; cu=np.abs(np.sin(np.pi*u)); cv=np.abs(np.sin(np.pi*v)); thick=R.normal(1,.14,n).astype('f')[np.floor(u).astype(int)%n]; thick2=R.normal(1,.14,n).astype('f')[np.floor(v).astype(int)%n]
warp=cu**.6*thick*(.55+.45*np.where(odd>0,cv,1-cv)); weft=cv**.6*thick2*(.55+.45*np.where(odd>0,1-cu,cu)); h=np.where(odd>0,np.maximum(warp,weft*.6),np.maximum(weft,warp*.6)); h=h+.10*band(R,260); L.append(out(h,np.clip((h-h.mean())*1.05+.10*noise(R,26),-1,1),2.6))
# board: the flutes below the skin, the felted fibres of it, flecks
R=np.random.default_rng(3); fl=np.sin(pi2*x/N*30+.10*noise(R,6)); fb=np.zeros((N*3,N*3),'f')
for _ in range(5200):
    p=R.uniform(0,N,2)+N; t=R.uniform(0,np.pi); l=R.uniform(10,34); q=p+l*np.array([np.cos(t),np.sin(t)]); m=(p+q)/2+R.normal(0,4,2); c=float(R.choice([-1,1])*R.uniform(.3,1))
    for dx in (-N,0,N):
        for dy in (-N,0,N): cv2.polylines(fb,[np.stack([p+[dx,dy],m+[dx,dy],q+[dx,dy]]).astype(np.int32)],False,c,1,cv2.LINE_AA)
fb=fb[N:2*N,N:2*N]; h=.35*fl+.5*fb+.25*band(R,150); L.append(out(h,np.clip(.035*fl+.30*fb+.12*band(R,240)+.05*band(R,90),-1,1),.55))
# plaster: trowelled, sandy, a hair crack
R=np.random.default_rng(4); big=noise(R,10,6); sand=band(R,230); mid=band(R,60); pit=np.clip(band(R,120)-2.,0,2); ridge=-np.abs(noise(R,7,5)); cr=0*big; h=.9*big+.7*mid*.5+.30*sand-1.2*pit+.8*ridge; L.append(out(h,np.clip(.06*sand+.05*mid-.28*pit,-1,1),.75))
# paper: a tooth, a few fibres
R=np.random.default_rng(5); h=.4*band(R,260)+.4*band(R,110); L.append(out(h,np.clip(.07*band(R,250)+.05*noise(R,40),-1,1),.55))
# rug: rows of knots, each a tuft of wool
n=40; R=np.random.default_rng(6); v=y/N*n+.16*noise(R,14); row=np.floor(v); u=x/N*n+.5*(row%2)+.16*noise(R,14); fu,fv=(u%1)-.5,(v%1)-.5; tuft=np.clip(1-(fu**2*3.2+fv**2*3.6)*1.5,0,1)**.7; val=R.normal(0,1,(n+2,n+2)).astype('f')[row.astype(int)%n,np.floor(u).astype(int)%n]; wool=band(R,300)*.6+band(R,140)*.5; h=tuft*(1+.16*val)+.16*wool; L.append(out(h,np.clip((tuft-tuft.mean())*1.0+.13*val+.16*wool,-1,1),3.0))
# leather and book cloth: small plates with creases between
R=np.random.default_rng(7); P=R.uniform(0,N,(2600,2)); from scipy.spatial import cKDTree
T=cKDTree(P,boxsize=N); d,_=T.query(np.stack([x.ravel(),y.ravel()],1)%N,k=2); e=(d[:,1]-d[:,0]).reshape(N,N); e=np.clip(e/7,0,1).astype('f')**.6; h=e*1.+.18*noise(R,30)+.08*band(R,200); L.append(out(h,np.clip((e-e.mean())*.55+.10*noise(R,36),-1,1),1.6))
A=np.concatenate(L); cv2.imwrite(sys.argv[1],np.round(A[...,::-1]*255).astype(np.uint8)); print(A.shape,[round(float(l[...,0].std()),3) for l in L])
