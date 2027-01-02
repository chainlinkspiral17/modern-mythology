"""plan.py (Gallatin): no house here has a drive; the set's own walks lead to its doors"""
import numpy as np
HOMES={}
GAR,DRIVE=1.45,1.56
import os
FLOORS={'gas_go':[(-6.6,7.2,-15.4,.35),(9.5,24.2,1.6,7.0)],'cosmic_comics':[(-5.5,5.5,-22.,.35)],'kwik_stop':[(-6.3,11.2,-9.4,.35)],'pit_stop':[(-5.9,5.9,-11.3,.3)],'bindery':[(-14.4,14.4,-9.1,.3),(-2.4,2.4,-11.5,.3)]}.get(os.environ.get('LOT',''),[])      # no grass comes up through a shop's floor
def free(p,m=0.):
    k=np.ones(len(p),bool); p=np.asarray(p)
    for a,b,c,d in FLOORS: k&=~((p[:,0]>a)&(p[:,0]<b)&(p[:,-1]>c)&(p[:,-1]<d))
    return k
def inn(n,p): return np.asarray(p,float)
out=inn
