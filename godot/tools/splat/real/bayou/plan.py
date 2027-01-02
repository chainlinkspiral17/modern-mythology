"""plan.py (bayou): no drives; boxes where no grass comes up (x0,x1,z0,z1): the house, its deck, the steps, the dock's foot"""
import numpy as np
HOMES={}; GAR,DRIVE=1.45,1.56
FLOORS=[(-4.6,6.2,-3.2,.06),(-2.25,1.10,.0,1.75),(-.95,.35,1.6,2.9),(-.15,1.35,9.3,14.)]
def free(p,m=0.):
    k=np.ones(len(p),bool); p=np.asarray(p)
    for a,b,c,d in FLOORS: k&=~((p[:,0]>a)&(p[:,0]<b)&(p[:,-1]>c)&(p[:,-1]<d))
    return k
def inn(n,p): return np.asarray(p,float)
out=inn
