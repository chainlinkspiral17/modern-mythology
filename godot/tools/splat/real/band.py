"""band.py: HARMONY CREEK and its painted creek, taken off Andy's painting of the tank (tower, painting 1), unrolled, the catwalk's rail out of it, for the real tank's side: once round is two of these"""
import cv2,numpy as np
A=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../assets/concept/scenes/angles/v6_water_tower/painted/v001.png'
im=cv2.imread(A).astype(np.float32)/255; ox,oy=840,290; W,H=4096,512; th=(np.arange(W)+.5)/W*np.pi-np.pi/2; v=(np.arange(H)+.5)/H
cx,R=475/4.,415/4.; U,V=np.meshgrid(th,v); u=np.clip(U,-1.08,1.08); d=1-np.cos(u); X=(cx+R*np.sin(u)+ox).astype(np.float32); Y=((152+112*d)*(1-V)+(449+74*d)*V)/4.+oy; Y=Y.astype(np.float32)
o=cv2.remap(im,X,Y,cv2.INTER_LANCZOS4)
# the rail: thin pale lines low in the band, filled from above and below
g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY); m=np.zeros((H,W),np.uint8); lo=cv2.medianBlur((g*255).astype(np.uint8),0x3f).astype(np.float32)/255; thin=(np.abs(g-lo)>.045)&(V>.70); y=[(.728,.036),(.822,.030),(.975,.05)]
for c,h in y: m[np.abs(V-c)<h*.5]=1
m[(V>.955)]=1; F=U/np.pi*2000+1000; [m.__setitem__((np.abs(F-x)<w)&(V>.70),1) for x,w in ((553,13),(575,8),(757,12),(963,11),(1175,12),(1342,12),(1422,9),(1465,9),(1390,7))]; s8=(np.clip(o,0,1)*255).astype(np.uint8); fill=cv2.inpaint(cv2.resize(s8,(W//4,H//4),interpolation=cv2.INTER_AREA),cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA); fill=cv2.resize(fill,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; k=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; o=o*(1-k)+fill*k
# even light: what was sunlit at the left edge, dusk elsewhere; white paint reads as white
white=np.median(o[int(H*.03):int(H*.09),1700:2400].reshape(-1,3),0); col=o[int(H*.02):int(H*.10)].mean(0); col=cv2.GaussianBlur(col[None],(0,0),60)[0]; o=o/np.maximum(col,.1)[None]*.86
sharp=o-cv2.GaussianBlur(o,(0,0),7); o=o+sharp*.9
e=np.clip((1.06-np.abs(U))/.06,0,1)[...,None]; plain=np.full_like(o,.86); o=o*e+plain*(1-e)
r=np.random.default_rng(4); n=cv2.GaussianBlur(r.random((H,W)).astype(np.float32),(0,0),2.2); n=(n-n.mean())/n.std(); run=cv2.GaussianBlur(r.random((1,W)).astype(np.float32),(0,0),9)[0]; run=np.clip((run-run.mean())/run.std()-.7,0,3)/3; streak=run[None]*np.clip(1-V*1.1,0,1)
o=o*(1+n[...,None]*.012); o=o*(1-streak[...,None]*np.array([.52,.34,.16])*.8)               # rust that runs down from the top seam, as on his other view of it
for a in np.linspace(0,W,13)[:-1]: x=int(a); o[:,max(x-2,0):x+2]*=.88
o[:5]*=.7; o[-5:]*=.7
cv2.imwrite('real_band.png',(np.clip(o,0,1)*255).round().astype(np.uint8)); cv2.imwrite('look/z.jpg',cv2.resize((np.clip(o,0,1)*255).astype(np.uint8),(2000,500)))
