"""plan.py (Graustark's old town): no drives of its own; boxes where no grass comes up (x0,x1,z0,z1)"""
import numpy as np,os
HOMES={}; GAR,DRIVE=1.45,1.56
FLOORS={'st_jude':[(-8.9,8.9,-38.6,-9.4),(-3.6,3.6,-9.6,-2.3),(-21.5,-12.4,-24.4,-15.0)],'roberts_street':[(-5.8,5.8,-7.5,.3),(2.9,7.,-12.4,-7.2),(-3.1,3.1,.1,3.7),(-3.3,2.7,-11.8,-8.3),(-2.5,-1.9,3.7,5.0),(-1.9,-1.3,3.5,5.4),(-1.3,.4,3.5,5.7),(.4,1.0,3.5,6.0),(1.0,1.6,3.5,6.35),(1.6,5.75,3.45,6.6),(6.7,9.6,-14.9,-11.5),(3.,4.7,-14.,-12.)],'armory_park':[(-44,-16.5,-15.3,19.8),(4.7,11.3,-13.3,-5.8)]}.get(os.environ.get('LOT',''),[])
def free(p,m=0.):
    k=np.ones(len(p),bool); p=np.asarray(p)
    for a,b,c,d in FLOORS: k&=~((p[:,0]>a)&(p[:,0]<b)&(p[:,-1]>c)&(p[:,-1]<d))
    return k
def inn(n,p): return np.asarray(p,float)
out=inn
