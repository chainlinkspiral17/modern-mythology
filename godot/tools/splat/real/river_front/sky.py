"""sky.py DIR OUT.png: the night over the riverfront, all round, out of Andy's own paintings of it (DIR/vNNN.png, angles of v5_riverfront): each gives the piece of sky that stands free in it, one melts into the next; over them, where no painting looks, more of the same cloud.
It is a sky, infinitely far: nothing that stands on the ground is taken from a picture."""
import sys,json,os,numpy as np,cv2
W,H=4096,2048; here=os.path.dirname(os.path.abspath(__file__)); A=json.load(open(os.path.join(here,'../../plans/v5_riverfront.json')))['angles']; R=np.random.default_rng(5)
# the free sky of each: boxes of the picture (left, top, right, bottom)
FREE={0:[(0,0,.58,.17),(0,0,.33,.34)],4:[(0,0,1,.22)],5:[(.52,0,1,.32)],6:[(.60,0,.86,.29)],7:[(0,0,.72,.27)],8:[(.15,0,1,.21),(.52,0,1,.29)],13:[(.42,0,.74,.30)],2:[(.74,0,1,.27)],3:[(0,0,.33,.36)]}
x=(np.arange(W)+.5)/W; y=(np.arange(H)+.5)/H; az=(x-.5)*2*np.pi; el=(.5-y)*np.pi; D=np.stack(np.broadcast_arrays(np.sin(az)[None]*np.cos(el)[:,None],np.sin(el)[:,None],-np.cos(az)[None]*np.cos(el)[:,None]),2).astype('f4')
S=np.zeros((H,W,3),'f4'); T=np.full((H,W),1e-6,'f4')
for i,boxes in FREE.items():
    im=cv2.imread('%s/v%03d.png'%(sys.argv[1],i)); h,w=im.shape[:2]; px,py,pz,p,ya,f=A[i]['at']; fw=np.array([-np.sin(ya)*np.cos(p),np.sin(p),-np.cos(ya)*np.cos(p)]); rt=np.array([np.cos(ya),0,-np.sin(ya)]); up=np.cross(rt,fw); z=D@fw.astype('f4'); t=np.tan(np.radians(f)/2); u=(D@rt.astype('f4'))/np.maximum(z,1e-3)/(t*w/h)*.5+.5; v=.5-(D@up.astype('f4'))/np.maximum(z,1e-3)/t*.5; m=np.zeros((h,w),'f4')
    for a,b,c,d in boxes: m[int(b*h):int(d*h),int(a*w):int(c*w)]=1
    m=np.pad(m,40)[40:-40,40:-40]; m[:2]=0; m[:,:2]=0; m[:,-2:]=0; k=np.clip(cv2.distanceTransform((m>0).astype(np.uint8),cv2.DIST_L2,5)/(w*.085),0,1); k=k*k*(3-2*k); ok=(z>.05); M=cv2.remap(k.astype('f4'),(u*w).astype('f4'),(v*h).astype('f4'),cv2.INTER_LINEAR,borderValue=0)*ok; C=cv2.remap(im.astype('f4'),(u*w).astype('f4'),(v*h).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); M=M**1.5; S+=C*M[...,None]; T+=M
# more of the same cloud: the painted band turned over above itself, softer the higher; toward the horizon the town's own glow
have=np.clip(T/.25,0,1); P=S/T[...,None]; n=[cv2.resize(np.pad(R.random((int(6*1.9**i),int(9*1.9**i))).astype('f4'),((0,0),(0,1)),mode='wrap'),(W,H),interpolation=cv2.INTER_CUBIC)-.5 for i in range(7)]; c=sum(a*.62**i for i,a in enumerate(n)); c/=c.std()
e=np.clip(el/(np.pi/2),0,1)[:,None,None]; base=np.array([27,21,19],'f4')*(1-e)+np.array([20,14,12],'f4')*e; cl=np.clip(.5+.42*c,0,1)[...,None]; own=base*(1.35-.85*cl)
low=np.exp(-np.clip(el,0,2)/.085)[:,None,None]; own=own*(1-.75*low)+np.array([28,31,46],'f4')*(.75*low)*(1+.10*c[...,None])
mo=D@np.array([np.sin(1.50)*np.cos(.37),np.sin(.37),-np.cos(1.50)*np.cos(.37)],'f4'); free=have*np.clip((np.degrees(np.arccos(np.clip(mo,-1,1)))-17)/8,0,1)*np.clip((np.degrees(el)-13)/5,0,1)[:,None]; P0=P.copy()      # the moon stands there once
for sh,top,sq in ((0,27.,0),(W//3,27.,1),(W*5//8,26.,1),(W//5,25.,0),(W//2,27.,1),(W*4//5,27.,0)):      # where nobody painted: his cloud again, turned over above itself or from another side
    row=np.degrees(el); turned=np.where(row>top,2*top-row,row); turned=np.where(turned<14,28-turned,turned); turned=np.where(turned>top,2*top-turned,turned); q=np.clip(((.5-np.radians(turned)/np.pi)*H).astype(int),0,H-1); flip=(np.arange(W)[::-1]+sh)%W if sq else (np.arange(W)+sh)%W; C,K=P0[q][:,flip],free[q][:,flip]; K=cv2.GaussianBlur(K,(0,0),40)*K*(row[:,None]>-2)*(1-have); P=(P*have[...,None]+C*K[...,None])/np.maximum(have+K,1e-4)[...,None]; have=np.clip(have+K,0,1)
fade=np.clip((np.degrees(el)-48)/24,0,1)[:,None,None]; P=P*(1-.55*fade); haze_=.80*np.exp(-np.clip(el,0,2)/.070)[:,None,None]; P=P*(1-haze_)+np.array([24,26,38],'f4')*haze_
o=P*have[...,None]+own*(1-have[...,None]); o=np.clip(o+R.random((H,W,1))-.5,0,255).astype(np.uint8); o[int(H*.53):]=o[int(H*.53)]; cv2.imwrite(sys.argv[2],o)
