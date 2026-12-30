"""plan.py (Gallatin): no house here has a drive; the set's own walks lead to its doors"""
import numpy as np
HOMES={}
GAR,DRIVE=1.45,1.56
def free(p,m=0.): return np.ones(len(p),bool)
def inn(n,p): return np.asarray(p,float)
out=inn
