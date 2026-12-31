import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,sys
C=json.load(open(OFF+'/cams.json')); W,H=2048,1152
def basis(c):
    pt,yw,r=c[3],c[4],c[6]; fw=np.array([-np.sin(yw)*np.cos(pt),np.sin(pt),-np.cos(yw)*np.cos(pt)]); s=np.array([np.cos(yw),0,-np.sin(yw)]); u=np.cross(s,fw); return np.array(c[:3],float),np.stack([s,u,-fw],1),H/2/np.tan(np.radians(c[5])/2)
def proj(k,X): o,R,f=basis(C[k]); q=(np.asarray(X,float)-o)@R; return W/2+f*q[...,0]/-q[...,2],H/2-f*q[...,1]/-q[...,2],-q[...,2]
SRC={k:cv2.imread(OFF+'/in/%s.png'%k).astype(np.float32) for k in C}
def line(im,k,a,b,c,t=None):
    P=np.linspace(a,b,80); u,v,z=proj(k,P)
RM={k:v.get('room') for k,v in json.load(open(G+'tools/splat/rooms/v5_dante_office.json'))['pictures'].items()}
def plane(k,ax,at,u0,u1,v0,v1,S):
    """a plane of the painting's own room seen straight on. ax 0: x fixed, u z, v y; 1: y fixed, u x, v z; 2: z fixed, u x, v y"""
    w,h=int(abs(u1-u0)*S),int(abs(v1-v0)*S); U,V=np.meshgrid(u0+(np.arange(w)+.5)/w*(u1-u0),v0+(np.arange(h)+.5)/h*(v1-v0)); P=np.zeros((h,w,3)); P[...,ax]=at; a,b={0:(2,1),1:(0,2),2:(0,1)}[ax]; P[...,a],P[...,b]=U,V
    x,y,z=proj(k,P); return cv2.remap(SRC[k],x.astype('f'),y.astype('f'),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT),(z>.05)&(x>2)&(x<W-3)&(y>2)&(y<H-3)
def quad(k,pts,w,h):
    """four corners in the 2000-wide view, clockwise from upper left"""
    M=cv2.getPerspectiveTransform((np.array(pts,'f')*W/2000).astype('f'),np.array([[0,0],[w,0],[w,h],[0,h]],'f')); return cv2.warpPerspective(SRC[k],M,(w,h),flags=cv2.INTER_LANCZOS4)
