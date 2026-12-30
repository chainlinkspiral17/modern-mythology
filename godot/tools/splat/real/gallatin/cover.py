"""cover.py: corners that lie under another piece (a wall behind its window frame): the light reckoned there is no light, their neighbours' is taken"""
import bpy,numpy as np,time; from mathutils.bvhtree import BVHTree; from mathutils import Vector
S=np.load('solid.npz'); P,N,F=S['P'].astype(float),S['N'].astype(float),S['F']; t=time.time(); B=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True); C=np.zeros(len(P),bool); O=P+N*.003; near=(np.abs(P[:,0])<45)&(P[:,2]>-60)&(P[:,2]<80)
for i in np.where(near)[0]:
    h=B.ray_cast(Vector(O[i]),Vector(N[i]),.09)
    if h[0] is not None: C[i]=True
np.save('covered.npy',C); print(C.sum(),'%.0f s'%(time.time()-t))
