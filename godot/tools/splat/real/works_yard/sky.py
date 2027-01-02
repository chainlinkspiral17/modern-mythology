"""sky.py DIR OUT.png: the evening over Frasier's warehouse, all round, out of Andy's own paintings of it (DIR/vNNN.png, angles of v5_cathedral_exterior): each gives the piece of sky that stands free in it, one melts into the next; over them, where no
painting looks, more of the same cloud. It is a sky, infinitely far: nothing that stands on the ground is taken from a picture."""
import sys,json,os,numpy as np,cv2
W,H=6144,3072; here=os.path.dirname(os.path.abspath(__file__)); A=json.load(open(os.path.join(here,'../../plans/v5_cathedral_exterior.json')))['angles']; R=np.random.default_rng(5)
# the free sky of each: down to what stands on the ground (tenths of the picture's width and height), the poles that are taken out of it, and where the wires hang
LINE={0:[(0,1.9),(.35,1.9),(.9,2.6),(1.1,3.1),(1.5,3.1),(2.,3.2),(3.,3.4),(3.6,3.4),(4.,2.8),(4.4,3.1),(5.2,2.8),(5.5,3.3),(6.1,3.5),(6.8,3.3),(7.5,3.1),(8.2,2.5),(8.8,2.7),(9.2,2.5),(9.5,2.4),(9.55,1.4),(10,1.4)],
 4:[(0,2.),(.5,2.1),(.85,2.6),(1.,2.9),(2.,2.85),(3.2,3.1),(4.1,3.6),(4.8,3.7),(5.6,3.1),(6.5,3.1),(6.9,2.6),(7.6,2.5),(7.9,3.),(8.3,2.6),(8.55,2.5),(8.8,2.6),(9.3,2.7),(9.6,2.4),(9.62,.95),(10,.95)],
 5:[(5.9,2.7),(6.3,2.7),(6.5,3.7),(7.5,3.8),(8.,3.7),(8.7,3.1),(9.3,3.1),(9.6,3.5),(9.8,3.4)],
 12:[(1.35,2.5),(1.7,2.2),(1.9,2.2),(2.,3.3),(2.65,3.3),(2.7,2.6),(3.6,3.1),(4.3,2.9),(4.55,2.8)],
 10:[(0,2.4),(1.5,2.6),(1.9,2.7),(2.4,2.4),(2.7,2.5),(3.3,2.8),(3.9,2.7),(4.4,2.5),(4.9,2.6),(5.2,2.8),(5.35,2.4),(5.38,1.5),(5.6,1.5),(5.65,2.5),(6.1,3.4),(7.,3.7),(7.6,3.4),(8.3,2.9),(8.6,1.9),(8.9,1.6),(9.3,1.5),(9.5,2.1),(10,2.3)],
 13:[(0,1.5),(.2,1.5),(.6,1.6),(1.,2.1),(1.2,2.7),(2.,2.9),(3.,3.1),(3.3,2.7),(3.5,2.8),(3.8,2.8),(4.2,2.7),(4.25,2.1),(4.8,1.6),(4.85,.1)],6:[(0,.65),(.5,.65),(1.3,.95),(1.35,2.8),(2.2,3.),(2.9,3.),(3.2,2.6),(3.3,2.2)]}
