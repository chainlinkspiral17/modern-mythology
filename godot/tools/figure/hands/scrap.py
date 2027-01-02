"""python scrap.py NAME..: points on the trunk that are pulled by other bones than the cloth round them (a scrap that springs out when somebody sits)"""
from where import *
import sys; sys.path.insert(0,'.'); from fit import *; import numpy as np; from scipy.spatial import cKDTree
for n in sys.argv[1:]:
    b=Body(n if '/' in n else 'out/%s_live.glb'%n); P=b.P/(b.tall/1.9); nm=b.g.names; W=b.W
    q=np.where((P[:,1]>.98)&(P[:,1]<1.42)&(np.abs(P[:,0])<.26)&(b.kind!=sb.HAIR))[0]; arm=[j for m,j in b.g.id.items() if m.startswith(('fore','hand','fing','thumb','twist','elb')) and j<W.shape[1]]; q=q[W[q][:,arm].sum(1)<.3]
    d,i=cKDTree(P[q]).query(P[q],k=40); m=np.median(W[q][i],1); m/=np.maximum(m.sum(1,keepdims=True),1e-9); e=np.abs(W[q]-m).sum(1); z=np.where(e>.45)[0]; print(n,len(q),'odd',len(z))
    for s in(1,-1):
        for y0 in np.arange(.98,1.42,.08):
            t=z[(s*P[q[z],0]>0)&(P[q[z],1]>=y0)&(P[q[z],1]<y0+.08)]
            if len(t)>3: w=W[q[t]].mean(0); mm=m[t].mean(0); print('  ',s,round(y0,2),len(t),P[q[t]].min(0).round(2),P[q[t]].max(0).round(2),{nm[j]:round(float(w[j]),2) for j in np.argsort(-w)[:4]},'others',{nm[j]:round(float(mm[j]),2) for j in np.argsort(-mm)[:3]})
