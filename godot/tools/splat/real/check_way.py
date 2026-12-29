"""check_way.py: along the whole way of the camera: nothing nearer to it than a hand's length (walls, cars, branches), and every sprinkler's water starts at the nozzle of a head
that stands there. Needs bpy for its ray caster. Fails with exit code 1."""
import bpy,json,numpy as np,sys,build as BB
from mathutils.bvhtree import BVHTree; from mathutils import Vector
M=json.load(open('move.json')); K=np.array(M['keys'],float)
def at(t):                                              # the same curve film.gd flies
    i=0
    while i<len(K)-2 and t>K[i+1,0]: i+=1
    a,b=K[i],K[i+1]; h=b[0]-a[0]; u=np.clip((t-a[0])/h,0,1); ma=.6*(b-a)/h if i==0 else (b-K[i-1])/(b[0]-K[i-1,0]); mb=.35*(b-a)/h if i+2>=len(K) else (K[i+2]-a)/(K[i+2,0]-a[0]); return (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*ma+(-2*u**3+3*u*u)*b+(u**3-u*u)*h*mb
S=np.load('solid.npz'); L=np.load('leaf.npz'); W=np.load('wood.npz')['T']; V=np.concatenate([S['P'],W.reshape(-1,3)]); F=np.concatenate([S['F'],np.arange(len(W)*3).reshape(-1,3)+len(S['P'])]); near=np.abs(V[F].mean(1)[:,2]+5)<22; T=BVHTree.FromPolygons(V.tolist(),F[near].tolist(),all_triangles=True); bad=0
from scipy.spatial import cKDTree; LT=cKDTree(L['P'][L['K']!=4]); ts=np.arange(0,K[-1,0],1/24.); P=np.array([at(t) for t in ts]); lo=9
for t,p in zip(ts,P):
    q,n,i,d=T.find_nearest(Vector(p[1:4])); dl=LT.query(p[1:4])[0]
    if min(d,dl)<lo: lo=min(d,dl); where=(round(float(t),2),'leaf' if dl<d else 'solid',p[1:4].round(2).tolist())
    bad+=min(d,dl)<.28
sp=np.linalg.norm(np.diff(P[:,1:4],axis=0),axis=1)*24; print('nearest thing %.2f m'%lo,where,'| way %.1f m, fastest %.2f m/s, turns %.0f deg'%(sp.sum()/24,sp.max(),np.degrees(abs(P[:,4].max()-P[:,4].min()))))
for name,t0 in M['heads'].items():
    i=[k for k,n in enumerate(BB.N) if n.startswith(name+'_') or n==name]
    if not i: print('NO HEAD',name); bad+=1; continue
    mm=BB.W==i[0]; br=mm&(BB.C[:,0]>BB.C[:,2]*2.5); q=BB.T[br if br.any() else mm].reshape(-1,3); top=q[q[:,1]>q[:,1].max()-.05].mean(0); off=np.linalg.norm(q-top,axis=1).min(); seen=0
    for t,p in zip(ts[::6],P[::6]):
        if t<t0: continue
        v=top-p[1:4]; r=np.linalg.norm(v); a=np.arctan2(-v[0],-v[2])-p[4]; a=(a+np.pi)%(2*np.pi)-np.pi
        if abs(a)<.8 and r<60: h=T.ray_cast(Vector(p[1:4]),Vector(v/r),r-.12); seen+=h[0] is None
    print(name,'nozzle',top.round(3).tolist(),'%.0f mm from the head itself'%(off*1000),'seen %.1f s'%(seen/4)); bad+=off>.03
print('bad' if bad else 'good',bad); sys.exit(int(bad>0))