POLE={0:[(7.08,7.26,0,3.6)],4:[(.60,.82,.9,3.),(.25,1.05,1.,1.95),(7.52,7.82,1.2,2.8),(7.38,7.98,1.3,2.15)],5:[(7.0,7.3,3.5,4.)],12:[(2.,2.75,.45,1.5),(2.3,2.52,.45,3.5),(1.5,1.7,2.5,3.)],10:[(1.08,1.36,0,2.8),(4.14,4.32,1.3,2.8),(4.02,4.48,1.3,2.15),(5.88,6.06,2.3,3.5),(7.,7.4,3.,3.8),(8.58,8.8,.5,2.)],13:[(0,.28,0,1.6),(2.07,2.28,1.55,3.1),(2.07,2.75,1.6,2.15),(2.42,2.95,2.3,2.8),(2.44,2.6,2.3,3.1)]}
WIRE={0:[(0,1.3),(4.,2.8),(6.8,3.6),(6.8,3.9),(3.5,3.5),(0,2.3)],4:[(0,1.05),(10,1.35),(10,2.35),(0,2.)],5:[(6.9,4.),(10,.6),(10,1.8),(7.,4.)],12:[(1.2,3.2),(2.6,0),(3.8,0),(2.9,1.),(5.,1.9),(5.,2.5),(2.,3.6)],10:[(0,0),(4.6,0),(4.4,1.3),(7.2,3.),(7.2,3.5),(4.1,2.2),(0,1.)]}
def healed(i,im):
    h,w=im.shape[:2]; f=im.astype('f4'); m=np.zeros((h,w),np.uint8)
    if i in WIRE: cv2.fillPoly(m,[np.array([(x*w/10,y*h/10) for x,y in WIRE[i]],np.int32)],1); g=im.max(2); k=cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))).astype(int)-g; t=cv2.dilate(((k>16)&(m>0)).astype(np.uint8),np.ones((5,5),np.uint8)); f=cv2.inpaint(im,t,5,cv2.INPAINT_TELEA).astype('f4')
    for a,b,c,d in POLE.get(i,()):                            # the cloud on either side of it, turned over into it
        x0,x1,y0,y1=int(a*w/10),int(b*w/10),int(c*h/10),int(d*h/10); n=x1-x0; L=f[y0:y1,max(0,x0-n):x0][:,::-1]; Q=f[y0:y1,x1:x1+n][:,::-1]; L=Q if L.shape[1]<n else L; Q=L if Q.shape[1]<n else Q; u=np.linspace(0,1,n)[None,:,None]; u=u*u*(3-2*u); f[y0:y1,x0:x1]=L*(1-u)+Q*u
    return f
x=(np.arange(W)+.5)/W; y=(np.arange(H)+.5)/H; az=(x-.5)*2*np.pi; el=(.5-y)*np.pi; D=np.stack(np.broadcast_arrays(np.sin(az)[None]*np.cos(el)[:,None],np.sin(el)[:,None],-np.cos(az)[None]*np.cos(el)[:,None]),2).astype('f4')
S=np.zeros((H,W,3),'f4'); T=np.full((H,W),1e-6,'f4')
for i,li in LINE.items():
    im=cv2.imread('%s/v%03d.png'%(sys.argv[1],i)); h,w=im.shape[:2]; px,py,pz,p,ya,f=A[i]['at']; fw=np.array([-np.sin(ya)*np.cos(p),np.sin(p),-np.cos(ya)*np.cos(p)]); rt=np.array([np.cos(ya),0,-np.sin(ya)]); up=np.cross(rt,fw); z=D@fw.astype('f4'); t=np.tan(np.radians(f)/2); u=(D@rt.astype('f4'))/np.maximum(z,1e-3)/(t*w/h)*.5+.5; v=.5-(D@up.astype('f4'))/np.maximum(z,1e-3)/t*.5; m=np.zeros((h,w),'f4')
    cv2.fillPoly(m,[np.array([(li[0][0]*w/10,0)]+[(x*w/10,y*h/10) for x,y in li]+[(li[-1][0]*w/10,0)],np.int32)],1.); im=healed(i,im)
    m[:2]=0; m[:,:2]=0; m[:,-2:]=0; k=np.clip(cv2.distanceTransform((m>0).astype(np.uint8),cv2.DIST_L2,5)/(w*.085),0,1); k=k*k*(3-2*k); ok=(z>.05); M=cv2.remap(k.astype('f4'),(u*w).astype('f4'),(v*h).astype('f4'),cv2.INTER_LINEAR,borderValue=0)*ok; C=cv2.remap(im,(u*w).astype('f4'),(v*h).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); M=M**1.5; S+=C*M[...,None]; T+=M
