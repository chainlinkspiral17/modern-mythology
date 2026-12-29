"""skyfit.py: what is left in the joined sky of treetops and lamps is taken out, and the bare places get cloud from his own sky beside them; its tones as he has them"""
import cv2,numpy as np
from scipy import ndimage as nd
s=cv2.imread('sky_v2.png').astype(np.float32); H,W=2048,4096; row=lambda el:int((90-el)/180*H)
# straight behind (south) the joined sky runs out into the dark: that stretch gets the sky from beside it, turned over, faded in on both sides
x_=(np.arange(W)+.5)/W*360-180; far_=180-np.abs(x_); k_=np.clip((34-far_)/16,0,1); k_=(k_*k_*(3-2*k_))[None,:,None]; to_=np.where(x_<0,-180+34+(34-far_),180-34-(34-far_)); own=s[:,((to_+180)/360*W).astype(int)%W]; m_=np.clip((x_+0)/1,-1,1); s_=(np.clip(far_*np.sign(x_)/20,-1,1)*.5+.5); s_=np.where(far_<20,s_,np.where(x_>0,1,0)); 
A_=s[:,((180-34-(34-np.clip(far_,0,34))+180)/360*W).astype(int)%W]; B_=s[:,((-180+34+(34-np.clip(far_,0,34))+180)/360*W).astype(int)%W]; q_=np.where(x_>0,.5+.5*np.clip(far_/14,0,1),.5-.5*np.clip(far_/14,0,1))[None,:,None]; s=s*(1-k_)+(A_*q_+B_*(1-q_))*k_
def blur(a,k): b=np.concatenate([a[:,-400:],a,a[:,:400]],1); return cv2.GaussianBlur(b,(0,0),k)[:,400:-400]
y0,y1=row(11),row(.3); a=s[y0:y1]
for t_ in range(3):                                     # dark specks: treetops, a lamp's arm
    lo=blur(a,30); t=(a.mean(2)<lo.mean(2)*.88)&(np.arange(y0,y1)[:,None]>row(6.5)); t=cv2.dilate(t.astype(np.uint8),np.ones((13,13))); w=1-t.astype(np.float32); lo=blur(a*w[...,None],26)/np.maximum(blur(w,26),.02)[...,None]; t=cv2.GaussianBlur(t.astype(np.float32),(0,0),4)[...,None]; a=a*(1-t)+lo*t
s[y0:y1]=a
for turn in range(3):
    top,bot=row(24),row(2.0); b=s[top:bot]; lo=blur(b,34); d=b-lo; g=d.mean(2); fine=g-blur(g,5); en=np.sqrt(blur(fine*fine,7))
    bare=(en<1.25)&(np.arange(top,bot)[:,None]<row(3.0)); bare=cv2.morphologyEx(bare.astype(np.uint8),cv2.MORPH_OPEN,np.ones((13,13))); bare=cv2.dilate(bare,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))>0; need=bare.copy(); w=1-cv2.GaussianBlur(bare.astype(np.float32),(0,0),7); print(turn,'bare',bare.mean().round(3))
    even=blur(b*w[...,None],40)/np.maximum(blur(w,40),.03)[...,None]; add=np.zeros_like(d); aw=np.zeros(bare.shape,np.float32)
    for deg in (12,-12,17,-17,23,-23,31,-31,43,-43,57,-57):
        sh=int(deg/360*W); ok=need&~np.roll(bare,sh,1)
        if ok.sum()<200: continue
        k=cv2.GaussianBlur(ok.astype(np.float32),(0,0),9); add+=np.roll(d,sh,1)*k[...,None]; aw+=k; need&=~ok
    k=cv2.GaussianBlur(bare.astype(np.float32),(0,0),9)[...,None]; s[top:bot]=b*(1-k)+(even+add/np.maximum(aw,.6)[...,None]*1.05)*k
