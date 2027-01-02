"""jn.py: Andy's ten painted angles of Frasier's warehouse, each seen from where it was taken (tools/splat/plans/magician_cathedral.json), and flat pieces out of them. Metres of the stage: the model city's table at the middle, the bench at z 3, north -z."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json
WAR=WORK+'/ware'; C={i:[*a['at'][:3]]+list(a['at'][3:]) for i,a in enumerate(json.load(open(G+'tools/splat/plans/magician_cathedral.json'))['angles'])}; W,H=2048,1152; _S={}
def src(k):
    if k not in _S: _S[k]=cv2.imread(WAR+'/in/v%03d.png'%k).astype(np.float32)
    return _S[k]
def basis(c):
    pt,yw=c[3],c[4]; fw=np.array([-np.sin(yw)*np.cos(pt),np.sin(pt),-np.cos(yw)*np.cos(pt)]); s=np.array([np.cos(yw),0,-np.sin(yw)]); u=np.cross(s,fw); return np.array(c[:3],float),np.stack([s,u,-fw],1),H/2/np.tan(np.radians(c[5])/2)
def proj(k,X): o,R,f=basis(C[k]); q=(np.asarray(X,float)-o)@R; return W/2+f*q[...,0]/-q[...,2],H/2-f*q[...,1]/-q[...,2],-q[...,2]
def plane(k,ax,at,u0,u1,v0,v1,S):
    """a plane straight on. ax 0: x fixed, u z, v y; 1: y fixed, u x, v z; 2: z fixed, u x, v y. The first row is v1 for a wall (its top), v0 for a floor; u0 may be the greater"""
    w,h=int(round(abs(u1-u0)*S)),int(round(abs(v1-v0)*S)); U,V=np.meshgrid(u0+(np.arange(w)+.5)/w*(u1-u0),v0+(np.arange(h)+.5)/h*(v1-v0)); V=V if ax==1 else V[::-1]; P=np.zeros((h,w,3)); P[...,ax]=at; a,b={0:(2,1),1:(0,2),2:(0,1)}[ax]; P[...,a],P[...,b]=U,V
    x,y,z=proj(k,P); return cv2.remap(src(k),x.astype('f'),y.astype('f'),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT),(z>.05)&(x>2)&(x<W-3)&(y>2)&(y<H-3)
def quad(k,pts,w,h):
    """four corners in the view as it is shown (2000 wide, but 0, 6 and 7 in full), clockwise from upper left"""
    M=cv2.getPerspectiveTransform((np.array(pts,'f')*(1. if k in (0,6,7) else W/2000)).astype('f'),np.array([[0,0],[w,0],[w,h],[0,h]],'f')); return cv2.warpPerspective(src(k),M,(w,h),flags=cv2.INTER_LANCZOS4)
