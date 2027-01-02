"""python rags.py NAME..: bits of the old arm left on the body's own mesh below the armpit: they fly off with the arm as a scrap"""
from where import *
import sys; sys.path.insert(0,'.'); from fit import *; import numpy as np, glob
for n in sys.argv[1:] or sorted(f.split('/')[-1][:-9] for f in glob.glob('out/*_live.glb')):
    b=Body('out/%s_live.glb'%n); P=b.P/(b.tall/1.9); W=b.W; nm=b.g.names; ar=[j for m,j in b.g.id.items() if m.startswith(('arm','fore','hand','fing','thumb','twist','elb','delt')) and j<W.shape[1]]
    w=W[:,ar].sum(1); F=b.F; c=P[F].mean(1); z=(w[F].max(1)>.3)&(c[:,1]<1.34)&(c[:,1]>.5)
    if z.any(): print(n,'faces',z.sum(),[('L' if s>0 else 'R',(z&(s*c[:,0]>0)).sum(),c[z&(s*c[:,0]>0)].min(0).round(2).tolist(),c[z&(s*c[:,0]>0)].max(0).round(2).tolist()) for s in(1,-1) if (z&(s*c[:,0]>0)).any()])
    else: print(n,'none')
