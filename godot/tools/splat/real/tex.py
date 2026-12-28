"""tex.py: the surfaces of the street. Their colours (how brick differs from brick, slate from slate) are taken out of Andy's paintings, the grain under them from the
game's own surface kit. 1.632 m a side. rgb: how much lighter or darker than the thing's own colour (x 0.5); a: height. And the slopes of that height."""
import numpy as np,cv2
from scipy import ndimage as nd
G=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','..'))+'/'; K=G+'assets/textures/surface_kit/'; P=G+'assets/concept/scenes/angles/v6_meadowlark_circle/painted/v%03d.png'
N=1024; M=1.632; R=np.random.default_rng(5)
kit=lambda n,f='detail': cv2.resize(cv2.imread(K+n+'/'+f+'.jpg'),(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def grain(n,f='detail',s=40): g=kit(n,f).mean(2); return g/np.maximum(cv2.GaussianBlur(np.tile(g,(3,3)),(0,0),s)[N:2*N,N:2*N],.05)
def tones(k,x0,y0,x1,y1,n,much=1.):                      # n colours out of a painted place, each against what is around it
    q=(cv2.imread(P%k)[y0:y1,x0:x1,::-1].astype(np.float32)/255)**2.2; b=cv2.GaussianBlur(q,(0,0),1.3); r=b/np.maximum(cv2.GaussianBlur(q,(0,0),14),.002); r=r.reshape(-1,3); r=r[(r.min(1)>.35)&(r.max(1)<2.2)]; r=r[R.integers(0,len(r),n)]; l=r@np.array([.3,.55,.15]); return np.clip((l[:,None]**(.5*much))*np.clip(r/l[:,None],.5,1.6)**.16,.5,1.6)
def slopes(h,depth): z=np.tile(h,(3,3)); gx=(np.roll(z,-1,1)-np.roll(z,1,1))[N:2*N,N:2*N]*depth/(2*M/N); gy=(np.roll(z,-1,0)-np.roll(z,1,0))[N:2*N,N:2*N]*depth/(2*M/N); return gx,-gy
def cells(rows,cols,off,jit,gap,seed):                   # which stone, and how far inside it (metres)
    r=np.random.default_rng(seed); Y=(np.arange(N)+.5)/N*rows; ry=Y.astype(int); fy=Y-ry; ID=np.zeros((N,N),int); D=np.zeros((N,N),np.float32)
    for i in range(rows):
        e=(np.arange(cols)+off*(i%2)+r.uniform(-jit,jit,cols))/cols; e=np.sort(e%1); X=(np.arange(N)+.5)/N; j=np.searchsorted(e,X)-1; lo=np.where(j<0,e[-1]-1,e[j]); hi=np.where(j+1>=cols,e[0]+1,e[np.minimum(j+1,cols-1)]); j=j%cols
        w=np.where(ry==i)[0]; dx=np.minimum(X-lo,hi-X)*M; dy=np.minimum(fy[w],1-fy[w])*M/rows; ID[w]=i*cols+j; D[w]=np.minimum(dx[None],dy[:,None])-gap/2
    return ID,D,fy
L=[]
# 0 brick
ID,D,fy=cells(24,8,.5,.02,.011,1); D=D+ (cv2.GaussianBlur(R.normal(size=(N,N)).astype(np.float32),(0,0),3)*3*.0012); t=tones(20,1620,400,1720,470,24*8,.9); t2=tones(18,60,360,170,430,24*8,.7); t=(t*t2)**.6; g=grain('brick','detail',18); g2=grain('plaster','detail',30)
face=np.clip(D/.004,0,1); h=np.clip(D/.006,0,1)**.7*(.80+.12*R.random(24*8)[ID])+.10*(g2-1)*face; col=t[ID]*(.80+.20*np.clip(g,.6,1.4))[...,None]*(.75+.25*np.clip(g2,.5,1.5))[...,None]; mort=np.array([.92,.90,.86])*.80*(.7+.3*g2)[...,None]; g3=grain('stone','detail_2' if __import__('os').path.exists(K+'stone/detail_2.jpg') else 'detail',22); q=(.62+.38*np.clip(g,.4,1.7))*(.55+.45*np.clip(g2,.4,1.6))*(.72+.28*np.clip(g3,.3,1.8)); edge=.72+.28*np.clip(D/.010,0,1); col=np.repeat((q*edge)[...,None],3,2); idb=(np.random.default_rng(8).permutation(24*8)/(24*8.))[ID]
mort=np.repeat((.70+.30*np.clip(g2*g3,.3,1.6))[...,None],3,2); L.append((col*face[...,None]+mort*(1-face[...,None]),h,.009)); IDS={0:(idb,face)}
# 1 slate
ID,D,fy=cells(12,6,.5,.16,.006,2); t=tones(18,60,215,330,300,72,.9); g=grain('roof','detail_2',20); s=grain('stone','detail',24); face=np.clip(D/.004,0,1); lap=fy; h=(.25+.75*lap)*(.9+.1*R.random(72)[ID])*np.clip(face+.3,0,1)+.06*(s-1); col=t[ID]*(.75+.25*np.clip(s,.4,1.7))[...,None]*(.62+.38*np.clip(lap*4,0,1))[...,None]*(.6+.4*face)[...,None]; q=(.55+.45*np.clip(s,.3,1.9))*(.55+.45*np.clip(g,.4,1.7))*(.30+.70*np.clip(lap*7,0,1))*(.35+.65*face); L.append((np.repeat(q[...,None],3,2),h,.012)); IDS[1]=((np.random.default_rng(9).permutation(72)/72.)[ID],np.ones_like(face))
# 2 painted wood
g=grain('siding','detail',60); w=kit('siding','wear').mean(2); L.append((np.repeat((.90+.10*np.clip(g,.4,1.6))[...,None],3,2)*(1+(w/w.mean()-1)*.18)[...,None],.5+.2*(g-1),.002))
# 3 poured concrete 4 asphalt 5 fence board 6 bark 7 earth
g=grain('concrete','detail',50); g2=grain('concrete','detail_2',30); w=kit('concrete','wear').mean(2); q=np.clip(g,.3,1.5)*.6+.4*g2; L.append((np.repeat(q[...,None],3,2)*(1+(w/w.mean()-1)*.5)[...,None],.5+.4*(q-1),.004))
g=grain('asphalt','detail',14); g2=grain('gravel','detail',12); q=np.clip(g,.2,2.); t=tones(20,1100,900,1500,1100,64,.8).mean(0); L.append((np.repeat((.35+.65*q)[...,None],3,2),.5+.5*(cv2.GaussianBlur(q,(0,0),1.6)-1)+.3*(g2-1),.007))
g=grain('wood','detail',60); L.append((np.repeat((.45+.55*np.clip(g,.2,1.6))[...,None],3,2),.5+.4*(g-1),.004))
g=grain('bark','detail',30); L.append((np.repeat((.3+.7*np.clip(g,.1,1.9))[...,None],3,2),np.clip(cv2.GaussianBlur(g,(0,0),1.5)-.5,0,1),.02))
g=grain('ground','detail',30); L.append((np.repeat((.3+.7*np.clip(g,.1,1.9))[...,None],3,2),np.clip(cv2.GaussianBlur(g,(0,0),1.5)-.5,0,1),.02))
A=[];B=[]
for i,(c,h,d) in enumerate(L):
    c=np.clip(c/c.mean()*.5,0,1); gx,gy=slopes(np.clip(h,0,1).astype(np.float32),d); A.append(np.dstack([c[...,::-1],np.clip(h,0,1)])); B.append(np.dstack([IDS[i][0] if i in IDS else np.full((N,N),.5),np.clip(gy*.4+.5,0,1),np.clip(gx*.4+.5,0,1),IDS[i][1] if i in IDS else np.ones((N,N))]))
cv2.imwrite('surf.png',(np.vstack(A)*255).round().astype(np.uint8)); cv2.imwrite('slope.png',(np.vstack(B)*255).round().astype(np.uint8)); cv2.imwrite('look/tex.jpg',np.hstack([cv2.resize((a[...,:3]*255).astype(np.uint8),(480,480),interpolation=3) for a in A[:4]]+[]))

# his own tones, dark to light: 64 bricks, 64 slates, 64 boards (sRGB, as colours of the thing itself)
def own(k,boxes,n,mid,much,sat,blur):
    a=[]
    for x0,y0,x1,y1 in boxes:
        q=(cv2.imread(P%k)[y0:y1,x0:x1,::-1].astype(np.float32)/255)**2.2; b=cv2.GaussianBlur(q,(0,0),blur); r=b/np.maximum(cv2.GaussianBlur(q,(0,0),blur*9),.002); a.append(r.reshape(-1,3))
    r=np.concatenate(a); l=r@np.array([.3,.55,.15]); r=r[(l>.3)&(l<2.6)]; r=r[R.integers(0,len(r),n*40)]; l=r@np.array([.3,.55,.15]); o=np.argsort(l); r=r[o].reshape(n,40,3)[:,7]; l=r@np.array([.3,.55,.15]); hue=r/l[:,None]; l=l/np.median(l); return np.array(mid)*(l[:,None]**much)*np.clip(hue/np.median(hue,0),.7,1.4)**sat
T_=[own(3,[(180,390,300,560),(680,430,760,560)],64,(.190,.136,.122),.62,.38,2.2),own(3,[(200,210,900,330),(500,250,1300,360)],64,(.052,.049,.060),1.0,.8,2.0),own(12,[(860,510,1120,590)],64,(.120,.085,.066),.9,.6,1.6)]
im=np.clip(np.stack(T_),0,1)**(1/2.2); cv2.imwrite('real_tones.png',(im[...,::-1]*255).round().astype(np.uint8)); cv2.imwrite('look/z2.jpg',cv2.resize((im[...,::-1]*255).astype(np.uint8),(1280,300),interpolation=0))
