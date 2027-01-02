"""loops.py NAME: open edges longer than 4 cm round in the body and loose pieces, where they are (units of tall/1.9)"""
from where import *
import sys; from fit import *; from flank import weld,open_edges,rings; import scipy.sparse as sp,scipy.sparse.csgraph as cg
b=Body(WORK+'/out/%s_live.glb'%sys.argv[1]); k=b.tall/1.9; P=b.P/k; ky=weld(b.P); rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(P)); G=ky[b.F]; G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])]
for l in rings(open_edges(G))[:60]:
    q=P[rep[l]]; L=np.linalg.norm(q-np.roll(q,1,0),axis=1).sum()
    if L>.04 and .7<q[:,1].mean()<1.7: print('loop %.2f m at'%L,q.mean(0).round(3),'size',np.ptp(q,0).round(3))
n=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G.size),(G.ravel(),G[:,[1,2,0]].ravel())),shape=(n,n)),False)[1][G[:,0]]; B=np.bincount(lb)
for i in np.argsort(-B)[:25]:
    if B[i]<61: break
    q=P[rep[G[lb==i]]].mean(1); c=b.col[rep[G[lb==i][:,0]]]; print('piece',B[i],'at',q.mean(0).round(3),'from',q.min(0).round(3),'to',q.max(0).round(3),'bgr',np.median(c,0).round(0))
