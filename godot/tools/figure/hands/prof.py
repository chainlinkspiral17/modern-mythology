"""prof.py NAME y0 y1: how far out the trunk goes on both sides, by height and depth, in the body before (src) and the new one"""
from where import *
import sys; sys.path.insert(0,'.'); from fit import *; import numpy as np, solid_body as sb
n,y0,y1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); b=Body('out/%s_live.glb'%n); P=b.P/(b.tall/1.9); nm=list(b.g.names); A=[i for i,q in enumerate(nm) if q.startswith(('arm','fore','hand','fing','thumb','twist','elb','delt'))]; A=[i for i in A if i<b.W.shape[1]]; w=b.W[:,A].sum(1); print('arm points',int((w>.5).sum()))
for y in np.arange(y0,y1,.015):
    q=(np.abs(P[:,1]-y)<.0075)&(w<.05); print(round(float(y),3),*['%5.3f/%5.3f'%(P[q&(np.abs(P[:,2]-z)<.0125)&(P[:,0]>0),0].max(initial=0),-P[q&(np.abs(P[:,2]-z)<.0125)&(P[:,0]<0),0].min(initial=0)) for z in np.arange(-.10,.11,.025)])
