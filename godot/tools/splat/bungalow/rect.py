"""flat pieces out of the paintings: a plane of the room, seen straight on, at so many pixels a metre"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,numpy as np,cv2; sys.path.insert(0,CH2)
from grid import proj,F,W,H,basis
SRC={k:cv2.imread(CH2+'/in/back/v%03d.png'%k).astype(np.float32) for k in range(8)}
def plane(k,ax,at,u0,u1,v0,v1,S):
    """ax 0: x fixed, u is z, v is y; 1: y fixed, u is x, v is z; 2: z fixed, u is x, v is y. first row is v1 (top) for walls, v0 for floors"""
    w,h=int(round(abs(u1-u0)*S)),int(round(abs(v1-v0)*S)); U,V=np.meshgrid(u0+(np.arange(w)+.5)/w*(u1-u0),v0+(np.arange(h)+.5)/h*(v1-v0))
    if ax!=1: V=V[::-1]
    P=np.zeros((h,w,3)); P[...,ax]=at
    if ax==0: P[...,2],P[...,1]=U,V
    elif ax==1: P[...,0],P[...,2]=U,V
    else: P[...,0],P[...,1]=U,V
    x,y,z=proj(k,P); return cv2.remap(SRC[k],x.astype('f'),y.astype('f'),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT),(z>.05)&(x>2)&(x<W-3)&(y>2)&(y<H-3)
def quad(k,pts,w,h):
    """four corners in the 1600-wide picture, clockwise from upper left"""
    M=cv2.getPerspectiveTransform((np.array(pts,'f')*W/1600).astype('f'),np.array([[0,0],[w,0],[w,h],[0,h]],'f')); return cv2.warpPerspective(SRC[k],M,(w,h),flags=cv2.INTER_LANCZOS4)
def show(im,g=.55): return np.clip((np.clip(im,0,255)/255.)**g*280,0,255).astype(np.uint8)
