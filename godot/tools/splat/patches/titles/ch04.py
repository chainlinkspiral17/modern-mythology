from touch import *
p=Pic(load('chapter_v6_ch04.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
# in front of the window: comic, red toy, dark card, window frame on the right; the big power pole outside
p.keep=poly(im,[(300,0),(334,60),(346,155),(361,262),(361,300),(300,300)])|poly(im,[(340,270),(395,270),(415,281),(472,283),(474,286),(481,306),(484,330),(486,390),(340,390)])|rect(im,669,0,740,400)
pole=poly(im,[(611,74),(620,74),(622,160),(626,320),(614,320),(610,160)])|rect(im,583,84,650,98)|rect(im,588,104,648,117)|poly(im,[(594,134),(640,134),(640,150),(594,152)])
P1=ell(im,464,143,58,60)|poly(im,[(408,130),(522,130),(522,168),(512,200),(490,212),(438,212),(410,190),(404,165)])|poly(im,[(462,160),(482,160),(478,200),(482,290),(484,312),(472,286),(468,230)])
P2=ell(im,379,199,30,38)|rect(im,368,215,385,272)
P3=ell(im,556,236,50,42)|rect(im,535,258,572,318)|ell(im,571,182,14,14)|ell(im,541,188,9,11)|rect(im,580,280,594,322)
P4=(ell(im,652,215,30,32)|rect(im,640,240,656,322))&(X<669)
hedge=poly(im,[(480,319),(560,317),(612,320),(668,322),(668,400),(480,400)])
bad=dil(P1|P2|P3|P4|pole|hedge|p.keep,1); p.keep|=pole
ok=~(bad|pole|p.keep|hedge)&rect(im,340,0,669,318); tg=smooth(im,ok,16)[0]; k=dict(bad=bad,block=hedge|(dil(P1|P2|P3|P4,3)&(L<30)),hp=14,tgt=tg,lam=.004)
p.fill([(P1&(Y<166),4,-86),(P1&(Y>=166),0,-160)],**k)
p.fill([(P2,0,-105)],**k)
p.fill([(P3,-96,-160)],**k)
p.fill([(P4,-100,-132)],**k)
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
sil=(41,30,22)
c,a=T(3); p.tree(c,a,376,176,190,150,col=sil,contrast=1.1,blur=.7,keep=hedge&(Y>322))
c,a=T(5); p.tree(c,a,516,206,112,116,col=(46,34,25),contrast=1.1,blur=.8,keep=hedge&(Y>322),flip=True)
c,a=T(4); p.tree(c,a,618,196,96,126,col=(50,38,29),contrast=1.1,blur=.9,keep=hedge&(Y>322))
c,a=T(2); p.tree(c,a,336,214,76,76,col=(58,44,33),contrast=1.1,blur=.9)
# ragged hedge top again where the trunks came out of it
p.keep=p.keep&~hedge
p.fill([(rect(im,534,311,574,326),-43,0),(rect(im,578,311,597,326),-88,1)],bad=pole)
# wires that ran behind the palms
wc=(34,26,20)
p.wire([(398,138),(430,139),(470,137),(521,128)],wc,1.,.7,blur=.5)
p.wire([(398,194),(440,190),(482,183),(533,170)],wc,1.1,.75,blur=.5)
p.wire([(424,210),(450,206),(480,200),(505,194),(531,184)],wc,1.1,.75,blur=.5)
# rain drops on the glass over the new trees, taken from the hedge below them
hx0,hx1,hy0,hy1=488,612,320,366; hp=im[hy0:hy1,hx0:hx1]; md=cv2.medianBlur(hp.astype(np.uint8),9).astype(np.float32); sp=np.clip(hp-md-10,0,255)
r=np.random.default_rng(7); band=[np.roll(np.tile(sp[k:k+25],(1,4,1))[:,::r.choice([-1,1])],int(r.integers(0,400)),1) for _ in range(3) for k in r.permutation([0,7,14,21])]
sp=np.vstack(band)
g=np.zeros_like(im); g[170:320,340:669]=sp[:150,:329]
m=(lum(p.im)<60)&(np.abs(p.im-im).max(2)>4)&p.T
g=g*cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None]*(~p.keep)[...,None]*.8
p.im=np.clip(p.im+g,0,255); p.T|=g.max(2)>0
# the ragged tree in the shop window on the right gets a full rounded crown: only sky gaps are darkened, rain drops and lamp stay
pn=poly(im,[(1376,98),(1473,92),(1473,190),(1376,190)]); c,a=fulloak(seed=6); z=np.zeros((H,W,3),np.float32); q,A=place(z,grey(c)*0+1,a,1384,97,120,128,blur=1.6)
nz=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32),(0,0),2.2); nz/=nz.std()
hot=np.clip((lum(p.im)-cv2.GaussianBlur(lum(p.im),(0,0),5)-14)/16,0,1)*np.clip((p.im[...,2]-p.im[...,0]+25)/30,0,1); hot=np.maximum(hot,np.clip((lum(p.im)-120)/40,0,1)); lamp=np.clip((ell(im,1417,195,22,22)).astype(np.float32),0,1)
A=A*cv2.GaussianBlur(pn.astype(np.float32),(0,0),.8)*(1-np.maximum(hot,cv2.GaussianBlur(lamp,(0,0),4)))*np.clip((178-Y)/26.,0,1)
t=np.array([50,40,33],np.float32)*(1+.16*nz[...,None]); p.im=p.im*(1-A[...,None])+np.minimum(p.im,t)*A[...,None]; p.T|=A>0