have=np.clip(T/.25,0,1); P=S/T[...,None]
if len(sys.argv)>3: cv2.imwrite(sys.argv[3],np.clip(P*have[...,None],0,255).astype(np.uint8))
# how the evening is coloured by the way one looks: what the paintings show near the ground, smoothed round the circle
row=np.degrees(el); band=(row>4)&(row<26); num=(P*have[...,None])[band].sum(0); den=have[band].sum(0); k=cv2.getGaussianKernel(3073,420)[:,0]; circ=lambda a:np.array([np.convolve(np.r_[a[:,c],a[:,c],a[:,c]],k,'same')[W:2*W] for c in range(a.shape[1])]).T; tone=circ(num)/np.maximum(circ(den[:,None]),1e-3); print('tone',tone[::512].round())
rw=np.clip(row,7,24); up_=np.array([(P*have[...,None])[abs(row-r)<2.2].sum((0,1))/have[abs(row-r)<2.2].sum() for r in range(2,28)]); up_=np.stack([np.convolve(np.pad(up_[:,c],4,mode='edge'),np.ones(9)/9,'valid') for c in range(3)],1); up_/=up_[4:22].mean(0); lift=np.stack([np.interp(rw,np.arange(2,28),up_[:,c]) for c in range(3)],1)*(1-.30*np.clip((row-27)/45,0,1)).astype('f4')[:,None]      # and how it pales and greys with height
T2=(tone[None]*lift[:,None]).astype('f4'); n=[cv2.resize(np.pad(R.random((int(6*1.9**i),int(9*1.9**i))).astype('f4'),((0,0),(0,1)),mode='wrap'),(W,H),interpolation=cv2.INTER_CUBIC)-.5 for i in range(7)]; c=sum(a*.62**i for i,a in enumerate(n)); c/=c.std(); own=T2*(1+.16*np.clip(c,-2,2))[...,None]
have=have.astype('f4'); free=(have**2*np.clip((row-7)/5,0,1)[:,None]).astype('f4'); P0=P/T2; PL=P.copy()                                 # his cloud without its place's own colour, so that it can be laid elsewhere: never straight over itself, always from another side of the sky
for sh,top,sq,low_ in ((W*43//100,25.,0,11),(W*17//100,26.,1,12),(W*71//100,24.,0,10),(W*29//100,26.,1,11),(W*87//100,25.,0,12),(W*59//100,26.,1,10),(W*8//100,26.,1,11)):
    turned=top-np.abs((row-low_)%(2*(top-low_))-(top-low_)); q=np.clip(((.5-np.radians(turned)/np.pi)*H).astype(int),0,H-1); flip=(np.arange(W)[::-1]+sh)%W if sq else (np.arange(W)+sh)%W; C,K=P0[q][:,flip]*T2,free[q][:,flip]; K=cv2.resize(cv2.GaussianBlur(cv2.resize(K,(W//4,H//4)),(0,0),12),(W,H))*K*(row[:,None]>-2)*(1-have); PL=(PL*have[...,None]+C*K[...,None])/np.maximum(have+K,1e-4)[...,None]; have=np.clip(have+K,0,1)
fade=np.clip((row-46)/26,0,1)[:,None,None]; PL=PL*(1-.45*fade); low=np.exp(-np.clip(el,0,2)/.085)[:,None,None]; hz=tone*np.array([.62,.78,.96]); PL=PL*(1-.62*low)+hz[None]*(.62*low)
o=PL*have[...,None]+own*(1-have[...,None]); o=np.clip(o+R.random((H,W,1))-.5,0,255).astype(np.uint8); o[int(H*.53):]=o[int(H*.53)]
# what is left of his wires and a pole's head, in the finished sky: taken out, and the cloud's own grain laid over the place
for li,wi in (([(4764,1222),(4776,1194),(4787,1216)],11),([(5050,1331),(5130,1304),(5182,1281)],11)):
    m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.array(li,np.int32)],False,255,wi); x0,y0=np.array(li).min(0)-60; x1,y1=np.array(li).max(0)+60; b=o[y0:y1,x0:x1]; b=cv2.inpaint(b,m[y0:y1,x0:x1],7,cv2.INPAINT_TELEA); o[y0:y1,x0:x1]=b
# one of his paintings has a join in its own sky: a piece of cloud from beside it is set over the join, its edges drawn into what lies round it
x0,y0,w_,h_=5290,1145,190,150; b=o[y0-10:y0+h_+10,x0+330:x0+330+w_]; b=b[:h_]; m=np.zeros((h_,w_),np.uint8); cv2.ellipse(m,(w_//2,h_//2),(w_//2-6,h_//2-6),0,0,360,255,-1); o=cv2.seamlessClone(b.copy(),o,m,(x0+w_//2,y0+h_//2),cv2.NORMAL_CLONE)
# and a roof's point that stands by itself in the air, once in each height the sky is laid
for y in (56,249,534,728,1012,1206):
    a,b_=max(0,y-50),y+50; b=o[a:b_,2084:2184]; m=np.zeros(b.shape[:2],np.uint8); cv2.ellipse(m,(51,y-a),(17,19),0,0,360,255,-1); b=cv2.inpaint(b,m,7,cv2.INPAINT_TELEA); o[a:b_,2084:2184]=b
cv2.imwrite(sys.argv[2],o)