def beside(a0,a1,e0,e1,turn,f):                         # a place by compass and height gets the sky from so many degrees along
    m=np.zeros((H,W),np.float32); m[row(e1):row(e0),int((a0/360+.5)*W):int((a1/360+.5)*W)]=1; m=cv2.GaussianBlur(m,(0,0),f)[...,None]; s[:]=s*(1-m)+np.roll(s,-int(turn/360*W),1)*m
beside(-166,-134,-.8,9.,-32,22); beside(-58,-30,-.8,9.,34,22)      # two more suns, low behind the street: there is one sun, and it stands in the east
beside(77.5,89.5,3.5,14.5,14.5,14); beside(26,40,3.,13.5,-15,16)
# the haze over the roofs: the liveliest twenty degrees of it, turned over and over round the street, on its own slow colours
r0,r1=row(8.2),row(.2); b=s[r0:r1].copy(); lo=blur(b,60); d=b-lo; w_=int(7/360*W); c0=int((91.2/360+.5)*W); clip=d[:,c0:c0+w_]; tile=np.concatenate([clip,clip[:,::-1]],1); n_=W//tile.shape[1]+2; tile=np.concatenate([tile]*n_,1)[:,:W]; e=90-(np.arange(r0,r1)+.5)/H*180; k=np.clip((8.2-e)/2.6,0,1)[:,None,None]; k=k*k*(3-2*k); s[r0:r1]=b*(1-k)+(lo+tile*np.clip((e-3.6)/2,0,1)[:,None,None])*k
# overhead: the sky under TOP degrees turned over above it, its clouds kept level and at their own size, never drawn out into rays
TOP=17.5; HOLD=85.; r0=row(TOP); azs=(np.arange(W)+.5)/W*360-180; els=90-(np.arange(r0)+.5)/H*180; q=(els-TOP)%20; src=TOP-np.where(q<10,q,20-q); turn=(azs-HOLD+180)%360-180
def over(HOLD):
    turn=(azs-HOLD+180)%360-180
    mx=(((turn[None]*np.cos(np.radians(els))[:,None]/np.cos(np.radians(TOP))+HOLD)/360+.5)*W%W).astype(np.float32); my=np.repeat(((90-src)/180*H)[:,None],W,1).astype(np.float32); lo=blur(s,60); d=cv2.remap((s-lo).astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); d2=cv2.remap(np.roll(s-lo,-int(27/360*W),1).astype(np.float32),mx,np.repeat(((90-(TOP-10.2+(els-TOP)%20*np.where((els-TOP)%20<10,1,-1)+np.where((els-TOP)%20<10,0,20)-0))/180*H)[:,None],W,1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); k2=np.clip((els-TOP-.6)/4.5,0,1)[:,None,None]; k2=k2*k2*(3-2*k2); d=(d*(1-k2)+d2*k2)/np.sqrt((1-k2)**2+k2**2)      # (a turned-over cloud beside its own mirror shows: along with it comes another part of the sky)
    return d,np.clip((180-np.abs(turn))/60,0,1)[None,:,None]
(da,wa),(db_,wb)=over(HOLD),over(HOLD-180.); wa=wa*wa*(3-2*wa); d=(da*wa+db_*(1-wa))/np.sqrt(wa*wa+(1-wa)**2)
lo=blur(s,60); ring=blur(s[row(TOP):row(TOP-7)],90).mean(0)[None]; up=np.clip((els-TOP)/45,0,1)[:,None,None]; at=lo[r0-1:r0]; new=(at*(1-up)+ring.mean(1,keepdims=True)*np.array([1.0,.88,.80])*up)*(1-.15*up)+d
k=np.clip((els-TOP)/1.5,0,1)[:,None,None]; s[:r0]=s[:r0]*(1-k)+new*k
lum=s.mean(2,keepdims=True); s=lum+(s-lum)*1.10; s=255*(np.clip(s/255,0,1)**1.12)      # his are deeper
cv2.imwrite('street.sky.png',s.clip(0,255).round().astype(np.uint8)); c=s[row(26):row(-1),2048:3800]; cv2.imwrite('look/z.jpg',cv2.resize(c,(2000,int(2000*c.shape[0]/c.shape[1]))))
