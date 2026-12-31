import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,sys
C=json.load(open(DIN+'/cams.json')); W,H=2048,1152
def basis(c):
    pt,yw,r=c[3],c[4],c[6]; fw=np.array([-np.sin(yw)*np.cos(pt),np.sin(pt),-np.cos(yw)*np.cos(pt)]); s=np.array([np.cos(yw),0,-np.sin(yw)]); u=np.cross(s,fw); return np.array(c[:3],float),np.stack([s,u,-fw],1),H/2/np.tan(np.radians(c[5])/2)
def proj(k,X): o,R,f=basis(C[k]); q=(np.asarray(X,float)-o)@R; return W/2+f*q[...,0]/-q[...,2],H/2-f*q[...,1]/-q[...,2],-q[...,2]
SRC={k:cv2.imread(DIN+'/in_%s.png'%k).astype(np.float32) for k in C}
def line(im,k,a,b,c,t=None):
    P=np.linspace(a,b,80); u,v,z=proj(k,P)
    for i in range(79):
        if min(z[i],z[i+1])>.1 and max(abs(u[i]),abs(v[i]),abs(u[i+1]),abs(v[i+1]))<9000: cv2.line(im,(int(u[i]),int(v[i])),(int(u[i+1]),int(v[i+1])),c,1,cv2.LINE_AA)
    if t:
        for i in (4,40,75):
            if z[i]>.2 and 0<u[i]<W and 0<v[i]<H: cv2.putText(im,t,(int(u[i]),int(v[i])),0,.6,c,1,cv2.LINE_AA)
def draw(k):
    im=np.clip((SRC[k]/255)**.55*280,0,255).astype(np.uint8)
    for x in range(-15,-8): line(im,k,(x,0,1),(x,0,6),(255,255,0),'x%d'%x); [line(im,k,(x,0,z),(x,3,z),(160,60,160),'%d'%x) for z in (1,6)]
    for z in range(1,7): line(im,k,(-15,0,z),(-9,0,z),(0,255,255),'z%d'%z); [line(im,k,(x,0,z),(x,3,z),(0,160,0),'%d'%z) for x in (-15,-9)]
    for y in (1,2,3):
        for z in (1,6): line(im,k,(-15,y,z),(-9,y,z),(255,120,255),'y%d'%y)
        for x in (-15,-9): line(im,k,(x,y,1),(x,y,6),(0,255,0),'y%d'%y)
    return im
if __name__=='__main__': cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack([cv2.resize(draw(k),(980,551),interpolation=cv2.INTER_AREA) for k in r]) for r in (('high','back'),('bar','t14'),('door','stand'))]),[1,90])
