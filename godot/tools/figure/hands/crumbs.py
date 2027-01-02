"""python crumbs.py NAME..: loose crumbs of cloth at the sides, the size of a coin, that the old hands left"""
from where import *
import sys; sys.path.insert(0,'.'); from fit import *; import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def crumbs(P,F,skip=None):      # P in tall/1.9. Triangles that belong to one
    k=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].ravel(); n=k.max()+1; f=k[F]
    l=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)),False)[1]; cf=l[f[:,0]]; u,inv,ct=np.unique(cf,return_inverse=True,return_counts=True); inv=inv.ravel()
    c=P[F].mean(1); lo=np.full((len(u),3),9.); hi=-lo; [np.minimum.at(lo,inv,P[F[:,i]]) for i in range(3)]; [np.maximum.at(hi,inv,P[F[:,i]]) for i in range(3)]
    bad=(ct<1500)&((hi-lo).max(1)<.06)&(lo[:,1]>.40)&(hi[:,1]<1.30)&(np.minimum(np.abs(lo[:,0]),np.abs(hi[:,0]))>.14)&(np.sign(lo[:,0])==np.sign(hi[:,0])); return bad[inv],[(int(ct[i]),((lo+hi)/2)[i].round(2).tolist()) for i in np.where(bad)[0]]
if __name__=='__main__':
    for n in sys.argv[1:]: b=Body('out/%s_live.glb'%n); z,L=crumbs(b.P/(b.tall/1.9),b.F); print(n,int(z.sum()),L[:9])
