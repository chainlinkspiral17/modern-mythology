import numpy as np,cv2,json,sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from where import *; F=json.load(open(HERE+'/fit.json')); W,H=2048,1152
def basis(c):
    pt,yw,r=c[3],c[4],c[6] if len(c)>6 else 0; fw=np.array([-np.sin(yw)*np.cos(pt),np.sin(pt),-np.cos(yw)*np.cos(pt)]); s=np.array([np.cos(yw),0,-np.sin(yw)]); u=np.cross(s,fw); cr,sr=np.cos(r),np.sin(r); return np.array(c[:3],float),np.stack([s*cr+u*sr,u*cr-s*sr,-fw],1),H/2/np.tan(np.radians(c[5])/2)
def proj(k,X): o,R,f=basis(F[str(k)]); q=(np.asarray(X,float)-o)@R; return W/2+f*q[...,0]/-q[...,2],H/2-f*q[...,1]/-q[...,2],-q[...,2]
def ray(k,u,v): o,R,f=basis(F[str(k)]); d=R@np.array([(u-W/2)/f,(H/2-v)/f,-1.]); return o,d
def on(k,u,v,ax,at): o,d=ray(k,u,v); t=(at-o[ax])/d[ax]; return np.round(o+d*t,3)
def pic(k,g=.55): i=cv2.imread(CH2+'/in/back/v%03d.png'%k); return np.clip((i/255.)**g*255*1.1,0,255).astype(np.uint8)
def line(im,k,a,b,c,t=None):
    P=np.linspace(a,b,80); u,v,z=proj(k,P); 
    for i in range(79):
        if z[i]>.1 and z[i+1]>.1 and max(abs(u[i]),abs(v[i]),abs(u[i+1]),abs(v[i+1]))<9000: cv2.line(im,(int(u[i]),int(v[i])),(int(u[i+1]),int(v[i+1])),c,1,cv2.LINE_AA)
    if t:
        for i in (4,40,75):
            if z[i]>.2 and 0<u[i]<W and 0<v[i]<H: cv2.putText(im,t,(int(u[i]),int(v[i])),0,.55,c,1,cv2.LINE_AA)
def draw(k,w=1600):
    im=pic(k)
    for g in np.arange(-2.5,5.01,.5): line(im,k,(g,0,-3),(g,0,-.1),(255,255,0),'x%.1f'%g)
    for g in np.arange(-3,.01,.5): line(im,k,(-2.45,0,g),(4.9,0,g),(0,255,255),'z%.1f'%g)
    for x,zz in((-2.45,(-3,-.1)),(1.45,(-3,-2)),(1.45,(-1,-.1)),(4.9,(-3,-.1))):
        for y in(1,2,2.65): line(im,k,(x,y,zz[0]),(x,y,zz[1]),(0,255,0),'y%.1f'%y)
        for z in np.arange(-3,.01,.5):
            if zz[0]<=z<=zz[1]+.1: line(im,k,(x,0,z),(x,2.65,z),(0,160,0),None)
    for z in(-2.95,-.1):
        for y in(1,2,2.65): line(im,k,(-2.45,y,z),(4.9,y,z),(255,120,255),'y%.1f'%y)
        for x in np.arange(-2.,5,.5): line(im,k,(x,0,z),(x,2.65,z),(160,60,160),None)
    return cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    for k in map(int,sys.argv[1:]): cv2.imwrite('/tmp/g%d.jpg'%k,draw(k))
