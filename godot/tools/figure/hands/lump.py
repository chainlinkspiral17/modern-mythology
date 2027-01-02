"""lump.py NAME..: what stands out from the side of the trunk at the waist (the stump of an old sleeve): points further out than the trunk just above and below at the same angle"""
from where import *
import sys; sys.path.insert(0,'.'); from fit import *; import numpy as np; from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def comps(P,F):
    k=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].ravel(); f=k[F]; n=k.max()+1
    return connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)),False)[1][k]
def out(P,ok,y0=1.05,y1=1.34):      # how far each point stands out
    c=-.05; a=np.arctan2(P[:,0],P[:,2]-c); r=np.hypot(P[:,0],P[:,2]-c); A=np.round((a+np.pi)/(2*np.pi)*72).astype(int)%72; Y=np.round((P[:,1]-1)/.01).astype(int); e=np.full(len(P),-9.)
    R=np.full((72,50),np.nan)
    for i in range(72):
        for j in range(50):
            z=ok&(A==i)&(Y==j)
            if z.sum()>0: R[i,j]=np.percentile(r[z],80)
    import warnings; warnings.simplefilter('ignore')
    ref=np.array([[np.nanpercentile(np.r_[R[(i+np.arange(-1,2))%72][:,max(0,j-9):max(0,j-3)].ravel(),R[(i+np.arange(-1,2))%72][:,j+4:j+10].ravel()],60) if 1 else 0 for j in range(50)] for i in range(72)])
    z=ok&(P[:,1]>y0)&(P[:,1]<y1); e[z]=r[z]-ref[A[z],Y[z]]; return e,ref,a,r
if __name__=='__main__':
    for n in sys.argv[1:]:
        b=Body('out/%s_live.glb'%n); P=b.P/(b.tall/1.9); W=b.W; ar=[j for m,j in b.g.id.items() if m.startswith(('arm','fore','hand','fing','thumb','twist','elb')) and j<W.shape[1]]
        ok=(W[:,ar].sum(1)<.02)&(np.abs(P[:,0])<.3); e,ref,a,r=out(P,ok); z=e>.012; l=comps(P,b.F); print(n,'stands out',z.sum())
        for s in(1,-1):
            t=np.where(z&(s*P[:,0]>.03))[0]
            if len(t): print('  side',s,len(t),'from',P[t].min(0).round(3),'to',P[t].max(0).round(3),'most %.3f'%e[t].max(),'pieces',[(int(k),int((l==k).sum())) for k in np.unique(l[t])][:6])
