"""skyfit_gal.py: overhead, Gallatin's sky is the sky under TOP degrees turned over above it, as over Meadowlark; its tones as he has them"""
import cv2,numpy as np
s=cv2.imread('sky_v2.png').astype(np.float32); H,W=2048,4096; row=lambda el:int((90-el)/180*H)
def blur(a,k): b=np.concatenate([a[:,-400:],a,a[:,:400]],1); return cv2.GaussianBlur(b,(0,0),k)[:,400:-400]
# overhead: the sky under TOP degrees turned over above it, its clouds kept level and at their own size, never drawn out into rays
y0,y1=row(20),row(-1); a=s[y0:y1].copy()
for t_ in range(2):                                     # what is left of wires, birds of leaves and masts goes; the sky beside it closes over
    lo=blur(a,26); d_=np.abs(a.mean(2)-lo.mean(2)); t=(a.mean(2)<lo.mean(2)*.80)&(a[...,2]-a[...,0]<70); t=cv2.dilate(t.astype(np.uint8),np.ones((9,9))); w=1-t.astype(np.float32); lo=blur(a*w[...,None],16)/np.maximum(blur(w,16),.02)[...,None]; t=cv2.GaussianBlur(t.astype(np.float32),(0,0),3)[...,None]; a=a*(1-t)+lo*t
s[y0:y1]=a
r0,r1=row(9),row(-1); b=s[r0:r1]; f=lambda q,k: cv2.GaussianBlur(np.concatenate([q[:,-1200:],q,q[:,:1200]],1),(0,0),sigmaX=k,sigmaY=5)[:,1200:-1200]; e=90-(np.arange(r0,r1)+.5)/H*180; k=np.clip((9-e)/4,0,1)[:,None,None]; k=k*k*(3-2*k); low=blur(b,40); s[r0:r1]=b+(f(low,170)-low)*k     # near the ground one colour runs into the next without a step
def beside(a0,a1,e0,e1,turn,f):                         # a place by compass and height gets the sky from so many degrees along
    m=np.zeros((H,W),np.float32); m[row(e1):row(e0),int((a0/360+.5)*W):int((a1/360+.5)*W)]=1; m=cv2.GaussianBlur(m,(0,0),f)[...,None]; s[:]=s*(1-m)+np.roll(s,-int(turn/360*W),1)*m
beside(100,109,-.5,15,12,14)
r0,r1=row(26),row(-1); low=blur(s[r0:r1],55); s[r0:r1]+=(f(low,130)-low)*np.clip((26-(90-(np.arange(r0,r1)+.5)/H*180))/8,0,1)[:,None,None]*.8      # one painting's colour runs into the next
TOP=24.; HOLD=180.; r0=row(TOP); azs=(np.arange(W)+.5)/W*360-180; els=90-(np.arange(r0)+.5)/H*180; q=(els-TOP)%20; src=TOP-np.where(q<10,q,20-q); turn=(azs-HOLD+180)%360-180
def over(HOLD):
    turn=(azs-HOLD+180)%360-180
    mx=(((turn[None]*np.cos(np.radians(els))[:,None]/np.cos(np.radians(TOP))+HOLD)/360+.5)*W%W).astype(np.float32); my=np.repeat(((90-src)/180*H)[:,None],W,1).astype(np.float32); lo=blur(s,60); d=cv2.remap((s-lo).astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); d2=cv2.remap(np.roll(s-lo,-int(27/360*W),1).astype(np.float32),mx,np.repeat(((90-(TOP-10.2+(els-TOP)%20*np.where((els-TOP)%20<10,1,-1)+np.where((els-TOP)%20<10,0,20)-0))/180*H)[:,None],W,1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); k2=np.clip((els-TOP-.6)/4.5,0,1)[:,None,None]; k2=k2*k2*(3-2*k2); d=(d*(1-k2)+d2*k2)/np.sqrt((1-k2)**2+k2**2)      # (a turned-over cloud beside its own mirror shows: along with it comes another part of the sky)
    return d,np.clip((180-np.abs(turn))/60,0,1)[None,:,None]
(da,wa),(db_,wb)=over(HOLD),over(HOLD-180.); wa=wa*wa*(3-2*wa); d=(da*wa+db_*(1-wa))/np.sqrt(wa*wa+(1-wa)**2)
lo=blur(s,60); ring=blur(s[row(TOP):row(TOP-7)],90).mean(0)[None]; up=np.clip((els-TOP)/45,0,1)[:,None,None]; at=lo[r0-1:r0]; new=(at*(1-up)+ring.mean(1,keepdims=True)*np.array([1.0,.88,.80])*up)*(1-.15*up)+d
k=np.clip((els-TOP)/1.5,0,1)[:,None,None]; s[:r0]=s[:r0]*(1-k)+new*k
lum=s.mean(2,keepdims=True); s=lum+(s-lum)*1.10; s=255*(np.clip(s/255,0,1)**1.12)      # his are deeper
cv2.imwrite('gallatin.sky.png',s.clip(0,255).round().astype(np.uint8)); cv2.imwrite('sky.png',s.clip(0,255).round().astype(np.uint8)); cv2.imwrite('look/z.jpg',cv2.resize(s[200:row(-1)],(2000,int(2000*(row(-1)-200)/W))))
