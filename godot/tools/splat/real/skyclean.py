import cv2,numpy as np
s=cv2.imread('sky.png').astype(np.float32); H=2048; y0,y1=int((90-9)/180*H),int((90-.5)/180*H)
for turn in range(2):
    a=s[y0:y1]; w=np.ones(a.shape[:2],np.float32); lo=cv2.GaussianBlur(a,(0,0),30); t=(a.mean(2)<lo.mean(2)*.86); t=cv2.dilate(t.astype(np.uint8),np.ones((11,11))); w=1-t.astype(np.float32); lo=cv2.GaussianBlur(a*w[...,None],(0,0),26)/np.maximum(cv2.GaussianBlur(w,(0,0),26),.02)[...,None]; t=cv2.GaussianBlur(t.astype(np.float32),(0,0),3)[...,None]; s[y0:y1]=a*(1-t)+lo*t
yy=int((90-4.6)/180*H); y2=int(90/180*H); a=s[yy-60:y2]; b=cv2.GaussianBlur(a,(0,0),18); k=np.clip((np.arange(len(a))-30)/60,0,1)[:,None,None]; s[yy-60:y2]=a*(1-k)+b*k
# its tone, by height, as his picture of this very street has it
z=np.load('look/skies.npz'); o,m=z['o18'].astype(np.float32),z['m18']; h=o.shape[0]; el=90-(np.arange(H)+.5)/H*180; prof=np.zeros((H,3)); ok=np.zeros(H,bool)   # v018
for y in range(h):
    if m[y].sum()>150: prof[y]=o[y][m[y]].mean(0); ok[y]=True
yy_=np.where(ok)[0]; prof=np.stack([np.interp(np.arange(H),yy_,prof[yy_,j]) for j in range(3)],1); from scipy.ndimage import gaussian_filter1d as g1; prof=g1(prof,12,axis=0); a0,a1=int((58/360+.5)*4096),int((142/360+.5)*4096); mine=g1(s[:,a0:a1].mean(1),12,axis=0); r=np.clip(prof/np.maximum(mine,4),.4,2.2); az=((np.arange(4096)+.5)/4096-.5)*360; w=np.exp(-(np.maximum(abs(az-100)-30,0)/28.)**2)*.85+.10; w=w[None,:,None]*np.clip((el+2)/3,0,1)[:,None,None]; s=s*(1-w)+s*r[:,None]*w
s=s.clip(0,255).astype(np.uint8); cv2.imwrite('street.sky.png',s); cv2.imwrite('look/skyc.jpg',s[560:1040,2300:4000])
