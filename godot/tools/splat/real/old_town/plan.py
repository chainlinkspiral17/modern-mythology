"""plan.py (Graustark's old town): no drives of its own; boxes where no grass comes up (x0,x1,z0,z1)"""
import numpy as np,os
HOMES={}; GAR,DRIVE=1.45,1.56
FLOORS={'st_jude':[(-8.9,8.9,-38.6,-9.4),(-3.6,3.6,-9.6,-2.3),(-21.5,-12.4,-24.4,-15.0)],'armory_park':[(-44,-16.5,-15.3,19.8),(4.7,11.3,-13.3,-5.8)]}.get(os.environ.get('LOT',''),[])
def free(p,m=0.):
    k=np.ones(len(p),bool); p=np.asarray(p)
    for a,b,c,d in FLOORS: k&=~((p[:,0]>a)&(p[:,0]<b)&(p[:,-1]>c)&(p[:,-1]<d))
    return k
def inn(n,p): return np.asarray(p,float)
out=inn
