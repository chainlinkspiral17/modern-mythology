"""ground.py: how high the ground of some named pieces stands under given places (x, z), and where a line from a house first meets them"""
import numpy as np
def height(T,p):                                        # T: triangles that look up; p: (x,z)
    r=np.full(len(p),-9.); lo,hi=p.min(0),p.max(0); T=T[(T[...,0].max(1)>=lo[0])&(T[...,0].min(1)<=hi[0])&(T[...,2].max(1)>=lo[1])&(T[...,2].min(1)<=hi[1])]
    for q in T:
        a,b,c=q[:,[0,2]]; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-10: continue
        u=((p[:,0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(p[:,1]-a[1]))/d; v=((b[0]-a[0])*(p[:,1]-a[1])-(p[:,0]-a[0])*(b[1]-a[1]))/d; k=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1+1e-5); r[k]=np.maximum(r[k],(q[0,1]+u*(q[1,1]-q[0,1])+v*(q[2,1]-q[0,1]))[k])
    return r
